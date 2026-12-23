<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.14` are release candidates.

## What mongot-decaf is

mongot-decaf is an unofficial, work-in-progress implementation of mongot in Rust.

It is meant to answer the same commands as Java mongot. The evidence for that comes from outside
this repository: decaf passes the mongot conformance suite in its own repository, 2363 of 2363
scenarios, against mongod 9.0.9. This benchmark measures speed and resources, not compatibility.

Both images run as containers from their public images with the same configuration file
([`config/mongot.yml`](config/mongot.yml)), against the same mongod, on the same cores. The only
per-image setting is the Java heap size, explained under [Setup](#setup-of-the-run).

## Results

<!-- RESULTS:BEGIN -->
The results are pending. An earlier run used a data generator that repeated the same documents
many times; it was discarded and its results were removed.
<!-- RESULTS:END -->

## What is measured, and how

Every round tests one image from an empty data directory. Rounds alternate between the images in
the order Java, decaf, decaf, Java, Java, decaf, so slow changes of the machine during the run
(temperature, background work) affect both images alike. Each image gets 3 rounds. The table
gives the median of the 3 rounds, the lowest and highest round, and the ratio of the medians.

One round runs these steps in order:

1. **Data.** mongod gets 1,000,000 small text documents in `fz.text` (a title of 3 words, a body
   of 12 words, a category, a year, a date and a rating) and 100,000 normalised 768-dimensional
   vectors in `fz.vec`. The generator ([`bench/gen.js`](bench/gen.js)) has a fixed seed, so every
   round loads the same data, and it checks that every document is distinct. Word frequencies
   are skewed, as in natural text. The vectors are uniformly random.
2. **Start.** mongot starts on an empty data directory. The time runs from `docker run` until the
   health check answers `SERVING`, so it includes the creation of the container. Five seconds
   later the script reads the resident memory (RSS) of the mongot process: the idle memory.
3. **Initial sync.** The script creates a search index on `fz.text` and then a vector index on
   `fz.vec`, and times each until a query sees every document. The result is documents per second.
4. **Quiet.** The script waits until mongot uses less than 5 % of one core over 10 seconds, so
   that work left over from the sync does not count in the query latencies.
5. **Queries.** Ten query classes, each at 1, 8 and 32 concurrent clients: 3 seconds of warm-up,
   then 15 seconds measured. Each client sends its next query as soon as the previous one
   returned (a closed loop). The result is the median (p50) and 99th percentile (p99) latency
   and the throughput in queries per second.
6. **Replication lag.** A writer updates 1,000 random documents a second. Once a second, 50
   times, a probe inserts a document with a unique word and times how long, after mongod
   acknowledged the insert, a search takes to find it. The search repeats about every
   millisecond, so a lag below 1 ms cannot be resolved. The table shows such values as "< 1" and
   gives no ratio for the lag rows.
7. **Memory and disk.** Ten seconds after the lag test the script reads the RSS, the peak RSS of
   the process since it started (`VmHWM`), the Java heap in use (from `jcmd GC.heap_info`, Java
   only) and the size of the data directory.
8. **Restart.** mongot stops and starts again on the built indexes. The script times until the
   health check answers `SERVING` and until the first query succeeds, and reads the RSS after it.

The container image size is the uncompressed size that Docker reports for the image on the
machine's architecture.

### Why Java's lag is near one second

Java mongot makes new index changes visible to queries by refreshing its Lucene searchers on a
timer. The default interval is 1 second (`DEFAULT_REFRESH_INTERVAL` in
`src/main/java/com/xgen/mongot/index/lucene/config/LuceneConfig.java`, line 200, of the
[mongot source](https://github.com/mongodb/mongot) at tag `v1.80.0`). The refresh runs with a
fixed delay between runs (`PeriodicLuceneIndexRefresher.java`, line 46). The interval can be
changed with `advancedConfigs.indexing.lucene.refresh.intervalMs` in the configuration file
(`CommunityIndexingConfig.java`, line 159) or with `--indexingLuceneRefreshIntervalMs`. This
benchmark keeps the default for Java mongot, and did not test a shorter interval.

The refresh explains part of Java's lag. On its own it would give a median of about half a
second, since an insert waits for the next refresh. The rest of the measured lag was not
investigated.

### Correctness

The benchmark counts a query as failed when the reply is not `ok: 1`, and the results list every
error. It does not compare hits, scores or their order between the images. That equality is what
the conformance suite of mongot-decaf checks (see above).

Approximate vector search (ANN) trades accuracy for speed, so its speed means little without its
recall. `./run.sh --recall` ([`bench/recall.py`](bench/recall.py)) measures it. It loads the same
data, builds the vector index on each image, and sends the 200 vector-ann queries of the
benchmark (`numCandidates` 100, `limit` 10) both as they are and as exact searches with the same
vector. Recall@10 of a query is the share of the ANN hits that score at least as high as the 10th
exact hit, so ties count as hits. It also checks that both images return the same exact top 10
with the same scores.

### The query classes

All text queries use the search index on `fz.text` and return the first batch of 10 results.
Each class has 200 different queries made from a fixed seed ([`bench/queries.py`](bench/queries.py)).

| class | query |
|---|---|
| term | `text` on `body`, one word |
| phrase | `phrase` on `body`, two words, slop 1 |
| compound | `compound`: must `text`, filter `range` on year, should `equals` on category |
| fuzzy | `text` on `body` with `fuzzy: {maxEdits: 1}` |
| wildcard | `wildcard` on `title`, a three-letter prefix and `*` |
| facet | `facet` on category over a `text` query |
| sort | `text` on `body`, sorted by rating |
| highlight | `text` on `body` with `highlight` on `body` |
| vector-ann | `$vectorSearch`, `numCandidates` 100, `limit` 10 |
| vector-exact | `$vectorSearch` with `exact: true`, `limit` 10 |

### The index definitions

The search index `default` on `fz.text` has static mappings. `title` and `body` use the default
analyzer (`lucene.standard`):

```json
{"mappings": {"dynamic": false, "fields": {
  "title": {"type": "string"}, "body": {"type": "string"},
  "category": [{"type": "token"}, {"type": "stringFacet"}],
  "year": {"type": "number"}, "published": {"type": "date"}, "rating": {"type": "number"}}}}
