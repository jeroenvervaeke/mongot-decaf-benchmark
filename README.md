<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.16`, which the run below used, are release candidates.

## What mongot-decaf is

mongot-decaf is an unofficial, work-in-progress implementation of mongot in Rust.

It is meant to answer the same commands as Java mongot. The evidence for that comes from outside
this repository: decaf passes the mongot conformance suite in its own repository, 2363 of 2363
scenarios, against mongod 9.0.9. Each scenario drives mongod and mongot through a series of steps
and asserts the expected replies and statuses, and the commands that mongot sends to mongod. The
scenarios were written against Java mongot and are run against it as the reference. The suite is
not public yet, so readers cannot check this claim themselves. This benchmark measures speed and
resources, not compatibility.

Both images run as containers from their public images with the same configuration file
([`config/mongot.yml`](config/mongot.yml)), against the same mongod, on the same cores. The only
per-image setting is the Java heap size, explained under [Setup](#setup-of-the-run).

## Results

<!-- RESULTS:BEGIN -->
Run of 24 December 2026. The raw data is in [`results/20261224T091556/`](results/20261224T091556): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.16` (amd64 image `sha256:f5e29b47…9d1c`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 1.93 (1.9-2.05) | 0.338 (0.334-0.44) | 5.73x |
| RSS 5 s after start, no indexes | MiB | 331 (324-336) | 22.4 (21.6-22.5) | 14.78x |
| initial sync, text documents | docs/s | 90,815 (89,742-93,113) | 192,796 (190,458-195,114) | 2.12x |
| initial sync, 768-dim vectors | docs/s | 5,776 (5,747-5,972) | 6,510 (6,507-6,847) | 1.13x |
| lag at 1000 writes/s, p50 | ms | 1,021 (826-1,021) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,052 (1,045-1,056) | 5.3 (3.23-5.5) | 198x |
| term, 1 client, p50 | ms | 0.249 (0.232-0.25) | 0.088 (0.087-0.088) | 2.83x |
| term, 1 client, p99 | ms | 0.427 (0.412-0.455) | 0.109 (0.109-0.109) | 3.92x |
| term, 1 client, throughput | queries/s | 3,842 (3,789-4,070) | 10,952 (10,922-11,063) | 2.85x |
| term, 8 clients, p50 | ms | 0.444 (0.43-0.446) | 0.14 (0.14-0.14) | 3.17x |
| term, 8 clients, p99 | ms | 1.13 (1.01-1.28) | 0.226 (0.226-0.227) | 5.00x |
| term, 8 clients, throughput | queries/s | 16,118 (16,014-16,149) | 54,129 (54,121-54,271) | 3.36x |
| term, 32 clients, p50 | ms | 1.2 (1.17-1.21) | 0.352 (0.352-0.352) | 3.41x |
| term, 32 clients, p99 | ms | 7.23 (6.61-7.29) | 1.45 (1.44-1.46) | 4.99x |
| term, 32 clients, throughput | queries/s | 19,067 (18,917-20,143) | 74,180 (74,045-74,350) | 3.89x |
| phrase, 1 client, p50 | ms | 0.248 (0.238-0.25) | 0.111 (0.111-0.112) | 2.23x |
| phrase, 1 client, p99 | ms | 1.39 (1.38-1.41) | 0.46 (0.46-0.461) | 3.02x |
| phrase, 1 client, throughput | queries/s | 2,852 (2,845-2,947) | 7,215 (7,197-7,222) | 2.53x |
| phrase, 8 clients, p50 | ms | 0.456 (0.441-0.463) | 0.222 (0.222-0.223) | 2.05x |
| phrase, 8 clients, p99 | ms | 2.39 (2.32-2.4) | 1.29 (1.29-1.29) | 1.85x |
| phrase, 8 clients, throughput | queries/s | 12,530 (12,448-12,936) | 24,939 (24,904-24,957) | 1.99x |
| phrase, 32 clients, p50 | ms | 1.18 (1.16-1.2) | 0.739 (0.738-0.743) | 1.60x |
| phrase, 32 clients, p99 | ms | 14.4 (14.1-14.4) | 6.04 (6.04-6.07) | 2.38x |
| phrase, 32 clients, throughput | queries/s | 13,913 (13,903-14,396) | 27,273 (27,194-27,322) | 1.96x |
| compound, 1 client, p50 | ms | 0.455 (0.436-0.459) | 0.309 (0.3-0.309) | 1.47x |
| compound, 1 client, p99 | ms | 1.08 (1.02-1.08) | 0.675 (0.668-0.675) | 1.60x |
| compound, 1 client, throughput | queries/s | 1,924 (1,912-2,018) | 3,149 (3,142-3,197) | 1.64x |
| compound, 8 clients, p50 | ms | 0.781 (0.759-0.786) | 0.554 (0.554-0.555) | 1.41x |
| compound, 8 clients, p99 | ms | 2 (1.98-2.06) | 1.44 (1.44-1.44) | 1.39x |
| compound, 8 clients, throughput | queries/s | 8,783 (8,731-9,069) | 12,615 (12,613-12,627) | 1.44x |
| compound, 32 clients, p50 | ms | 2.12 (2.03-2.12) | 1.9 (1.9-1.9) | 1.11x |
| compound, 32 clients, p99 | ms | 14.7 (14.6-14.8) | 7.54 (7.54-7.61) | 1.95x |
| compound, 32 clients, throughput | queries/s | 9,786 (9,764-10,192) | 13,552 (13,547-13,559) | 1.38x |
| fuzzy, 1 client, p50 | ms | 6.79 (6.76-6.81) | 3.16 (3.16-3.17) | 2.15x |
| fuzzy, 1 client, p99 | ms | 12.9 (12.8-12.9) | 6.07 (6.04-6.1) | 2.12x |
| fuzzy, 1 client, throughput | queries/s | 152 (152-153) | 323 (322-323) | 2.12x |
| fuzzy, 8 clients, p50 | ms | 10.8 (10.7-10.8) | 6.87 (6.87-6.89) | 1.57x |
| fuzzy, 8 clients, p99 | ms | 22.8 (22.7-23) | 15 (14.9-15) | 1.52x |
| fuzzy, 8 clients, throughput | queries/s | 728 (722-731) | 1,127 (1,127-1,129) | 1.55x |
| fuzzy, 32 clients, p50 | ms | 39.9 (39.3-40.3) | 26 (26-26.1) | 1.54x |
| fuzzy, 32 clients, p99 | ms | 102 (99.9-102) | 62.9 (62.6-63.4) | 1.62x |
| fuzzy, 32 clients, throughput | queries/s | 740 (733-745) | 1,146 (1,144-1,146) | 1.55x |
| wildcard, 1 client, p50 | ms | 0.365 (0.352-0.374) | 0.15 (0.149-0.152) | 2.43x |
| wildcard, 1 client, p99 | ms | 0.49 (0.482-0.497) | 0.192 (0.191-0.194) | 2.55x |
| wildcard, 1 client, throughput | queries/s | 2,927 (2,877-3,071) | 6,503 (6,434-6,557) | 2.22x |
| wildcard, 8 clients, p50 | ms | 0.623 (0.603-0.628) | 0.252 (0.252-0.253) | 2.47x |
| wildcard, 8 clients, p99 | ms | 1.33 (1.29-1.39) | 0.464 (0.461-0.464) | 2.88x |
| wildcard, 8 clients, throughput | queries/s | 12,558 (12,313-12,894) | 29,939 (29,916-29,989) | 2.38x |
| wildcard, 32 clients, p50 | ms | 1.44 (1.42-1.48) | 0.625 (0.624-0.626) | 2.31x |
| wildcard, 32 clients, p99 | ms | 11.2 (10.5-11.4) | 3.58 (3.56-3.6) | 3.12x |
| wildcard, 32 clients, throughput | queries/s | 14,254 (14,132-14,898) | 36,959 (36,937-36,985) | 2.59x |
| facet, 1 client, p50 | ms | 0.383 (0.365-0.383) | 0.201 (0.201-0.204) | 1.91x |
| facet, 1 client, p99 | ms | 7.05 (7.03-7.96) | 3.15 (3.15-3.16) | 2.24x |
| facet, 1 client, throughput | queries/s | 1,474 (1,398-1,524) | 2,894 (2,886-2,912) | 1.96x |
| facet, 8 clients, p50 | ms | 0.742 (0.721-0.743) | 0.346 (0.345-0.346) | 2.14x |
| facet, 8 clients, p99 | ms | 11.7 (11.6-12.9) | 5.19 (5.18-5.21) | 2.25x |
| facet, 8 clients, throughput | queries/s | 6,612 (6,322-6,713) | 13,948 (13,901-13,970) | 2.11x |
| facet, 32 clients, p50 | ms | 2.21 (2.1-2.25) | 1.44 (1.43-1.45) | 1.53x |
| facet, 32 clients, p99 | ms | 41 (40.7-45.6) | 10.3 (10.3-10.4) | 3.97x |
| facet, 32 clients, throughput | queries/s | 7,144 (6,779-7,283) | 14,835 (14,797-14,878) | 2.08x |
| sort, 1 client, p50 | ms | 0.382 (0.364-0.39) | 0.177 (0.177-0.178) | 2.16x |
| sort, 1 client, p99 | ms | 0.661 (0.652-0.691) | 0.276 (0.276-0.276) | 2.39x |
| sort, 1 client, throughput | queries/s | 2,381 (2,314-2,460) | 5,372 (5,349-5,383) | 2.26x |
| sort, 8 clients, p50 | ms | 0.693 (0.679-0.693) | 0.274 (0.273-0.274) | 2.53x |
| sort, 8 clients, p99 | ms | 1.6 (1.59-1.64) | 0.497 (0.494-0.498) | 3.21x |
| sort, 8 clients, throughput | queries/s | 10,466 (10,396-10,549) | 27,372 (27,354-27,428) | 2.62x |
| sort, 32 clients, p50 | ms | 1.73 (1.69-1.76) | 0.696 (0.694-0.697) | 2.49x |
| sort, 32 clients, p99 | ms | 12.9 (12.8-13.1) | 3.92 (3.91-3.93) | 3.30x |
| sort, 32 clients, throughput | queries/s | 11,797 (11,673-12,002) | 32,921 (32,846-32,947) | 2.79x |
| highlight, 1 client, p50 | ms | 0.549 (0.535-0.553) | 0.21 (0.209-0.21) | 2.61x |
| highlight, 1 client, p99 | ms | 0.693 (0.685-0.7) | 0.274 (0.274-0.275) | 2.53x |
| highlight, 1 client, throughput | queries/s | 1,778 (1,763-1,818) | 4,552 (4,535-4,556) | 2.56x |
| highlight, 8 clients, p50 | ms | 0.897 (0.871-0.898) | 0.331 (0.331-0.331) | 2.71x |
| highlight, 8 clients, p99 | ms | 1.9 (1.88-1.99) | 0.523 (0.522-0.523) | 3.64x |
| highlight, 8 clients, throughput | queries/s | 8,051 (7,972-8,267) | 22,431 (22,429-22,466) | 2.79x |
| highlight, 32 clients, p50 | ms | 2.35 (2.33-2.44) | 0.764 (0.761-0.765) | 3.07x |
| highlight, 32 clients, p99 | ms | 14.9 (14.9-15.3) | 4.01 (4-4.02) | 3.72x |
| highlight, 32 clients, throughput | queries/s | 9,046 (9,022-9,300) | 30,265 (30,248-30,351) | 3.35x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.62-1.64) | 1.06 (1.05-1.06) | 1.53x |
| vector-ann, 1 client, p99 | ms | 2.12 (2.12-2.16) | 1.17 (1.16-1.18) | 1.81x |
| vector-ann, 1 client, throughput | queries/s | 615 (613-616) | 937 (936-946) | 1.52x |
| vector-ann, 8 clients, p50 | ms | 8.04 (7.88-8.21) | 4.21 (4.2-4.21) | 1.91x |
| vector-ann, 8 clients, p99 | ms | 16.9 (16.6-17.2) | 7.14 (7.1-7.19) | 2.37x |
| vector-ann, 8 clients, throughput | queries/s | 956 (941-972) | 1,812 (1,811-1,825) | 1.89x |
| vector-ann, 32 clients, p50 | ms | 29.9 (29.1-30) | 16.3 (16.3-16.3) | 1.84x |
| vector-ann, 32 clients, p99 | ms | 53.8 (53.6-55.6) | 37.9 (37.3-38.2) | 1.42x |
| vector-ann, 32 clients, throughput | queries/s | 1,043 (1,043-1,071) | 1,854 (1,854-1,857) | 1.78x |
| vector-exact, 1 client, p50 | ms | 17.1 (17-17.2) | 5.35 (5.29-5.36) | 3.19x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.2-18.4) | 6.9 (6.81-6.93) | 2.65x |
| vector-exact, 1 client, throughput | queries/s | 58.3 (57.7-58.6) | 183 (183-186) | 3.15x |
| vector-exact, 8 clients, p50 | ms | 42.1 (41.3-42.2) | 23.8 (21.8-28.1) | 1.77x |
| vector-exact, 8 clients, p99 | ms | 62.1 (61.9-62.9) | 32.5 (28.1-33.4) | 1.91x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-189) | 339 (307-342) | 1.82x |
| vector-exact, 32 clients, p50 | ms | 167 (167-168) | 77.3 (76.9-77.8) | 2.16x |
| vector-exact, 32 clients, p99 | ms | 224 (223-232) | 98.1 (97.1-107) | 2.28x |
| vector-exact, 32 clients, throughput | queries/s | 192 (190-193) | 441 (429-441) | 2.29x |
| peak RSS over the run | MiB | 3,288 (2,333-3,336) | 1,941 (1,925-1,975) | 1.69x |
| RSS at the end | MiB | 2,120 (1,745-2,133) | 872 (870-884) | 2.43x |
| Java heap used at the end | MiB | 236 (121-456) | n/a | n/a |
| disk at the end | MiB | 543 (519-549) | 469 (468-469) | 1.16x |
| restart with built indexes, to healthy | s | 2.83 (2.8-2.86) | 0.709 (0.706-0.712) | 4.00x |
| restart with built indexes, to first query | s | 3.24 (3.08-3.38) | 0.709 (0.707-0.713) | 4.56x |
| RSS after the restart | MiB | 658 (520-691) | 360 (359-363) | 1.83x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 937 queries per second and Java 615. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound at 32 clients** has almost the same median latency on both images (1.11x); decaf's
  p99 and throughput are better.
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 74,180 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 615 queries per second at 1 client, 956 at 8 (1.6x) and
  1,043 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 17.3 to 20.2 in the Java
  rounds and 26.2 to 31.3 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.49 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261224T091556-recall)) | 0.3940 | 0.4855 | 0.0 | 0.1 | 73 of 200 | 87 of 200 |
