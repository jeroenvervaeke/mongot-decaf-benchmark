<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.23`, which the run below used, are release candidates.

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
Run of 26 December 2026. The raw data is in [`results/20261226T203956/`](results/20261226T203956): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.23` (amd64 image `sha256:c7a6833e…741d`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 170 (170-170) | 3.30x |
| start, empty data directory, to healthy | s | 1.91 (1.85-2.01) | 0.414 (0.394-0.986) | 4.61x |
| RSS 5 s after start, no indexes | MiB | 351 (336-352) | 21.9 (21.2-22.2) | 15.99x |
| initial sync, text documents | docs/s | 94,097 (88,868-95,209) | 193,990 (186,938-198,459) | 2.06x |
| initial sync, 768-dim vectors | docs/s | 6,414 (6,074-6,604) | 10,285 (10,201-10,346) | 1.60x |
| lag at 1000 writes/s, p50 | ms | 1,017 (991-1,020) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,052 (1,051-1,053) | 5.26 (3.32-5.5) | 200x |
| term, 1 client, p50 | ms | 0.239 (0.229-0.242) | 0.078 (0.078-0.078) | 3.06x |
| term, 1 client, p99 | ms | 0.414 (0.386-0.442) | 0.1 (0.1-0.101) | 4.14x |
| term, 1 client, throughput | queries/s | 4,037 (3,897-4,111) | 12,368 (12,319-12,403) | 3.06x |
| term, 8 clients, p50 | ms | 0.419 (0.415-0.442) | 0.141 (0.141-0.141) | 2.97x |
| term, 8 clients, p99 | ms | 1.03 (0.937-1.14) | 0.284 (0.282-0.286) | 3.62x |
| term, 8 clients, throughput | queries/s | 17,263 (16,084-17,277) | 50,438 (50,235-50,591) | 2.92x |
| term, 32 clients, p50 | ms | 1.17 (1.1-1.21) | 0.344 (0.344-0.344) | 3.41x |
| term, 32 clients, p99 | ms | 7.04 (6.36-7.21) | 0.827 (0.823-0.828) | 8.51x |
| term, 32 clients, throughput | queries/s | 20,164 (19,165-20,353) | 86,474 (86,371-86,521) | 4.29x |
| phrase, 1 client, p50 | ms | 0.237 (0.235-0.246) | 0.102 (0.101-0.102) | 2.32x |
| phrase, 1 client, p99 | ms | 1.4 (1.37-1.42) | 0.45 (0.448-0.451) | 3.10x |
| phrase, 1 client, throughput | queries/s | 2,931 (2,876-2,993) | 7,790 (7,753-7,841) | 2.66x |
| phrase, 8 clients, p50 | ms | 0.447 (0.441-0.458) | 0.213 (0.213-0.213) | 2.10x |
| phrase, 8 clients, p99 | ms | 2.41 (2.31-2.44) | 1.31 (1.3-1.32) | 1.84x |
| phrase, 8 clients, throughput | queries/s | 12,700 (12,527-12,931) | 25,492 (25,451-25,574) | 2.01x |
| phrase, 32 clients, p50 | ms | 1.15 (1.13-1.2) | 0.741 (0.74-0.744) | 1.55x |
| phrase, 32 clients, p99 | ms | 14.3 (14.2-14.7) | 4.76 (4.74-4.77) | 3.01x |
| phrase, 32 clients, throughput | queries/s | 14,159 (13,998-14,454) | 30,987 (30,963-31,029) | 2.19x |
| compound, 1 client, p50 | ms | 0.433 (0.429-0.44) | 0.196 (0.195-0.196) | 2.21x |
| compound, 1 client, p99 | ms | 1.05 (1.05-1.09) | 0.287 (0.283-0.287) | 3.68x |
| compound, 1 client, throughput | queries/s | 2,030 (1,981-2,036) | 4,919 (4,902-4,945) | 2.42x |
| compound, 8 clients, p50 | ms | 0.759 (0.753-0.775) | 0.333 (0.333-0.334) | 2.28x |
| compound, 8 clients, p99 | ms | 1.99 (1.98-2.01) | 0.654 (0.653-0.654) | 3.04x |
| compound, 8 clients, throughput | queries/s | 9,056 (8,835-9,097) | 22,294 (22,288-22,328) | 2.46x |
| compound, 32 clients, p50 | ms | 2.04 (2.01-2.12) | 0.933 (0.933-0.935) | 2.18x |
| compound, 32 clients, p99 | ms | 14.5 (14.1-14.7) | 3.48 (3.47-3.5) | 4.18x |
| compound, 32 clients, throughput | queries/s | 10,159 (9,828-10,193) | 29,045 (29,006-29,046) | 2.86x |
| fuzzy, 1 client, p50 | ms | 6.66 (6.63-6.71) | 0.743 (0.741-0.744) | 8.96x |
| fuzzy, 1 client, p99 | ms | 12.7 (12.1-12.8) | 1.21 (1.21-1.21) | 10.51x |
| fuzzy, 1 client, throughput | queries/s | 155 (154-156) | 1,251 (1,250-1,253) | 8.09x |
| fuzzy, 8 clients, p50 | ms | 10.5 (10.5-10.6) | 2.71 (2.71-2.72) | 3.87x |
| fuzzy, 8 clients, p99 | ms | 22.1 (22-22.5) | 8.02 (7.98-8.06) | 2.76x |
| fuzzy, 8 clients, throughput | queries/s | 745 (742-746) | 2,554 (2,546-2,557) | 3.43x |
| fuzzy, 32 clients, p50 | ms | 39.2 (39-39.6) | 9.78 (9.76-9.8) | 4.01x |
| fuzzy, 32 clients, p99 | ms | 98.9 (95.9-101) | 30.6 (30.3-30.6) | 3.24x |
| fuzzy, 32 clients, throughput | queries/s | 754 (742-761) | 2,891 (2,886-2,892) | 3.83x |
| wildcard, 1 client, p50 | ms | 0.351 (0.345-0.374) | 0.144 (0.142-0.145) | 2.44x |
| wildcard, 1 client, p99 | ms | 0.472 (0.47-0.506) | 0.188 (0.186-0.188) | 2.51x |
| wildcard, 1 client, throughput | queries/s | 3,032 (2,876-3,077) | 6,795 (6,753-6,879) | 2.24x |
| wildcard, 8 clients, p50 | ms | 0.599 (0.591-0.632) | 0.251 (0.25-0.252) | 2.39x |
| wildcard, 8 clients, p99 | ms | 1.37 (1.36-1.43) | 0.448 (0.447-0.449) | 3.05x |
| wildcard, 8 clients, throughput | queries/s | 12,826 (12,205-12,965) | 30,450 (30,400-30,526) | 2.37x |
| wildcard, 32 clients, p50 | ms | 1.47 (1.41-1.48) | 0.657 (0.657-0.658) | 2.24x |
| wildcard, 32 clients, p99 | ms | 10.3 (10.1-11.3) | 2.16 (2.14-2.17) | 4.78x |
| wildcard, 32 clients, throughput | queries/s | 14,823 (14,084-15,104) | 42,684 (42,677-42,720) | 2.88x |
| facet, 1 client, p50 | ms | 0.368 (0.359-0.394) | 0.175 (0.173-0.175) | 2.10x |
| facet, 1 client, p99 | ms | 6.94 (6.73-7.2) | 0.694 (0.693-0.695) | 10.00x |
| facet, 1 client, throughput | queries/s | 1,491 (1,460-1,549) | 4,876 (4,856-4,914) | 3.27x |
| facet, 8 clients, p50 | ms | 0.723 (0.713-0.731) | 0.293 (0.293-0.293) | 2.47x |
| facet, 8 clients, p99 | ms | 11.6 (11.2-12) | 1.12 (1.11-1.12) | 10.36x |
| facet, 8 clients, throughput | queries/s | 6,677 (6,634-6,877) | 23,341 (23,329-23,357) | 3.50x |
| facet, 32 clients, p50 | ms | 2.06 (2.04-2.2) | 0.848 (0.848-0.848) | 2.44x |
| facet, 32 clients, p99 | ms | 41.3 (39-41.8) | 3.51 (3.49-3.54) | 11.77x |
| facet, 32 clients, throughput | queries/s | 7,247 (7,139-7,477) | 30,860 (30,785-30,916) | 4.26x |
| sort, 1 client, p50 | ms | 0.376 (0.37-0.383) | 0.162 (0.161-0.163) | 2.32x |
| sort, 1 client, p99 | ms | 0.654 (0.65-0.664) | 0.251 (0.251-0.253) | 2.61x |
| sort, 1 client, throughput | queries/s | 2,393 (2,373-2,443) | 5,870 (5,825-5,891) | 2.45x |
| sort, 8 clients, p50 | ms | 0.685 (0.673-0.697) | 0.267 (0.266-0.267) | 2.57x |
| sort, 8 clients, p99 | ms | 1.63 (1.62-1.67) | 0.479 (0.477-0.479) | 3.41x |
| sort, 8 clients, throughput | queries/s | 10,530 (10,377-10,689) | 28,266 (28,216-28,324) | 2.68x |
| sort, 32 clients, p50 | ms | 1.73 (1.71-1.75) | 0.697 (0.695-0.698) | 2.48x |
| sort, 32 clients, p99 | ms | 12.7 (12.4-12.8) | 2.56 (2.55-2.56) | 4.98x |
| sort, 32 clients, throughput | queries/s | 11,955 (11,807-12,105) | 39,075 (39,009-39,163) | 3.27x |
| highlight, 1 client, p50 | ms | 0.529 (0.529-0.56) | 0.196 (0.195-0.196) | 2.70x |
| highlight, 1 client, p99 | ms | 0.693 (0.681-0.693) | 0.263 (0.263-0.264) | 2.63x |
| highlight, 1 client, throughput | queries/s | 1,840 (1,746-1,842) | 4,849 (4,844-4,854) | 2.64x |
| highlight, 8 clients, p50 | ms | 0.864 (0.859-0.902) | 0.325 (0.325-0.327) | 2.66x |
| highlight, 8 clients, p99 | ms | 1.88 (1.8-1.91) | 0.537 (0.536-0.54) | 3.51x |
| highlight, 8 clients, throughput | queries/s | 8,319 (8,011-8,435) | 22,725 (22,640-22,756) | 2.73x |
| highlight, 32 clients, p50 | ms | 2.3 (2.28-2.42) | 0.825 (0.824-0.826) | 2.79x |
| highlight, 32 clients, p99 | ms | 14.7 (14.6-15.3) | 2.7 (2.68-2.7) | 5.47x |
| highlight, 32 clients, throughput | queries/s | 9,401 (8,966-9,430) | 33,254 (33,198-33,307) | 3.54x |
| vector-ann, 1 client, p50 | ms | 1.62 (1.61-1.63) | 0.906 (0.903-0.907) | 1.79x |
| vector-ann, 1 client, p99 | ms | 2.19 (2.11-2.3) | 1 (0.999-1.01) | 2.19x |
| vector-ann, 1 client, throughput | queries/s | 613 (606-618) | 1,097 (1,097-1,100) | 1.79x |
| vector-ann, 8 clients, p50 | ms | 8.14 (8.08-8.17) | 3.83 (3.83-3.84) | 2.12x |
| vector-ann, 8 clients, p99 | ms | 17.1 (16.7-17.2) | 7.49 (7.48-7.5) | 2.29x |
| vector-ann, 8 clients, throughput | queries/s | 947 (944-953) | 1,954 (1,951-1,957) | 2.06x |
| vector-ann, 32 clients, p50 | ms | 30 (29.9-30.3) | 14.2 (14.2-14.3) | 2.11x |
| vector-ann, 32 clients, p99 | ms | 55.9 (54.9-56.2) | 35.6 (35.4-36) | 1.57x |
| vector-ann, 32 clients, throughput | queries/s | 1,033 (1,028-1,041) | 2,068 (2,068-2,073) | 2.00x |
| vector-exact, 1 client, p50 | ms | 17.2 (17.1-17.2) | 5.37 (5.37-5.48) | 3.20x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.3-18.3) | 6.06 (6.02-6.12) | 3.02x |
| vector-exact, 1 client, throughput | queries/s | 58 (57.9-58.4) | 184 (181-184) | 3.17x |
| vector-exact, 8 clients, p50 | ms | 41.8 (41.7-42) | 9.94 (9.56-11) | 4.21x |
| vector-exact, 8 clients, p99 | ms | 63.5 (62.8-64.4) | 12.8 (12.7-12.8) | 4.98x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-188) | 797 (786-803) | 4.26x |
| vector-exact, 32 clients, p50 | ms | 169 (167-170) | 29.6 (28.2-31.1) | 5.71x |
| vector-exact, 32 clients, p99 | ms | 228 (226-229) | 52.1 (46.8-54.2) | 4.38x |
| vector-exact, 32 clients, throughput | queries/s | 190 (190-191) | 981 (951-1,018) | 5.16x |
| peak RSS over the run | MiB | 2,880 (2,830-3,360) | 1,546 (1,500-1,563) | 1.86x |
| RSS at the end | MiB | 2,156 (2,081-2,314) | 878 (873-879) | 2.45x |
| Java heap used at the end | MiB | 258 (212-403) | n/a | n/a |
| disk at the end | MiB | 520 (491-553) | 469 (469-469) | 1.11x |
| restart with built indexes, to healthy | s | 2.77 (2.76-2.77) | 0.731 (0.725-0.744) | 3.79x |
| restart with built indexes, to first query | s | 3.26 (3.11-3.28) | 0.732 (0.726-0.745) | 4.45x |
| RSS after the restart | MiB | 718 (649-819) | 364 (363-364) | 1.97x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 1,097 queries per second and Java 613. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Since rc3.23, the 8-bit form of each vector is stored together with its scale and length, so a
  comparison reads one place in memory instead of three.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Since
  rc3.22, the highest score a block of documents can reach is computed exactly, without a safety
  margin, so a block whose best document can only tie the current tenth hit is skipped. Decaf
  answered 29,045 compound queries per second at 32 clients and Java 10,159 (2.86x).