```

The vector index `vec` on `fz.vec` uses cosine similarity on 768 dimensions, with no
`quantization` field (so no quantization), and two filter fields:

```json
{"fields": [{"type": "vector", "path": "v", "numDimensions": 768, "similarity": "cosine"},
            {"type": "filter", "path": "cat"}, {"type": "filter", "path": "_id"}]}
```

### The load client

mongod talks to mongot over gRPC on the `mongodb.BsonCommandService` service. Each message is one
BSON document. `search` and `vectorSearch` are bidirectional streams and `manageSearchIndex` is a
single request and reply (see `CommandStreamMethods.java` in the mongot source). The load client
([`loadgen/`](loadgen)) sends its queries to mongot directly on these methods, without mongod in
between. This measures mongot itself, not mongod's own work or the network between them.

- **Request.** A `search` or `vectorSearch` command with `$db`, `collectionUUID` and the query.
  Text queries also set `cursorOptions.batchSize` to 10. For text queries these are the required
  fields of the search command (`SearchCommandDefinition.java`) plus the batch size. mongod may send optional fields
  that the benchmark does not, such as `explain` or `optimizationFlags`. We did not record
  mongod's traffic to compare.
- **Method.** A `search` command goes on the `search` method and a `vectorSearch` command on the
  `vectorSearch` method. mongot's own test client opens a stream on the matching method for each
  (`GrpcStreamingClient.java`).
  Java mongot serves both methods with the same handler (`GrpcStreamingServer.java`, lines
  296-298).
- **Reply.** A cursor with the first batch of hits, each an `_id` and a score; `vars` with the
  facet counts for the facet queries; and `ok: 1`. mongod would then fetch the documents itself.
- **Streams.** Each client has its own HTTP/2 connection and opens a new stream per query. When
  a reply leaves a cursor open, the client sends `killCursors` on the same stream.

The load client runs on its own cores. Whether it limits the throughput is checked against the
highest rate it reached in the run; see the results.

## Setup of the run

The machine, cores and images of the reported run are listed with the results and in `run.json`.

- **mongot under test**: both containers have a memory limit of 16 GB and use the same
  configuration file. Java mongot also gets `--jvm-flags -Xmx8g`. Its launcher sets no heap size,
  so without the flag the JVM would take its default, a quarter of the container limit (about
  4 GB). The fixed 8 GB gives Java more room than that default, so that the heap size does not
  limit it. No other per-image tuning was done.
- **mongod**: MongoDB Community Server 9.0.9 as a one-member replica set, with a WiredTiger cache
  of 2 GB, its data on the local SSD.
- Both mongot containers and mongod use the host network, on 127.0.0.1.

## What this does not show

- **One machine.** All numbers come from one machine and one run of 3 rounds per image. They are
  a sample of one; another CPU, kernel or disk can give other ratios.
- **No arm64 speed.** The decaf image is also built for arm64, but this run measured only the
  architecture listed with the results.
- **No end-to-end latency.** The queries go to mongot directly. Through mongod, every query also
  pays mongod's own work and a network round trip, which is the same for both images and makes
  the ratios smaller.
- **One data set.** Small documents with a synthetic vocabulary and random vectors. Larger
  documents, other analyzers, other index definitions or other query shapes are not covered.
- **No result comparison.** Apart from the recall check, the benchmark does not compare what the
  queries return; see [Correctness](#correctness).
- **No long runs.** Each round takes about 15 minutes. Behaviour over days, memory growth over
  time, and recovery from crashes are not measured.
- **Feature coverage.** Only the features the queries above use are exercised. This benchmark
  says nothing about which features either image supports.

## Reproduce

You need Docker (with access to its socket) and about 10 GB of free disk. Everything else runs in
containers that the script builds or pulls: the load client is built from source in a Rust
container, and the scripts run in a small Python container with the Docker CLI.

```sh
git clone https://github.com/jeroenvervaeke/mongot-decaf-benchmark
cd mongot-decaf-benchmark
./run.sh                                   # full run: 3 rounds per image, about 1.5 hours
./run.sh --recall                          # the ANN recall check, about 10 minutes
./run.sh --smoke                           # a quick check of the setup, a few minutes
./run.sh --decaf-image jeroenvervaeke/mongot-decaf:<tag> --rounds 3
./run.sh --server-cpus 0-7 --client-cpus 8-15 --mongod-cpus 16-23
```

The default core sets depend on the CPU. On a CPU with two kinds of cores that Linux reports in
`/sys/devices/cpu_core` and `/sys/devices/cpu_atom` (for example Intel's performance and
efficiency cores), the mongot under test and the load client each get half of the performance
cores, and mongod gets the efficiency cores. On other CPUs the mongot under test gets the first
half of the cores, and the load client and mongod the second half. If your CPU has two kinds of
cores but Linux does not report them this way, pass the core sets yourself, keeping the mongot
and client sets on the same kind of core. In every case, choose sets that nothing else uses.

Each run writes to `results/<timestamp>/`: one JSON file per round, `run.json` with the machine
and the settings, `table.md` and the log. `python3 bench/table.py results/<timestamp>` renders
the table again from the JSON files. Data lives in `work/` (ignored by git) and is removed after
each round.

The script uses the container names `bench-mongod`, `bench-mongot`, `bench-runner` and
`bench-build`, and these ports on 127.0.0.1:

| port | used for |
|---|---|
| 28918 | mongod |
| 28929 | mongot gRPC: the queries and index commands |
| 28949 | mongot metrics (Prometheus); enabled in the configuration, not read by the benchmark |
| 28982 | mongot health check, polled to time the start and the restart |

## License

The scripts and the load client in this repository are under the MIT license, see
[`LICENSE`](LICENSE). The images under test have their own licenses.
