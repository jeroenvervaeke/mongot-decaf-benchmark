<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.19`, which the run below used, are release candidates.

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
Run of 25 December 2026. The raw data is in [`results/20261225T141147/`](results/20261225T141147): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.19` (amd64 image `sha256:67eb6a99…0f66`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 2.01 (1.91-2.05) | 0.357 (0.318-0.392) | 5.62x |
| RSS 5 s after start, no indexes | MiB | 349 (335-352) | 22.7 (22.3-22.7) | 15.37x |
| initial sync, text documents | docs/s | 91,932 (91,338-92,893) | 195,231 (193,075-197,344) | 2.12x |
| initial sync, 768-dim vectors | docs/s | 5,899 (5,776-5,921) | 6,461 (6,424-6,955) | 1.10x |
| lag at 1000 writes/s, p50 | ms | 1,016 (991-1,020) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,087 (1,034-1,089) | 5.44 (5.43-5.68) | 200x |
| term, 1 client, p50 | ms | 0.234 (0.23-0.247) | 0.083 (0.081-0.083) | 2.82x |
| term, 1 client, p99 | ms | 0.428 (0.424-0.444) | 0.105 (0.104-0.105) | 4.08x |
| term, 1 client, throughput | queries/s | 4,031 (3,831-4,097) | 11,638 (11,583-11,881) | 2.89x |
| term, 8 clients, p50 | ms | 0.423 (0.42-0.44) | 0.129 (0.129-0.13) | 3.28x |
| term, 8 clients, p99 | ms | 1.04 (1.02-1.08) | 0.214 (0.212-0.216) | 4.86x |
| term, 8 clients, throughput | queries/s | 17,052 (16,300-17,064) | 58,276 (58,134-58,636) | 3.42x |
| term, 32 clients, p50 | ms | 1.19 (1.17-1.2) | 0.328 (0.328-0.329) | 3.62x |
| term, 32 clients, p99 | ms | 6.59 (6.35-7.4) | 1.2 (1.19-1.21) | 5.47x |
| term, 32 clients, throughput | queries/s | 19,971 (19,145-20,056) | 82,087 (81,796-82,105) | 4.11x |
| phrase, 1 client, p50 | ms | 0.241 (0.24-0.246) | 0.104 (0.104-0.105) | 2.32x |
| phrase, 1 client, p99 | ms | 1.36 (1.36-1.42) | 0.448 (0.445-0.449) | 3.03x |
| phrase, 1 client, throughput | queries/s | 2,947 (2,866-2,952) | 7,636 (7,554-7,648) | 2.59x |
| phrase, 8 clients, p50 | ms | 0.449 (0.444-0.459) | 0.202 (0.202-0.202) | 2.22x |
| phrase, 8 clients, p99 | ms | 2.32 (2.31-2.42) | 1.25 (1.24-1.25) | 1.86x |
| phrase, 8 clients, throughput | queries/s | 12,772 (12,480-12,898) | 26,840 (26,831-26,910) | 2.10x |
| phrase, 32 clients, p50 | ms | 1.17 (1.16-1.2) | 0.663 (0.662-0.664) | 1.77x |
| phrase, 32 clients, p99 | ms | 14.2 (14.1-14.7) | 5.87 (5.85-5.87) | 2.42x |
| phrase, 32 clients, throughput | queries/s | 14,396 (13,891-14,422) | 29,479 (29,409-29,502) | 2.05x |
| compound, 1 client, p50 | ms | 0.436 (0.435-0.445) | 0.252 (0.252-0.253) | 1.73x |
| compound, 1 client, p99 | ms | 1.07 (1.06-1.08) | 0.333 (0.333-0.334) | 3.22x |
| compound, 1 client, throughput | queries/s | 2,017 (1,967-2,027) | 3,875 (3,874-3,888) | 1.92x |
| compound, 8 clients, p50 | ms | 0.752 (0.749-0.779) | 0.448 (0.447-0.451) | 1.68x |
| compound, 8 clients, p99 | ms | 1.95 (1.91-2.03) | 0.845 (0.844-0.847) | 2.31x |
| compound, 8 clients, throughput | queries/s | 9,103 (8,786-9,179) | 16,681 (16,604-16,706) | 1.83x |
| compound, 32 clients, p50 | ms | 2.06 (2.02-2.13) | 1.35 (1.35-1.35) | 1.53x |
| compound, 32 clients, p99 | ms | 14.5 (14.3-14.8) | 5.81 (5.81-5.84) | 2.49x |
| compound, 32 clients, throughput | queries/s | 10,140 (9,785-10,221) | 18,446 (18,426-18,450) | 1.82x |
| fuzzy, 1 client, p50 | ms | 6.81 (6.71-6.83) | 0.745 (0.744-0.746) | 9.14x |
| fuzzy, 1 client, p99 | ms | 12.9 (12.6-13) | 1.21 (1.21-1.21) | 10.65x |
| fuzzy, 1 client, throughput | queries/s | 152 (151-154) | 1,246 (1,243-1,248) | 8.22x |
| fuzzy, 8 clients, p50 | ms | 10.8 (10.7-10.9) | 2.7 (2.69-2.7) | 4.02x |
| fuzzy, 8 clients, p99 | ms | 22.6 (22.3-23.3) | 7.98 (7.93-8.05) | 2.83x |
| fuzzy, 8 clients, throughput | queries/s | 725 (719-737) | 2,560 (2,553-2,564) | 3.53x |
| fuzzy, 32 clients, p50 | ms | 40 (39.4-40.2) | 9.88 (9.83-9.91) | 4.05x |
| fuzzy, 32 clients, p99 | ms | 101 (99.4-102) | 30.1 (29.6-30.4) | 3.35x |
| fuzzy, 32 clients, throughput | queries/s | 738 (736-747) | 2,871 (2,870-2,875) | 3.89x |
| wildcard, 1 client, p50 | ms | 0.359 (0.349-0.359) | 0.149 (0.149-0.149) | 2.41x |
| wildcard, 1 client, p99 | ms | 0.478 (0.474-0.481) | 0.191 (0.19-0.191) | 2.50x |
| wildcard, 1 client, throughput | queries/s | 3,020 (2,994-3,075) | 6,593 (6,581-6,613) | 2.18x |
| wildcard, 8 clients, p50 | ms | 0.61 (0.6-0.617) | 0.241 (0.24-0.241) | 2.53x |
| wildcard, 8 clients, p99 | ms | 1.36 (1.3-1.43) | 0.446 (0.445-0.447) | 3.04x |
| wildcard, 8 clients, throughput | queries/s | 12,833 (12,396-12,888) | 31,419 (31,393-31,451) | 2.45x |
| wildcard, 32 clients, p50 | ms | 1.44 (1.41-1.49) | 0.593 (0.593-0.595) | 2.44x |
| wildcard, 32 clients, p99 | ms | 10.8 (10.3-11) | 3.36 (3.35-3.38) | 3.20x |
| wildcard, 32 clients, throughput | queries/s | 14,757 (14,320-14,876) | 39,246 (39,237-39,395) | 2.66x |
| facet, 1 client, p50 | ms | 0.37 (0.365-0.384) | 0.201 (0.198-0.201) | 1.84x |
| facet, 1 client, p99 | ms | 6.88 (6.54-7.82) | 3.05 (3.05-3.05) | 2.26x |
| facet, 1 client, throughput | queries/s | 1,521 (1,411-1,560) | 2,946 (2,937-2,990) | 1.94x |
| facet, 8 clients, p50 | ms | 0.702 (0.695-0.736) | 0.338 (0.338-0.339) | 2.08x |
| facet, 8 clients, p99 | ms | 11.4 (11.1-12.6) | 5.07 (5.06-5.07) | 2.25x |
| facet, 8 clients, throughput | queries/s | 6,919 (6,436-6,960) | 14,289 (14,238-14,299) | 2.07x |
| facet, 32 clients, p50 | ms | 2.04 (2.03-2.2) | 1.39 (1.39-1.39) | 1.47x |
| facet, 32 clients, p99 | ms | 40.2 (39.5-44) | 10.1 (10-10.1) | 3.98x |
| facet, 32 clients, throughput | queries/s | 7,436 (6,928-7,489) | 15,243 (15,226-15,249) | 2.05x |
| sort, 1 client, p50 | ms | 0.376 (0.37-0.382) | 0.172 (0.172-0.173) | 2.19x |
| sort, 1 client, p99 | ms | 0.645 (0.64-0.652) | 0.265 (0.265-0.266) | 2.43x |
| sort, 1 client, throughput | queries/s | 2,421 (2,386-2,447) | 5,531 (5,505-5,538) | 2.28x |
| sort, 8 clients, p50 | ms | 0.684 (0.673-0.687) | 0.26 (0.259-0.26) | 2.63x |
| sort, 8 clients, p99 | ms | 1.58 (1.55-1.64) | 0.471 (0.47-0.472) | 3.35x |
| sort, 8 clients, throughput | queries/s | 10,605 (10,505-10,733) | 28,762 (28,746-28,778) | 2.71x |
| sort, 32 clients, p50 | ms | 1.72 (1.7-1.73) | 0.653 (0.649-0.655) | 2.64x |
| sort, 32 clients, p99 | ms | 12.7 (12.7-12.7) | 3.75 (3.72-3.77) | 3.37x |
| sort, 32 clients, throughput | queries/s | 11,944 (11,932-12,068) | 34,982 (34,966-35,089) | 2.93x |
| highlight, 1 client, p50 | ms | 0.534 (0.52-0.546) | 0.203 (0.2-0.203) | 2.63x |
| highlight, 1 client, p99 | ms | 0.719 (0.676-0.787) | 0.268 (0.267-0.269) | 2.68x |
| highlight, 1 client, throughput | queries/s | 1,817 (1,783-1,870) | 4,695 (4,688-4,761) | 2.58x |
| highlight, 8 clients, p50 | ms | 0.868 (0.856-0.895) | 0.32 (0.32-0.32) | 2.71x |
| highlight, 8 clients, p99 | ms | 1.88 (1.81-1.89) | 0.506 (0.505-0.507) | 3.72x |
| highlight, 8 clients, throughput | queries/s | 8,286 (8,053-8,438) | 23,175 (23,168-23,194) | 2.80x |
| highlight, 32 clients, p50 | ms | 2.33 (2.27-2.39) | 0.733 (0.73-0.735) | 3.18x |
| highlight, 32 clients, p99 | ms | 14.8 (14.8-15.2) | 3.88 (3.86-3.9) | 3.82x |
| highlight, 32 clients, throughput | queries/s | 9,338 (9,025-9,452) | 31,564 (31,502-31,667) | 3.38x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.62-1.63) | 1.03 (1.03-1.05) | 1.59x |
| vector-ann, 1 client, p99 | ms | 2.14 (2.13-2.16) | 1.16 (1.15-1.17) | 1.84x |
| vector-ann, 1 client, throughput | queries/s | 611 (609-614) | 966 (947-967) | 1.58x |
| vector-ann, 8 clients, p50 | ms | 8.25 (8.11-8.34) | 4.2 (4.19-4.22) | 1.97x |
| vector-ann, 8 clients, p99 | ms | 17.2 (16.8-17.3) | 7.14 (7.1-7.19) | 2.41x |
| vector-ann, 8 clients, throughput | queries/s | 930 (925-949) | 1,820 (1,806-1,821) | 1.96x |
| vector-ann, 32 clients, p50 | ms | 30.8 (29.9-31.3) | 16.3 (16.1-16.3) | 1.89x |
| vector-ann, 32 clients, p99 | ms | 56.4 (54.8-59.1) | 37.9 (37.7-38.2) | 1.49x |
| vector-ann, 32 clients, throughput | queries/s | 1,005 (1,002-1,042) | 1,856 (1,854-1,864) | 1.85x |
| vector-exact, 1 client, p50 | ms | 17.1 (17.1-17.2) | 5.31 (5.3-5.35) | 3.22x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.3-18.4) | 6.89 (6.85-6.92) | 2.66x |
| vector-exact, 1 client, throughput | queries/s | 58.3 (58-58.3) | 185 (183-185) | 3.17x |
| vector-exact, 8 clients, p50 | ms | 41.6 (41.5-42) | 29 (25.9-29.7) | 1.43x |
| vector-exact, 8 clients, p99 | ms | 63.2 (62.2-63.3) | 33.6 (30.9-33.9) | 1.88x |
| vector-exact, 8 clients, throughput | queries/s | 188 (187-189) | 305 (302-322) | 1.62x |
| vector-exact, 32 clients, p50 | ms | 170 (169-171) | 76.8 (76.3-76.8) | 2.21x |
| vector-exact, 32 clients, p99 | ms | 228 (222-234) | 95.1 (94.9-99.7) | 2.39x |
| vector-exact, 32 clients, throughput | queries/s | 189 (189-189) | 443 (441-444) | 2.34x |
| peak RSS over the run | MiB | 3,186 (2,793-3,841) | 1,521 (1,509-1,528) | 2.09x |
| RSS at the end | MiB | 2,129 (2,057-2,194) | 884 (870-885) | 2.41x |
| Java heap used at the end | MiB | 577 (146-592) | n/a | n/a |
| disk at the end | MiB | 554 (498-555) | 469 (469-469) | 1.18x |
| restart with built indexes, to healthy | s | 2.78 (2.76-2.79) | 0.743 (0.735-0.744) | 3.74x |
| restart with built indexes, to first query | s | 3.03 (2.94-3.32) | 0.744 (0.736-0.745) | 4.07x |
| RSS after the restart | MiB | 585 (554-727) | 362 (361-367) | 1.62x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 966 queries per second and Java 611. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Decaf
  answered 18,446 compound queries per second at 32 clients and Java 10,140 (1.82x).
- **Fuzzy**: since rc3.19, decaf sums the scores of a disjunction of many terms, such as the
  terms a fuzzy query expands to, once per block of documents instead of walking every term
  separately. The scores are the same as before. Decaf answered 1,246 fuzzy queries per second
  at 1 client and Java 152 (8.22x); at 32 clients 2,871 and 738 (3.89x).
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 82,087 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 611 queries per second at 1 client, 930 at 8 (1.5x) and
  1,005 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 18.5 to 20.5 in the Java
  rounds and 21.5 to 29.7 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.43 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261225T141147-recall)) | 0.3980 | 0.4760 | 0.0 | 0.1 | 79 of 200 | 94 of 200 |
| 2 ([data](results/20261225T141147-recall-build2)) | 0.3955 | 0.4695 | 0.0 | 0.0 | 90 of 200 | 99 of 200 |
| 3 ([data](results/20261225T141147-recall-build3)) | 0.3995 | 0.4835 | 0.0 | 0.1 | 79 of 200 | 105 of 200 |

Java's mean recall ranged from 0.3955 to 0.3995 and decaf's from 0.4695 to 0.4835. The ranges do
not overlap: decaf's recall was higher in all three builds, by 0.07 to 0.08. Three builds are a small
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
