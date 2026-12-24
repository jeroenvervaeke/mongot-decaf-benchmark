"""Renders the results of a run directory as a markdown table: python3 bench/table.py DIR.

Each cell is the median of an image's rounds, with the lowest and highest round in brackets.
The last column divides the medians so that a value above 1 means decaf did better: Java / decaf
for times and sizes, decaf / Java for rates. A lag row whose median is below the resolution has no
ratio (see LAG below)."""
import glob
import json
import os
import statistics
import sys

import queries


def render(directory):
    run = json.load(open(os.path.join(directory, "run.json")))
    rounds = {"java": [], "decaf": []}
    for path in sorted(glob.glob(os.path.join(directory, "*-*.json")), key=lambda p: int(os.path.basename(p).split("-")[0])):
        data = json.load(open(path))
        rounds[data["side"]].append(data)
    lines = [header(run, rounds), "",
             "| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |", "|---|---|---|---|---|"]
    lines += [row(rounds, *spec) for spec in specs(run)]
    errors = [(r["side"], key, q["errors"], q.get("error_sample")) for side in rounds.values() for r in side
              for key, q in r.get("queries", {}).items() if q.get("errors")]
    failed = [r["side"] for side in rounds.values() for r in side if "restart_s" not in r]
    lines += ["", f"Query errors: {errors or 'none'}. Incomplete rounds: {failed or 'none'}."]
    return "\n".join(lines) + "\n"


def header(run, rounds):
    m, c = run["machine"], run["cpus"]
    loads = {side: [round(r.get("load_max", -1), 1) for r in rs] for side, rs in rounds.items()}
    return (f"Machine: {m['cpu']}, {m['logical_cpus']} logical CPUs, {m['memory_gib']} GiB, {m['arch']}, kernel {m['kernel']}, Docker {m['docker']}. "
            f"Cores: mongot {c['server']}, load client {c['client']}, mongod {c['mongod']}. {run['mongod_version']}. "
            f"Rounds: Java {len(rounds['java'])}, decaf {len(rounds['decaf'])}, in the order {' '.join(run['settings']['order'])}. "
            f"Highest one-minute load of the machine per round: Java {loads['java']}, decaf {loads['decaf']}.")


LOWER, HIGHER = "lower", "higher"
# Replication lag: lower is better, but the probe repeats its search about every millisecond, so
# values below 1 ms are not resolved. They show as "< 1", and a row with such a median gets no ratio.
LAG = "lag"
LAG_RESOLUTION_MS = 1.0


def specs(run):
    """(name, unit, path in a round file or a function of the round, scale, better)."""
    image_mb = lambda side: run["images"][side]["size_bytes"] / 1e6
    out = [
        ("container image size (uncompressed)", "MB", ("image", image_mb), 1, LOWER),
        ("start, empty data directory, to healthy", "s", ["cold_start_s"], 1, LOWER),
        ("RSS 5 s after start, no indexes", "MiB", ["memory_idle", "rss_mb"], 1, LOWER),
        ("initial sync, text documents", "docs/s", ["sync_text", "docs_per_s"], 1, HIGHER),
        ("initial sync, 768-dim vectors", "docs/s", ["sync_vec", "docs_per_s"], 1, HIGHER),
        ("lag at 1000 writes/s, p50", "ms", ["lag", "p50_s"], 1000, LAG),
        ("lag at 1000 writes/s, max of 50", "ms", ["lag", "max_s"], 1000, LAG),
    ]
    for name in queries.CLASSES:
        for clients in queries.CLIENTS:
            key, noun = f"{name}@{clients}", "client" if clients == 1 else "clients"
            out += [(f"{name}, {clients} {noun}, p50", "ms", ["queries", key, "p50_us"], 0.001, LOWER),
                    (f"{name}, {clients} {noun}, p99", "ms", ["queries", key, "p99_us"], 0.001, LOWER),
                    (f"{name}, {clients} {noun}, throughput", "queries/s", ["queries", key, "qps"], 1, HIGHER)]
    out += [
        ("peak RSS over the run", "MiB", ["memory_end", "peak_rss_mb"], 1, LOWER),
        ("RSS at the end", "MiB", ["memory_end", "rss_mb"], 1, LOWER),
        ("Java heap used at the end", "MiB", ["memory_end", "heap_used_mb"], 1, LOWER),
        ("disk at the end", "MiB", ["disk_bytes"], 1 / 1048576, LOWER),
        ("restart with built indexes, to healthy", "s", ["restart_s"], 1, LOWER),
        ("restart with built indexes, to first query", "s", ["restart_to_query_s"], 1, LOWER),
        ("RSS after the restart", "MiB", ["memory_after_restart", "rss_mb"], 1, LOWER),
    ]
    return out


def row(rounds, name, unit, path, scale, better):
    medians, cells = {}, []
    for side in ("java", "decaf"):
        values = [v * scale for v in (value(r, side, path) for r in rounds[side]) if v is not None]
        medians[side] = statistics.median(values) if values else None
        show = lag_fmt if better == LAG else fmt
        if not values:
            cells.append("n/a")
        elif better == LAG and max(values) < LAG_RESOLUTION_MS:
            cells.append("< 1 (every round)")
        else:
            cells.append(f"{show(medians[side])} ({show(min(values))}-{show(max(values))})")
    j, d = medians["java"], medians["decaf"]
    if better == LAG and (not j or not d or min(j, d) < LAG_RESOLUTION_MS):
        ratio = "-"
    else:
        ratio = "n/a" if not j or not d else ratio_text(j / d if better in (LOWER, LAG) else d / j)
    return f"| {name} | {unit} | {cells[0]} | {cells[1]} | {ratio} |"


def ratio_text(r):
    return f"{r:,.0f}x" if r >= 100 else f"{r:.2f}x"


def value(data, side, path):
    if isinstance(path, tuple):
        return path[1](side)
    for key in path:
        if not isinstance(data, dict) or key not in data:
            return None
        data = data[key]
    return data


def lag_fmt(ms):
    return "< 1" if ms < LAG_RESOLUTION_MS else fmt(ms)


def fmt(x):
    """Three significant digits, without scientific notation for the usual ranges."""
    if x == 0:
        return "0"
    if abs(x) >= 1000:
        return f"{x:,.0f}"
    return f"{x:.3g}"


if __name__ == "__main__":
    sys.stdout.write(render(sys.argv[1]))
