"""Runs the whole comparison: starts mongod, runs the rounds and writes the table.

Rounds alternate between the images as A B B A A B ..., so slow drift of the machine (heat,
background work) affects both images alike. run.sh starts this inside the runner container."""
import argparse
import json
import os
import platform
import shutil
import string
import time

import host
import table
from round import Round


def main():
    s = parse_args()
    os.makedirs(s.out, exist_ok=True)
    os.makedirs(s.work, exist_ok=True)
    write_config(s.work)
    images = {"java": s.java_image, "decaf": s.decaf_image}
    for image in [*images.values(), s.mongod_image]:
        pull_if_missing(image)
    try:
        start_mongod(s)
        save_json(os.path.join(s.out, "run.json"), describe_run(s, images))
        for n, side in enumerate(order(s.rounds), start=1):
            if not enough_room(s, n):
                break
            print(f"round {n}: {side} starts at {time.strftime('%H:%M:%S')}, load {os.getloadavg()[0]:.2f}", flush=True)
            try:
                Round(s, side, images[side], os.path.join(s.out, f"{n}-{side}.json")).run()
            except Exception as error:  # a failed round is recorded and the next one still runs
                print(f"round {n} failed: {error}", flush=True)
            print(f"round {n}: ends at {time.strftime('%H:%M:%S')}", flush=True)
        with open(os.path.join(s.out, "table.md"), "w") as f:
            f.write(table.render(s.out))
        print(f"done: {s.out}/table.md", flush=True)
    finally:
        host.docker("rm", "-f", host.MONGOT, host.MONGOD, check=False)
        shutil.rmtree(os.path.join(s.work, "mongod-db"), ignore_errors=True)


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--decaf-image", required=True)
    p.add_argument("--java-image", required=True)
    p.add_argument("--mongod-image", required=True)
    p.add_argument("--rounds", type=int, default=3, help="rounds per image")
    p.add_argument("--server-cpus", required=True, help="cpuset of the mongot under test")
    p.add_argument("--client-cpus", required=True, help="cpuset of the load client (this container)")
    p.add_argument("--mongod-cpus", required=True)
    p.add_argument("--text-docs", type=int, default=1_000_000)
    p.add_argument("--vec-docs", type=int, default=100_000)
    p.add_argument("--secs", type=int, default=15, help="measured seconds per query class and client count")
    p.add_argument("--warm", type=int, default=3, help="warm-up seconds before each measurement")
    p.add_argument("--mem-limit", default="16g", help="memory limit of the mongot container")
    p.add_argument("--java-flags", default="-Xmx8g", help="passed to Java mongot as --jvm-flags")
    p.add_argument("--min-free-gib", type=float, default=8, help="stop before a round when less memory is available")
    p.add_argument("--keep-data", action="store_true", help="keep the mongot data directory after each round")
    p.add_argument("--work", default="work")
    p.add_argument("--out", required=True)
    return p.parse_args()


def order(rounds_per_image):
    """A B, B A, A B, ...: the first image leads every other pair."""
    pairs = [("java", "decaf") if i % 2 == 0 else ("decaf", "java") for i in range(rounds_per_image)]
    return [side for pair in pairs for side in pair]


def write_config(work):
    template = string.Template(open("config/mongot.yml").read())
    with open(os.path.join(work, "mongot.yml"), "w") as f:
        f.write(template.substitute(host.PORTS))
    password = os.path.join(work, "password")
    with open(password, "w") as f:
        f.write(host.PASSWORD)
    os.chmod(password, 0o600)


def pull_if_missing(image):
    if host.docker("image", "inspect", image, check=False) == "":
        print(f"pulling {image}", flush=True)
        host.docker("pull", "--quiet", image)


def start_mongod(s):
    """A one-member replica set with a user for mongot. Its data lives in the work directory."""
    db = os.path.abspath(os.path.join(s.work, "mongod-db"))
    shutil.rmtree(db, ignore_errors=True)
    os.makedirs(db)
    os.chmod(db, 0o777)
    port = str(host.PORTS["mongod_port"])
    host.docker("rm", "-f", host.MONGOD, check=False)
    host.docker("run", "-d", "--name", host.MONGOD, "--network", "host", "--cpuset-cpus", s.mongod_cpus, "-v", f"{db}:/data/db", s.mongod_image,
                "mongod", "--dbpath", "/data/db", "--port", port, "--bind_ip", "127.0.0.1", "--replSet", "rsbench", "--wiredTigerCacheSizeGB", "2")
    for _ in range(120):
        if "1" in host.docker("exec", host.MONGOD, "mongosh", "--quiet", "--port", port, "--eval", "db.runCommand({ping: 1}).ok", check=False):
            break
        time.sleep(0.5)
    host.docker("exec", host.MONGOD, "mongosh", "--quiet", "--port", port, "--eval",
                f'rs.initiate({{_id: "rsbench", members: [{{_id: 0, host: "127.0.0.1:{port}"}}]}}); while (!db.hello().isWritablePrimary) sleep(200);'
                f'db.getSiblingDB("admin").createUser({{user: "{host.USER}", pwd: "{host.PASSWORD}", roles: ["root"]}})')


def describe_run(s, images):
    """The machine and the settings, so the results say where they came from."""
    cpuinfo = open("/proc/cpuinfo").read()
    model = next((line.split(":", 1)[1].strip() for line in cpuinfo.splitlines() if line.startswith(("model name", "Model"))), platform.machine())
    return {
        "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "machine": {"cpu": model, "logical_cpus": cpuinfo.count("processor\t:"), "arch": platform.machine(), "kernel": platform.release(),
                    "memory_gib": round(int(open("/proc/meminfo").readline().split()[1]) / 1048576, 1),
                    "docker": host.docker("version", "--format", "{{.Server.Version}}").strip()},
        "cpus": {"server": s.server_cpus, "client": s.client_cpus, "mongod": s.mongod_cpus},
        "images": {side: inspect_image(image) for side, image in {**images, "mongod": s.mongod_image}.items()},
        "mongod_version": host.docker("exec", host.MONGOD, "mongod", "--version").splitlines()[0],
        "settings": {"rounds_per_image": s.rounds, "order": order(s.rounds), "text_docs": s.text_docs, "vec_docs": s.vec_docs, "secs": s.secs,
                     "warm": s.warm, "mem_limit": s.mem_limit, "java_flags": s.java_flags, "mongod_cache_gb": 2},
    }


def inspect_image(image):
    fields = json.loads(host.docker("image", "inspect", "--format", "{{json .}}", image))
    return {"ref": image, "id": fields["Id"], "repo_digests": fields.get("RepoDigests"), "size_bytes": fields["Size"], "arch": fields["Architecture"]}


def enough_room(s, n):
    free = host.mem_available_gib()
    if free < s.min_free_gib:
        print(f"stopped before round {n}: {free:.1f} GiB memory available, below {s.min_free_gib}", flush=True)
        return False
    return True


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=1)


if __name__ == "__main__":
    main()
