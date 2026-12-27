<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.24`, which the run below used, are release candidates.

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
Run of 27 December 2026. The raw data is in [`results/20261227T061138/`](results/20261227T061138): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.24` (amd64 image `sha256:a40c5e6a…6bad6`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 170 (170-170) | 3.30x |
| start, empty data directory, to healthy | s | 1.93 (1.91-2.24) | 0.393 (0.389-0.402) | 4.92x |
| RSS 5 s after start, no indexes | MiB | 340 (327-348) | 22.4 (22.3-23.8) | 15.20x |
| initial sync, text documents | docs/s | 92,158 (90,860-93,044) | 194,135 (191,102-201,527) | 2.11x |
| initial sync, 768-dim vectors | docs/s | 5,608 (5,562-5,798) | 10,481 (10,187-10,941) | 1.87x |
| lag at 1000 writes/s, p50 | ms | 1,019 (1,010-1,020) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,078 (1,076-1,087) | 5.55 (4.66-5.56) | 194x |
| term, 1 client, p50 | ms | 0.251 (0.249-0.257) | 0.079 (0.076-0.079) | 3.18x |
| term, 1 client, p99 | ms | 0.441 (0.425-0.451) | 0.101 (0.099-0.103) | 4.37x |
| term, 1 client, throughput | queries/s | 3,772 (3,731-3,857) | 12,297 (12,202-12,690) | 3.26x |
| term, 8 clients, p50 | ms | 0.446 (0.439-0.447) | 0.141 (0.14-0.141) | 3.16x |
| term, 8 clients, p99 | ms | 1.05 (1.01-1.08) | 0.282 (0.28-0.283) | 3.72x |
| term, 8 clients, throughput | queries/s | 16,120 (16,077-16,280) | 50,593 (50,375-50,757) | 3.14x |
| term, 32 clients, p50 | ms | 1.21 (1.18-1.24) | 0.343 (0.343-0.344) | 3.54x |
| term, 32 clients, p99 | ms | 7.15 (6.97-7.62) | 0.835 (0.821-0.836) | 8.56x |
| term, 32 clients, throughput | queries/s | 18,956 (18,840-19,238) | 86,520 (86,302-86,784) | 4.56x |
| phrase, 1 client, p50 | ms | 0.25 (0.246-0.251) | 0.101 (0.101-0.101) | 2.48x |
| phrase, 1 client, p99 | ms | 1.42 (1.41-1.43) | 0.452 (0.45-0.452) | 3.14x |
| phrase, 1 client, throughput | queries/s | 2,837 (2,827-2,865) | 7,838 (7,819-7,845) | 2.76x |
| phrase, 8 clients, p50 | ms | 0.462 (0.461-0.479) | 0.213 (0.213-0.214) | 2.17x |
| phrase, 8 clients, p99 | ms | 2.42 (2.39-2.42) | 1.33 (1.31-1.34) | 1.81x |
| phrase, 8 clients, throughput | queries/s | 12,390 (12,169-12,491) | 25,461 (25,351-25,527) | 2.05x |
| phrase, 32 clients, p50 | ms | 1.18 (1.17-1.22) | 0.741 (0.741-0.742) | 1.60x |
| phrase, 32 clients, p99 | ms | 14.8 (14.6-14.9) | 4.73 (4.7-4.73) | 3.13x |
| phrase, 32 clients, throughput | queries/s | 13,833 (13,686-13,923) | 31,109 (31,078-31,111) | 2.25x |
| compound, 1 client, p50 | ms | 0.463 (0.459-0.468) | 0.196 (0.193-0.197) | 2.36x |
| compound, 1 client, p99 | ms | 1.09 (1.07-1.1) | 0.287 (0.283-0.287) | 3.80x |
| compound, 1 client, throughput | queries/s | 1,885 (1,882-1,913) | 4,908 (4,896-4,992) | 2.60x |
| compound, 8 clients, p50 | ms | 0.795 (0.783-0.798) | 0.334 (0.334-0.336) | 2.38x |
| compound, 8 clients, p99 | ms | 2.06 (2-2.07) | 0.652 (0.651-0.665) | 3.16x |
| compound, 8 clients, throughput | queries/s | 8,638 (8,589-8,762) | 22,253 (22,142-22,275) | 2.58x |
| compound, 32 clients, p50 | ms | 2.12 (2.12-2.19) | 0.936 (0.932-0.937) | 2.26x |
| compound, 32 clients, p99 | ms | 14.8 (14.7-14.8) | 3.46 (3.46-3.48) | 4.27x |
| compound, 32 clients, throughput | queries/s | 9,733 (9,528-9,737) | 28,977 (28,941-29,061) | 2.98x |
| fuzzy, 1 client, p50 | ms | 6.7 (6.62-6.81) | 0.742 (0.737-0.747) | 9.03x |
| fuzzy, 1 client, p99 | ms | 12.7 (11.9-12.8) | 1.21 (1.21-1.22) | 10.49x |
| fuzzy, 1 client, throughput | queries/s | 154 (151-156) | 1,253 (1,244-1,261) | 8.13x |
| fuzzy, 8 clients, p50 | ms | 10.6 (10.4-10.8) | 2.69 (2.69-2.7) | 3.92x |
| fuzzy, 8 clients, p99 | ms | 22.3 (21.5-22.9) | 8.1 (8.06-8.13) | 2.76x |
| fuzzy, 8 clients, throughput | queries/s | 739 (727-753) | 2,560 (2,557-2,564) | 3.46x |
| fuzzy, 32 clients, p50 | ms | 39.3 (38.6-40.1) | 9.69 (9.68-9.81) | 4.06x |
| fuzzy, 32 clients, p99 | ms | 98.1 (96.2-103) | 30.4 (30.3-30.7) | 3.23x |
| fuzzy, 32 clients, throughput | queries/s | 751 (734-764) | 2,898 (2,895-2,903) | 3.86x |
| wildcard, 1 client, p50 | ms | 0.362 (0.353-0.365) | 0.143 (0.142-0.144) | 2.53x |
| wildcard, 1 client, p99 | ms | 0.49 (0.488-0.495) | 0.187 (0.186-0.189) | 2.62x |
| wildcard, 1 client, throughput | queries/s | 2,957 (2,889-3,007) | 6,871 (6,803-6,887) | 2.32x |
| wildcard, 8 clients, p50 | ms | 0.618 (0.617-0.631) | 0.251 (0.251-0.252) | 2.46x |
| wildcard, 8 clients, p99 | ms | 1.49 (1.36-1.53) | 0.45 (0.449-0.451) | 3.31x |
| wildcard, 8 clients, throughput | queries/s | 12,212 (12,165-12,364) | 30,451 (30,335-30,452) | 2.49x |
| wildcard, 32 clients, p50 | ms | 1.5 (1.49-1.52) | 0.659 (0.658-0.66) | 2.27x |
| wildcard, 32 clients, p99 | ms | 10.6 (10.6-11) | 2.16 (2.15-2.17) | 4.90x |
| wildcard, 32 clients, throughput | queries/s | 14,263 (14,106-14,294) | 42,634 (42,574-42,677) | 2.99x |
| facet, 1 client, p50 | ms | 0.39 (0.389-0.391) | 0.173 (0.172-0.174) | 2.25x |
| facet, 1 client, p99 | ms | 7.1 (6.19-7.23) | 0.695 (0.693-0.696) | 10.22x |
| facet, 1 client, throughput | queries/s | 1,449 (1,446-1,531) | 4,887 (4,865-4,915) | 3.37x |
| facet, 8 clients, p50 | ms | 0.74 (0.732-0.757) | 0.292 (0.29-0.293) | 2.53x |
| facet, 8 clients, p99 | ms | 11.8 (10.6-11.8) | 1.12 (1.12-1.12) | 10.51x |
| facet, 8 clients, throughput | queries/s | 6,607 (6,601-6,778) | 23,402 (23,340-23,486) | 3.54x |
| facet, 32 clients, p50 | ms | 2.17 (2.16-2.24) | 0.845 (0.842-0.85) | 2.57x |
| facet, 32 clients, p99 | ms | 40.2 (37.4-41.1) | 3.52 (3.5-3.52) | 11.43x |
| facet, 32 clients, throughput | queries/s | 7,115 (7,098-7,385) | 30,935 (30,772-30,996) | 4.35x |
| sort, 1 client, p50 | ms | 0.394 (0.39-0.397) | 0.16 (0.159-0.161) | 2.46x |
| sort, 1 client, p99 | ms | 0.669 (0.664-0.7) | 0.248 (0.246-0.25) | 2.70x |
| sort, 1 client, throughput | queries/s | 2,315 (2,306-2,335) | 5,957 (5,900-6,000) | 2.57x |
| sort, 8 clients, p50 | ms | 0.703 (0.7-0.71) | 0.265 (0.265-0.265) | 2.65x |
| sort, 8 clients, p99 | ms | 1.64 (1.61-1.64) | 0.473 (0.473-0.473) | 3.46x |
| sort, 8 clients, throughput | queries/s | 10,321 (10,311-10,356) | 28,454 (28,437-28,464) | 2.76x |
| sort, 32 clients, p50 | ms | 1.76 (1.75-1.79) | 0.693 (0.692-0.693) | 2.54x |
| sort, 32 clients, p99 | ms | 12.9 (12.9-13) | 2.51 (2.5-2.52) | 5.14x |
| sort, 32 clients, throughput | queries/s | 11,638 (11,617-11,765) | 39,380 (39,338-39,431) | 3.38x |
| highlight, 1 client, p50 | ms | 0.561 (0.554-0.562) | 0.196 (0.196-0.197) | 2.86x |
| highlight, 1 client, p99 | ms | 0.706 (0.699-0.709) | 0.263 (0.263-0.264) | 2.68x |
| highlight, 1 client, throughput | queries/s | 1,739 (1,737-1,756) | 4,832 (4,815-4,842) | 2.78x |
| highlight, 8 clients, p50 | ms | 0.906 (0.895-0.91) | 0.326 (0.324-0.328) | 2.78x |
| highlight, 8 clients, p99 | ms | 1.9 (1.88-1.92) | 0.535 (0.533-0.54) | 3.54x |
| highlight, 8 clients, throughput | queries/s | 7,983 (7,964-8,068) | 22,708 (22,566-22,800) | 2.84x |
| highlight, 32 clients, p50 | ms | 2.4 (2.4-2.43) | 0.823 (0.822-0.825) | 2.92x |
| highlight, 32 clients, p99 | ms | 15.1 (15-15.2) | 2.68 (2.67-2.7) | 5.65x |
| highlight, 32 clients, throughput | queries/s | 8,959 (8,895-9,013) | 33,278 (33,272-33,378) | 3.71x |
| vector-ann, 1 client, p50 | ms | 1.61 (1.55-1.62) | 0.897 (0.896-0.903) | 1.79x |
| vector-ann, 1 client, p99 | ms | 2.25 (2.1-2.27) | 0.992 (0.991-0.993) | 2.26x |
| vector-ann, 1 client, throughput | queries/s | 621 (615-631) | 1,111 (1,101-1,112) | 1.79x |
| vector-ann, 8 clients, p50 | ms | 8.04 (7.9-8.1) | 3.85 (3.85-3.85) | 2.09x |
| vector-ann, 8 clients, p99 | ms | 16.9 (16.6-17) | 7.46 (7.45-7.52) | 2.27x |
| vector-ann, 8 clients, throughput | queries/s | 956 (951-976) | 1,947 (1,947-1,948) | 2.04x |
| vector-ann, 32 clients, p50 | ms | 29.7 (29.3-30) | 14.3 (14.3-14.3) | 2.08x |
| vector-ann, 32 clients, p99 | ms | 55.9 (54.8-56) | 35.9 (35.4-36.3) | 1.56x |
| vector-ann, 32 clients, throughput | queries/s | 1,045 (1,041-1,063) | 2,060 (2,060-2,064) | 1.97x |
| vector-exact, 1 client, p50 | ms | 17.2 (17.1-17.3) | 5.47 (5.46-5.5) | 3.14x |
| vector-exact, 1 client, p99 | ms | 18.4 (18.2-19.8) | 6.12 (6.09-6.17) | 3.01x |
| vector-exact, 1 client, throughput | queries/s | 58 (57.5-58.3) | 182 (180-182) | 3.13x |
| vector-exact, 8 clients, p50 | ms | 41.8 (41.1-42.3) | 9.78 (9.61-10.1) | 4.28x |
| vector-exact, 8 clients, p99 | ms | 62.8 (62.3-64.2) | 12.8 (12.7-12.8) | 4.92x |
| vector-exact, 8 clients, throughput | queries/s | 187 (185-191) | 798 (794-802) | 4.27x |
| vector-exact, 32 clients, p50 | ms | 169 (165-171) | 28.9 (27.8-30) | 5.85x |
| vector-exact, 32 clients, p99 | ms | 229 (224-232) | 47 (46.3-51.5) | 4.87x |
| vector-exact, 32 clients, throughput | queries/s | 191 (188-194) | 992 (986-1,026) | 5.21x |
| peak RSS over the run | MiB | 2,999 (2,958-4,992) | 1,545 (1,509-1,548) | 1.94x |
| RSS at the end | MiB | 1,731 (1,719-2,122) | 884 (882-884) | 1.96x |
| Java heap used at the end | MiB | 266 (261-353) | n/a | n/a |
| disk at the end | MiB | 516 (510-527) | 469 (469-469) | 1.10x |
| restart with built indexes, to healthy | s | 2.79 (2.77-2.87) | 0.733 (0.731-0.749) | 3.81x |
| restart with built indexes, to first query | s | 3.35 (3.3-3.41) | 0.734 (0.731-0.75) | 4.56x |
| RSS after the restart | MiB | 771 (725-895) | 362 (362-363) | 2.13x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 1,111 queries per second and Java 621. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Since rc3.23, the 8-bit form of each vector is stored together with its scale and length, so a
  comparison reads one place in memory instead of three.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Since
  rc3.22, the highest score a block of documents can reach is computed exactly, without a safety
  margin, so a block whose best document can only tie the current tenth hit is skipped. Decaf
  answered 28,977 compound queries per second at 32 clients and Java 9,733 (2.98x).
- **Fuzzy**: since rc3.19, decaf sums the scores of a disjunction of many terms, such as the
  terms a fuzzy query expands to, once per block of documents instead of walking every term
  separately. The scores are the same as before. Decaf answered 1,253 fuzzy queries per second
  at 1 client and Java 154 (8.13x); at 32 clients 2,898 and 751 (3.86x).
- **Facet**: since rc3.22, a facet query that counts buckets finds its ten hits as a query
  without facets does, and counts the facets over the matching documents without scoring each
  of them. Decaf's p99 at 32 clients was 3.52 ms and Java's 40.2 ms.
- **Vector-exact**: since rc3.22, exact searches that run at the same time share one pass over
  the vectors and score up to four queries per vector at once. Decaf answered 798 exact queries
  per second at 8 clients and Java 187 (4.27x).
- **Latency against throughput at 8 clients**: since rc3.23, decaf runs each query on a separate
  pool of threads, so the threads that handle network I/O and replication never run a query. In
  rc3.22 a query ran on such a thread. Against rc3.22, the p99 at 32 clients dropped by 19% to
  35% for every text query type except fuzzy, but the throughput at 8 clients dropped by 3% to
  15%, most for term queries (59,418 to 50,438 queries per second).
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 86,520 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 621 queries per second at 1 client, 956 at 8 (1.5x) and
  1,045 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 16.3 to 17.9 in the Java
  rounds and 20.4 to 24.7 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 98.62 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261227T061138-recall)) | 0.4065 | 0.4760 | 0.0 | 0.1 | 88 of 200 | 100 of 200 |
| 2 ([data](results/20261227T061138-recall-build2)) | 0.4025 | 0.4690 | 0.0 | 0.1 | 88 of 200 | 98 of 200 |
| 3 ([data](results/20261227T061138-recall-build3)) | 0.4075 | 0.4830 | 0.0 | 0.1 | 93 of 200 | 101 of 200 |

Java's mean recall ranged from 0.4025 to 0.4075 and decaf's from 0.4690 to 0.4830. Decaf's recall
was higher in each of the three builds, by 0.07. Decaf also found the exact top hit in more
queries than Java in each build. Three builds are a small
sample. In any case decaf does not buy its vector speed with worse results.

Exact search returned the same top 10 ids with the same scores on both images for all 200
queries in every build. The order was the same too, except for one query in build 2, where two
documents tie at score 0.5685149431228638. In that build Java returned them in the other order
than in its other builds. Decaf returned them in the same order in all three builds, and in the
three builds of the previous run. The recall of both images is low because the vectors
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