- **Fuzzy**: since rc3.19, decaf sums the scores of a disjunction of many terms, such as the
  terms a fuzzy query expands to, once per block of documents instead of walking every term
  separately. The scores are the same as before. Decaf answered 1,246 fuzzy queries per second
  at 1 client and Java 155 (8.09x); at 32 clients 2,891 and 754 (3.83x).
- **Facet**: since rc3.22, a facet query that counts buckets finds its ten hits as a query
  without facets does, and counts the facets over the matching documents without scoring each
  of them. Decaf's p99 at 32 clients was 3.51 ms and Java's 41.3 ms.
- **Vector-exact**: since rc3.22, exact searches that run at the same time share one pass over
  the vectors and score up to four queries per vector at once. Decaf answered 797 exact queries
  per second at 8 clients and Java 187 (4.26x).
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
- **The load client** sustained 86,474 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 613 queries per second at 1 client, 947 at 8 (1.5x) and
  1,033 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 15.9 to 19.7 in the Java
  rounds and 21.2 to 24.8 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.25 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261226T203956-recall)) | 0.3980 | 0.4625 | 0.0 | 0.1 | 87 of 200 | 85 of 200 |
| 2 ([data](results/20261226T203956-recall-build2)) | 0.4185 | 0.4850 | 0.1 | 0.1 | 91 of 200 | 99 of 200 |
| 3 ([data](results/20261226T203956-recall-build3)) | 0.4045 | 0.4575 | 0.0 | 0.1 | 85 of 200 | 76 of 200 |

Java's mean recall ranged from 0.3980 to 0.4185 and decaf's from 0.4575 to 0.4850. Decaf's recall
was higher in each of the three builds, by 0.05 to 0.07. Decaf found the exact top hit in fewer
queries than Java in builds 1 and 3, and in more in build 2. Three builds are a small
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
