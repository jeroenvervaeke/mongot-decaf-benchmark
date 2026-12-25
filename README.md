<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.18`, which the run below used, are release candidates.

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
Run of 25 December 2026. The raw data is in [`results/20261225T033110/`](results/20261225T033110): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.18` (amd64 image `sha256:0117d76f…ab48`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 2.08 (1.94-2.17) | 0.436 (0.306-1.03) | 4.76x |
| RSS 5 s after start, no indexes | MiB | 342 (331-344) | 23.1 (22.1-23.4) | 14.79x |
| initial sync, text documents | docs/s | 91,131 (90,436-91,371) | 191,928 (191,438-195,111) | 2.11x |
| initial sync, 768-dim vectors | docs/s | 5,880 (5,820-5,896) | 6,969 (6,560-6,974) | 1.19x |
| lag at 1000 writes/s, p50 | ms | 1,011 (872-1,011) | < 1 (< 1-2.73) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,052 (1,049-1,053) | 5.26 (5.19-5.35) | 200x |
| term, 1 client, p50 | ms | 0.245 (0.236-0.253) | 0.082 (0.082-0.082) | 2.99x |
| term, 1 client, p99 | ms | 0.429 (0.422-0.459) | 0.104 (0.103-0.104) | 4.12x |
| term, 1 client, throughput | queries/s | 3,908 (3,740-3,990) | 11,792 (11,702-11,811) | 3.02x |
| term, 8 clients, p50 | ms | 0.446 (0.426-0.45) | 0.129 (0.129-0.13) | 3.46x |
| term, 8 clients, p99 | ms | 1.08 (1.08-1.13) | 0.213 (0.212-0.215) | 5.08x |
| term, 8 clients, throughput | queries/s | 16,104 (15,912-16,597) | 58,376 (58,092-58,439) | 3.62x |
| term, 32 clients, p50 | ms | 1.21 (1.17-1.22) | 0.328 (0.328-0.329) | 3.69x |
| term, 32 clients, p99 | ms | 7.51 (6.56-7.56) | 1.19 (1.18-1.21) | 6.29x |
| term, 32 clients, throughput | queries/s | 18,882 (18,742-20,123) | 81,994 (81,994-82,282) | 4.34x |
| phrase, 1 client, p50 | ms | 0.252 (0.239-0.256) | 0.104 (0.102-0.104) | 2.42x |
| phrase, 1 client, p99 | ms | 1.42 (1.41-1.42) | 0.453 (0.451-0.453) | 3.13x |
| phrase, 1 client, throughput | queries/s | 2,826 (2,792-2,922) | 7,612 (7,608-7,719) | 2.69x |
| phrase, 8 clients, p50 | ms | 0.463 (0.449-0.48) | 0.2 (0.199-0.2) | 2.31x |
| phrase, 8 clients, p99 | ms | 2.44 (2.43-2.49) | 1.26 (1.26-1.26) | 1.94x |
| phrase, 8 clients, throughput | queries/s | 12,359 (12,102-12,612) | 26,962 (26,920-27,045) | 2.18x |
| phrase, 32 clients, p50 | ms | 1.21 (1.16-1.21) | 0.657 (0.655-0.658) | 1.84x |
| phrase, 32 clients, p99 | ms | 14.7 (14.5-14.8) | 5.9 (5.88-5.93) | 2.50x |
| phrase, 32 clients, throughput | queries/s | 13,649 (13,569-14,191) | 29,582 (29,460-29,593) | 2.17x |
| compound, 1 client, p50 | ms | 0.455 (0.434-0.46) | 0.248 (0.248-0.252) | 1.83x |
| compound, 1 client, p99 | ms | 1.09 (1.07-1.1) | 0.329 (0.328-0.334) | 3.30x |
| compound, 1 client, throughput | queries/s | 1,922 (1,904-2,019) | 3,949 (3,884-3,951) | 2.05x |
| compound, 8 clients, p50 | ms | 0.784 (0.759-0.801) | 0.447 (0.447-0.448) | 1.75x |
| compound, 8 clients, p99 | ms | 2 (1.99-2.05) | 0.84 (0.839-0.848) | 2.39x |
| compound, 8 clients, throughput | queries/s | 8,735 (8,583-9,015) | 16,711 (16,704-16,723) | 1.91x |
| compound, 32 clients, p50 | ms | 2.16 (2.04-2.16) | 1.34 (1.34-1.35) | 1.61x |
| compound, 32 clients, p99 | ms | 14.7 (14.4-15.1) | 5.83 (5.79-5.84) | 2.52x |
| compound, 32 clients, throughput | queries/s | 9,672 (9,538-10,080) | 18,529 (18,502-18,531) | 1.92x |
| fuzzy, 1 client, p50 | ms | 6.89 (6.78-6.94) | 3.11 (3.08-3.13) | 2.22x |
| fuzzy, 1 client, p99 | ms | 13 (12.9-13) | 6.14 (6.13-6.17) | 2.11x |
| fuzzy, 1 client, throughput | queries/s | 150 (148-152) | 327 (323-330) | 2.19x |
| fuzzy, 8 clients, p50 | ms | 10.9 (10.7-11) | 6.74 (6.73-6.75) | 1.62x |
| fuzzy, 8 clients, p99 | ms | 23 (22.9-23.1) | 15.2 (15.2-15.3) | 1.51x |
| fuzzy, 8 clients, throughput | queries/s | 718 (713-729) | 1,142 (1,141-1,144) | 1.59x |
| fuzzy, 32 clients, p50 | ms | 40.4 (39.6-40.7) | 25.5 (25.4-25.6) | 1.58x |
| fuzzy, 32 clients, p99 | ms | 102 (101-103) | 63.5 (62.2-63.8) | 1.61x |
| fuzzy, 32 clients, throughput | queries/s | 730 (724-743) | 1,163 (1,162-1,164) | 1.59x |
| wildcard, 1 client, p50 | ms | 0.369 (0.348-0.371) | 0.148 (0.148-0.149) | 2.49x |
| wildcard, 1 client, p99 | ms | 0.488 (0.469-0.492) | 0.191 (0.191-0.192) | 2.55x |
| wildcard, 1 client, throughput | queries/s | 2,898 (2,897-3,061) | 6,619 (6,595-6,639) | 2.28x |
| wildcard, 8 clients, p50 | ms | 0.63 (0.593-0.64) | 0.24 (0.24-0.241) | 2.62x |
| wildcard, 8 clients, p99 | ms | 1.37 (1.31-1.41) | 0.446 (0.444-0.446) | 3.07x |
| wildcard, 8 clients, throughput | queries/s | 12,438 (12,137-12,885) | 31,478 (31,417-31,534) | 2.53x |
| wildcard, 32 clients, p50 | ms | 1.45 (1.43-1.5) | 0.594 (0.592-0.595) | 2.43x |
| wildcard, 32 clients, p99 | ms | 11.4 (10.2-11.5) | 3.35 (3.34-3.37) | 3.39x |
| wildcard, 32 clients, throughput | queries/s | 14,112 (13,848-14,991) | 39,370 (39,292-39,386) | 2.79x |
| facet, 1 client, p50 | ms | 0.388 (0.366-0.394) | 0.201 (0.197-0.201) | 1.93x |
| facet, 1 client, p99 | ms | 6.56 (6.54-7.13) | 3.11 (3.1-3.12) | 2.11x |
| facet, 1 client, throughput | queries/s | 1,498 (1,454-1,535) | 2,920 (2,917-2,970) | 1.95x |
| facet, 8 clients, p50 | ms | 0.74 (0.699-0.766) | 0.338 (0.338-0.339) | 2.19x |
| facet, 8 clients, p99 | ms | 11.2 (10.8-11.9) | 5.15 (5.14-5.15) | 2.18x |
| facet, 8 clients, throughput | queries/s | 6,779 (6,421-6,933) | 14,186 (14,178-14,187) | 2.09x |
| facet, 32 clients, p50 | ms | 2.15 (2.06-2.26) | 1.4 (1.39-1.4) | 1.54x |
| facet, 32 clients, p99 | ms | 39.5 (38.1-42) | 10.3 (10.3-10.3) | 3.84x |
| facet, 32 clients, throughput | queries/s | 7,320 (6,954-7,439) | 15,139 (15,117-15,158) | 2.07x |
| sort, 1 client, p50 | ms | 0.395 (0.369-0.396) | 0.176 (0.176-0.177) | 2.24x |
| sort, 1 client, p99 | ms | 0.671 (0.631-0.687) | 0.273 (0.271-0.273) | 2.46x |
| sort, 1 client, throughput | queries/s | 2,308 (2,286-2,467) | 5,388 (5,385-5,400) | 2.33x |
| sort, 8 clients, p50 | ms | 0.707 (0.67-0.721) | 0.267 (0.266-0.268) | 2.65x |
| sort, 8 clients, p99 | ms | 1.61 (1.55-1.68) | 0.484 (0.484-0.485) | 3.33x |
| sort, 8 clients, throughput | queries/s | 10,264 (10,080-10,843) | 27,947 (27,916-28,099) | 2.72x |
| sort, 32 clients, p50 | ms | 1.77 (1.68-1.81) | 0.673 (0.671-0.675) | 2.63x |
| sort, 32 clients, p99 | ms | 13.1 (12.7-13.4) | 3.81 (3.78-3.82) | 3.44x |
| sort, 32 clients, throughput | queries/s | 11,511 (11,368-12,236) | 34,003 (33,985-34,096) | 2.95x |
| highlight, 1 client, p50 | ms | 0.555 (0.524-0.568) | 0.202 (0.2-0.203) | 2.75x |
| highlight, 1 client, p99 | ms | 0.7 (0.668-0.745) | 0.267 (0.265-0.269) | 2.62x |
| highlight, 1 client, throughput | queries/s | 1,757 (1,714-1,856) | 4,698 (4,683-4,753) | 2.67x |
| highlight, 8 clients, p50 | ms | 0.911 (0.864-0.918) | 0.321 (0.32-0.322) | 2.84x |
| highlight, 8 clients, p99 | ms | 1.89 (1.87-1.91) | 0.508 (0.506-0.51) | 3.72x |
| highlight, 8 clients, throughput | queries/s | 7,991 (7,887-8,318) | 23,126 (23,009-23,138) | 2.89x |
| highlight, 32 clients, p50 | ms | 2.42 (2.32-2.47) | 0.734 (0.731-0.739) | 3.30x |
| highlight, 32 clients, p99 | ms | 15.2 (14.7-15.5) | 3.9 (3.87-3.9) | 3.90x |
| highlight, 32 clients, throughput | queries/s | 8,900 (8,783-9,386) | 31,475 (31,379-31,593) | 3.54x |
| vector-ann, 1 client, p50 | ms | 1.62 (1.55-1.63) | 1.09 (1.09-1.09) | 1.49x |
| vector-ann, 1 client, p99 | ms | 2.18 (2.12-2.24) | 1.21 (1.19-1.22) | 1.80x |
| vector-ann, 1 client, throughput | queries/s | 615 (612-633) | 910 (910-912) | 1.48x |
| vector-ann, 8 clients, p50 | ms | 7.93 (7.75-8.02) | 4.21 (4.2-4.21) | 1.88x |
| vector-ann, 8 clients, p99 | ms | 17.1 (16.3-17.2) | 7.22 (7.19-7.3) | 2.37x |
| vector-ann, 8 clients, throughput | queries/s | 961 (957-987) | 1,812 (1,808-1,813) | 1.89x |
| vector-ann, 32 clients, p50 | ms | 29.9 (28.6-29.9) | 16.3 (16.3-16.3) | 1.83x |
| vector-ann, 32 clients, p99 | ms | 55.3 (54.9-55.7) | 37.6 (37.4-37.9) | 1.47x |
| vector-ann, 32 clients, throughput | queries/s | 1,044 (1,041-1,080) | 1,855 (1,854-1,858) | 1.78x |
| vector-exact, 1 client, p50 | ms | 17 (16.8-17.3) | 5.36 (5.3-5.44) | 3.17x |
| vector-exact, 1 client, p99 | ms | 18.2 (17.9-18.5) | 6.92 (6.85-6.98) | 2.63x |
| vector-exact, 1 client, throughput | queries/s | 58.7 (57.5-59.1) | 183 (180-185) | 3.12x |
| vector-exact, 8 clients, p50 | ms | 42 (42-42.2) | 23 (22.9-25.9) | 1.83x |
| vector-exact, 8 clients, p99 | ms | 63.7 (61.7-64.4) | 33.5 (32.3-33.8) | 1.90x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-187) | 329 (320-330) | 1.76x |
| vector-exact, 32 clients, p50 | ms | 169 (169-169) | 76 (75.3-76.1) | 2.23x |
| vector-exact, 32 clients, p99 | ms | 225 (215-239) | 96.5 (95.7-97.5) | 2.34x |
| vector-exact, 32 clients, throughput | queries/s | 190 (189-190) | 446 (444-449) | 2.35x |
| peak RSS over the run | MiB | 2,546 (2,257-2,677) | 1,859 (1,836-1,950) | 1.37x |
| RSS at the end | MiB | 2,068 (1,800-2,135) | 884 (880-887) | 2.34x |
| Java heap used at the end | MiB | 458 (141-618) | n/a | n/a |
| disk at the end | MiB | 535 (490-555) | 469 (469-469) | 1.14x |
| restart with built indexes, to healthy | s | 2.83 (2.79-2.86) | 0.748 (0.731-0.821) | 3.78x |
| restart with built indexes, to first query | s | 3.32 (3.16-3.47) | 0.749 (0.731-0.822) | 4.43x |
| RSS after the restart | MiB | 607 (604-807) | 365 (364-369) | 1.66x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 910 queries per second and Java 615. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Decaf
  answered 18,529 compound queries per second at 32 clients and Java 9,672 (1.92x).
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 81,994 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 615 queries per second at 1 client, 961 at 8 (1.6x) and
  1,044 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 17.4 to 19.2 in the Java
  rounds and 23.2 to 28.1 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.37 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261225T033110-recall)) | 0.4040 | 0.4665 | 0.0 | 0.1 | 91 of 200 | 101 of 200 |
| 2 ([data](results/20261225T033110-recall-build2)) | 0.4230 | 0.4820 | 0.0 | 0.1 | 101 of 200 | 102 of 200 |
| 3 ([data](results/20261225T033110-recall-build3)) | 0.4135 | 0.4790 | 0.0 | 0.1 | 91 of 200 | 101 of 200 |

Java's mean recall ranged from 0.4040 to 0.4230 and decaf's from 0.4665 to 0.4820. The ranges do
not overlap: decaf's recall was higher in all three builds, by 0.06 to 0.07. Three builds are a small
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
