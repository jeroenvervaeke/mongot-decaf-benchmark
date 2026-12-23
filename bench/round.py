"""One round: one image, from an empty data directory to a restart with built indexes.

The steps, in order: load the data into mongod, start mongot, build both indexes (initial sync),
wait until mongot is idle, run every query class at 1, 8 and 32 clients, measure the replication
lag under writes, read memory and disk, then restart mongot on the built indexes."""
import json
import os
import re
import shutil
import threading
import time

import host
import queries


class Round:
    def __init__(self, settings, side, image, out_path):
        self.s, self.side, self.image, self.out_path = settings, side, image, out_path
        self.data = os.path.abspath(os.path.join(settings.work, "mongot-data"))
        self.result = {"side": side, "image": image, "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
                       "java_flags": settings.java_flags if side == "java" else "", "load_at_start": os.getloadavg()}

    def run(self):
        threading.Thread(target=self.sample_load, daemon=True).start()
        try:
            self.steps()
        finally:
            host.docker("rm", "-f", host.MONGOT, check=False)
            if not self.s.keep_data:
                shutil.rmtree(self.data, ignore_errors=True)
            self.result["load_at_end"] = os.getloadavg()
            self.save()

    def steps(self):
        r = self.result
        r["gen"] = self.load_data()
        self.save()
        ut, uv = coll_uuid("text"), coll_uuid("vec")
        clear_catalog()
        r["cold_start_s"] = self.start(fresh=True)
        time.sleep(5)
        r["memory_idle"] = self.memory()
        self.save()
        r["sync_text"] = self.build("text", ut, "default", "search", queries.TEXT_INDEX, self.s.text_docs)
        r["memory_after_text"] = self.memory()
        r["sync_vec"] = self.build("vec", uv, "vec", "vectorSearch", queries.VECTOR_INDEX, self.s.vec_docs)
        r["memory_after_sync"] = self.memory()
        r["quiet_after_sync_s"] = self.quiesce()
        self.save()
        self.query(ut, uv)
        r["memory_after_queries"] = self.memory()
        r["lag"] = self.lag(ut)
        self.save()
        time.sleep(10)
        r["memory_end"] = self.memory()
        r["disk_bytes"] = host.disk_bytes(self.data)
        self.save()
        self.restart(ut)
        self.save()

    def sample_load(self):
        """The highest one-minute load average of the round, read every 5 s."""
        while True:
            self.result["load_max"] = max(self.result.get("load_max", 0.0), os.getloadavg()[0])
            time.sleep(5)

    def save(self):
        with open(self.out_path, "w") as f:
            json.dump(self.result, f, indent=1)

    def load_data(self):
        """Loads the same documents every round: gen.js has a fixed seed."""
        script = f"const TEXT_DOCS = {self.s.text_docs}; const VEC_DOCS = {self.s.vec_docs};\n" + open("bench/gen.js").read()
        path = os.path.join(self.s.work, "gen.js")
        with open(path, "w") as f:
            f.write(script)
        host.docker("cp", path, f"{host.MONGOD}:/tmp/gen.js")
        out = host.docker("exec", host.MONGOD, "mongosh", "--quiet", "--port", str(host.PORTS["mongod_port"]), "-u", host.USER,
                          "-p", host.PASSWORD, "--authenticationDatabase", "admin", "--file", "/tmp/gen.js")
        return json.loads(out.strip().splitlines()[-1])

    def start(self, fresh):
        """Starts mongot and gives the seconds from `docker run` to a SERVING health check."""
        if fresh:
            shutil.rmtree(self.data, ignore_errors=True)
            os.makedirs(self.data)
            os.chmod(self.data, 0o777)
        host.docker("rm", "-f", host.MONGOT, check=False)
        work = os.path.abspath(self.s.work)
        extra = ["--jvm-flags", self.s.java_flags] if self.side == "java" and self.s.java_flags else []
        started = time.time()
        host.docker("run", "-d", "--name", host.MONGOT, "--network", "host", "-m", self.s.mem_limit, "--cpuset-cpus", self.s.server_cpus,
                    "-v", f"{work}/mongot.yml:/config.yml:ro", "-v", f"{self.data}:/data", "-v", f"{work}/password:/secret/password:ro",
                    "--entrypoint", "/mongot-on-prem/mongot", self.image, "--config", "/config.yml", *extra)
        checked = started
        while time.time() - started < 300:
            if host.healthy():
                return time.time() - started
            if time.time() - checked > 1:
                checked = time.time()
                if not host.running(host.MONGOT):
                    raise RuntimeError("mongot exited: " + host.docker("logs", "--tail", "20", host.MONGOT, check=False))
            time.sleep(0.02)
        raise RuntimeError("mongot was not healthy within 300 s")

    def memory(self):
        """RSS and peak RSS of the mongot process in MiB, and for Java the heap as jcmd reports it."""
        rss, peak = host.rss_mb(host.main_pid(host.MONGOT))
        out = {"rss_mb": rss, "peak_rss_mb": peak}
        if self.side == "java":
            info = host.docker("exec", host.MONGOT, "/mongot-on-prem/bin/jdk/bin/jcmd", "1", "GC.heap_info", check=False)
            m = re.search(r"garbage-first heap\s+total (\d+)K, used (\d+)K", info)
            if m:
                out["heap_committed_mb"], out["heap_used_mb"] = int(m[1]) / 1024, int(m[2]) / 1024
        return out

    def build(self, coll, coll_uuid, name, kind, definition, docs):
        """Creates an index and times until a query sees every document. Both mongots update the
        index status on a slow cycle, so the first complete query marks the end of the sync."""
        started = time.time()
        create = {"createSearchIndexes": coll, "indexes": [{"name": name, "type": kind, "definition": definition}]}
        reply = host.run("loadgen", "--port", str(host.PORTS["grpc_port"]), "call", "--method", "manage-search-index",
                         stdin=json.dumps(queries.manage(coll, coll_uuid, create)))
        if kind == "search":
            probe = queries.text_command(coll_uuid, {"exists": {"path": "title"}, "count": {"type": "total"}})
            contains = f'"total":{docs}}}'
        else:
            probe = queries.vector_command(coll_uuid, queryVector=[1.0] + [0.0] * 767, limit=1, exact=True, filter={"_id": docs - 1})
            contains = '"nextBatch":[{'
        seen = host.loadgen("wait", "--contains", contains, stdin=json.dumps(probe))
        seconds = time.time() - started
        return {"seconds": seconds, "docs_per_s": docs / seconds, "create": reply.strip()[:200], "probe": seen["reply_end"]}

    def quiesce(self):
        """Waits until mongot uses less than 5 % of a core over 10 s, at most 30 min, so that work
        left over from the sync (such as merges) does not count in the query latencies."""
        pid, started = host.main_pid(host.MONGOT), time.time()
        while time.time() - started < 1800:
            before = host.cpu_seconds(pid)
            time.sleep(10)
            if host.cpu_seconds(pid) - before < 0.5:
                break
        return time.time() - started

    def query(self, ut, uv):
        self.result["queries"], self.result["before"] = {}, {}
        server_cores = host.cpu_list(self.s.server_cpus)
        for name, lines in queries.by_class(ut, uv).items():
            for clients in queries.CLIENTS:
                key = f"{name}@{clients}"
                if not host.running(host.MONGOT):
                    raise RuntimeError(f"mongot died before {key}")
                self.result["before"][key] = {"load": os.getloadavg()[0], "server_idle_percent": host.idle_percent(server_cores)}
                out = host.loadgen("load", "--conc", str(clients), "--secs", str(self.s.secs), "--warm", str(self.s.warm), stdin="\n".join(lines) + "\n")
                out["memory_after"] = self.memory()
                self.result["queries"][key] = out
                self.save()

    def lag(self, ut):
        query = json.dumps(queries.text_command(ut, {"text": {"query": "__TOKEN__", "path": "body"}}))
        return host.loadgen("lag", "--mongod", host.mongod_uri(), "--query", query, "--docs", str(self.s.text_docs), stdin="")

    def restart(self, ut):
        host.docker("stop", "-t", "30", host.MONGOT)
        self.result["restart_s"] = self.start(fresh=False)
        first = host.loadgen("wait", "--every-ms", "5", "--timeout-secs", "600",
                             stdin=json.dumps(queries.text_command(ut, {"text": {"query": "w0", "path": "body"}})))
        self.result["restart_to_query_s"] = self.result["restart_s"] + first["seconds"]
        self.result["memory_after_restart"] = self.memory()


def coll_uuid(name):
    return host.mongosh(f"print(db.getSiblingDB('fz').getCollectionInfos({{name:'{name}'}})[0].info.uuid.toUUID().toString())").strip().splitlines()[-1]


def clear_catalog():
    """Removes what an earlier round's mongot stored in mongod, so every round starts empty."""
    host.mongosh('const s=db.getSiblingDB("__mdb_internal_search"); s.getCollectionNames().forEach((c) => s[c].deleteMany({}))')