| 2 ([data](results/20261224T091556-recall-build2)) | 0.4315 | 0.4560 | 0.0 | 0.1 | 85 of 200 | 93 of 200 |
| 3 ([data](results/20261224T091556-recall-build3)) | 0.3965 | 0.4765 | 0.1 | 0.1 | 84 of 200 | 100 of 200 |

Java's mean recall ranged from 0.3940 to 0.4315 and decaf's from 0.4560 to 0.4855. The ranges do
not overlap: decaf's recall was higher in all three builds, by 0.02 to 0.09. Three builds are a small
sample. In any case decaf does not buy its vector speed with worse results.

Exact search returned the same top 10 ids with the same scores on both images for all 200
queries in every build, in the same order. The recall of both images is low because the vectors
are uniformly random, which puts most vectors at a similar distance from any query and makes
approximate search hard; 100 candidates is also a small number for 768 dimensions.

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

- **Request.** A text query is a `search` command with `$db`, `collectionUUID`, `query` and
  `cursorOptions.batchSize` 10. The first three after the command name are the required fields of
  the search command (`SearchCommandDefinition.java`). A vector query is a `vectorSearch` command
  with `$db`, `collectionUUID`, `index`, `path`, `queryVector`, `limit`, and `numCandidates` or
  `exact: true`. Its required command fields are `$db` and `collectionUUID`
  (`VectorSearchCommandDefinition.java`); the others are the vector query itself. Both commands
  have optional fields that the benchmark does not send, such as `explain`, `viewName` or
  `deadlineTimestampMs`. We did not record mongod's traffic, so we have not checked which fields
  mongod sends.
- **Method.** A `search` command goes on the `search` method and a `vectorSearch` command on the
  `vectorSearch` method. mongot's own test client opens a stream on the matching method for each
  (`GrpcStreamingClient.java`).
  Java mongot serves both methods with the same handler (`GrpcStreamingServer.java`, lines
  296-298), so for Java the method a query arrives on makes no difference to the work done. We
  have not checked mongod's own code for how it picks the method.
- **Reply.** A cursor with the first batch of hits, each an `_id` and a score; `vars` with the
  facet counts for the facet queries; and `ok: 1`. mongod would then fetch the documents itself.
- **Streams.** Each client has its own HTTP/2 connection and opens a new stream per query. When
  a reply leaves a cursor open, the client sends `killCursors` on the same stream and waits for
  its reply. The latency of the query includes that round trip. How often each image leaves a
  cursor open is listed with the results.

The load client runs on its own cores. The results discuss whether it limits the rates.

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
