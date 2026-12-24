"""Measures the recall of approximate vector search (ANN) on each image: ./run.sh --recall.

It loads the same data as a benchmark round and builds only the vector index. Then it sends the
200 vector-ann queries of the benchmark twice: as they are (numCandidates 100, limit 10), and
as exact searches with the same query vector. Recall@10 of a query is the share of the ANN
results that score at least as high as the 10th exact result, so ties count as hits. The script
also checks whether both images return the same exact top 10 with the same scores, and counts per
query class how often the first reply leaves a cursor open (which the load client then kills)."""
import json
import os
import shutil
import statistics

import host
import queries
import window
from round import Round, clear_catalog, coll_uuid


def main():
    s = window.parse_args()
    os.makedirs(s.out, exist_ok=True)
    os.makedirs(s.work, exist_ok=True)
    window.write_config(s.work)
    images = {"java": s.java_image, "decaf": s.decaf_image}
    for image in [*images.values(), s.mongod_image]:
        window.pull_if_missing(image)
    try:
        window.start_mongod(s)
        window.save_json(os.path.join(s.out, "run.json"), window.describe_run(s, images))
        found = {}
        for n, (side, image) in enumerate(images.items(), start=1):
            r = Round(s, side, image, os.path.join(s.out, f"recall-{side}-round.json"))
            if n == 1:
                r.result["gen"] = r.load_data()
            print(f"{side}: building the vector index", flush=True)
            found[side] = measure(r)
            host.docker("rm", "-f", host.MONGOT, check=False)
            shutil.rmtree(r.data, ignore_errors=True)
        summary = summarize(found)
        window.save_json(os.path.join(s.out, "recall.json"), {"summary": summary, "per_query": found})
        print(json.dumps(summary, indent=1), flush=True)
    finally:
        host.docker("rm", "-f", host.MONGOT, host.MONGOD, check=False)
        shutil.rmtree(os.path.join(s.work, "mongod-db"), ignore_errors=True)


def measure(r):
    """The ids and scores that each ANN query and its exact twin return on one image, and the
    number of queries per class whose first reply leaves a cursor open."""
    ut, uv = coll_uuid("text"), coll_uuid("vec")
    clear_catalog()
    r.start(fresh=True)
    r.build("vec", uv, "vec", "vectorSearch", queries.VECTOR_INDEX, r.s.vec_docs)
    r.build("text", ut, "default", "search", queries.TEXT_INDEX, r.s.text_docs)
    by_class = queries.by_class(ut, uv)
    pairs = []
    for line in by_class["vector-ann"]:
        ann = json.loads(line)
        exact = {k: v for k, v in ann.items() if k != "numCandidates"} | {"exact": True}
        pairs.append({"ann": hits(ann), "exact": hits(exact)})
    open_cursors = {name: sum(1 for line in lines if call(json.loads(line))["cursor"]["id"] != 0) for name, lines in by_class.items()}
    return {"pairs": pairs, "open_cursors": open_cursors}


def call(command):
    reply = json.loads(host.run("loadgen", "--port", str(host.PORTS["grpc_port"]), "call", stdin=json.dumps(command)))
    if reply.get("ok") != 1:
        raise RuntimeError(f"query failed: {str(reply)[:300]}")
    return reply


def hits(command):
    """The [id, score] pairs a vector query returns."""
    cursor = call(command)["cursor"]
    return [[doc["_id"], doc["$vectorSearchScore"]] for doc in cursor.get("firstBatch", cursor.get("nextBatch", []))]


def recall(query, tolerance=1e-6):
    kth = min(score for _, score in query["exact"])
    return sum(1 for _, score in query["ann"] if score >= kth - tolerance) / len(query["exact"])


def summarize(found):
    summary = {}
    for side, results in found.items():
        recalls = [recall(q) for q in results["pairs"]]
        summary[side] = {"queries": len(recalls), "mean_recall_at_10": statistics.mean(recalls), "min_recall_at_10": min(recalls),
                         "queries_with_full_recall": sum(1 for x in recalls if x == 1.0),
                         "top_hit_found": sum(1 for q in results["pairs"] if q["ann"][0][0] == q["exact"][0][0]),
                         "open_cursors_of_200": results["open_cursors"]}
    pairs = list(zip(found["java"]["pairs"], found["decaf"]["pairs"]))
    ids = lambda q: [i for i, _ in q["exact"]]
    summary["exact_top10_same_ids"] = sum(1 for j, d in pairs if set(ids(j)) == set(ids(d)))
    summary["exact_top10_same_order"] = sum(1 for j, d in pairs if ids(j) == ids(d))
    summary["exact_max_score_difference"] = max(abs(a[1] - b[1]) for j, d in pairs for a, b in zip(j["exact"], d["exact"]))
    return summary


if __name__ == "__main__":
    main()
