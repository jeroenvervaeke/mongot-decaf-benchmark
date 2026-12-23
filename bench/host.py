"""Access to the machine: commands, Docker, mongod, the load client and /proc.

The runner container shares the host's process and network namespaces, so a container's main
process can be read in /proc and every port is on 127.0.0.1."""
import json
import os
import re
import subprocess
import time
import urllib.request

MONGOD = "bench-mongod"
MONGOT = "bench-mongot"
PORTS = {"mongod_port": 28918, "grpc_port": 28929, "metrics_port": 28949, "health_port": 28982}
USER, PASSWORD = "mongotUser", "benchpw"


def run(*args, stdin=None, check=True):
    """Runs a command and gives its stdout. A failing command raises with its stderr."""
    p = subprocess.run(args, input=stdin, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(args)[:200]} failed: {p.stderr.strip()[-600:]}")
    return p.stdout


def docker(*args, check=True):
    return run("docker", *args, check=check)


def mongosh(script):
    return docker("exec", MONGOD, "mongosh", "--quiet", "--port", str(PORTS["mongod_port"]), "-u", USER, "-p", PASSWORD,
                  "--authenticationDatabase", "admin", "--eval", script)


def mongod_uri():
    return f"mongodb://{USER}:{PASSWORD}@127.0.0.1:{PORTS['mongod_port']}/?authSource=admin&directConnection=true"


def loadgen(*args, stdin):
    """Runs the load client against the mongot under test and gives its JSON output."""
    out = run("loadgen", "--port", str(PORTS["grpc_port"]), *args, stdin=stdin)
    return json.loads(out.strip().splitlines()[-1])


def healthy():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORTS['health_port']}/health", timeout=1) as reply:
            return "SERVING" in reply.read().decode()
    except OSError:
        return False


def main_pid(container):
    return int(docker("inspect", "-f", "{{.State.Pid}}", container).strip())


def running(container):
    return docker("inspect", "-f", "{{.State.Running}}", container, check=False).strip() == "true"


def rss_mb(pid):
    """The resident set and its peak (VmHWM) of a process, in MiB."""
    status = open(f"/proc/{pid}/status").read()
    kib = lambda field: int(re.search(rf"{field}:\s+(\d+)", status).group(1))
    return kib("VmRSS") / 1024, kib("VmHWM") / 1024


def cpu_seconds(pid):
    """User plus system CPU time of all threads of a process."""
    total = 0.0
    for task in os.listdir(f"/proc/{pid}/task"):
        try:
            fields = open(f"/proc/{pid}/task/{task}/stat").read().rsplit(")", 1)[1].split()
        except FileNotFoundError:
            continue  # the thread ended after the listing
        total += (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    return total


def cpu_list(spec):
    """Parses a cpuset like 0-7,16 into a list of core numbers."""
    cores = []
    for part in spec.split(","):
        first, _, last = part.partition("-")
        cores += range(int(first), int(last or first) + 1)
    return cores


def idle_percent(cores, seconds=2.0):
    """The mean idle share of the given cores over a short interval, from /proc/stat."""
    def sample():
        found = {}
        for line in open("/proc/stat"):
            m = re.match(r"cpu(\d+) (.*)", line)
            if m and int(m[1]) in cores:
                values = [int(v) for v in m[2].split()]
                found[int(m[1])] = (values[3] + values[4], sum(values[:8]))
        return found
    before = sample()
    time.sleep(seconds)
    after = sample()
    idle = sum(after[c][0] - before[c][0] for c in after)
    total = sum(after[c][1] - before[c][1] for c in after)
    return 100.0 * idle / total if total else 0.0


def mem_available_gib():
    return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) / 1048576


def disk_bytes(path):
    """The apparent size of the files under path, as `du -sb` reports it."""
    return sum(os.lstat(os.path.join(root, name)).st_size for root, _, names in os.walk(path) for name in names)
