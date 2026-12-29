<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.26`, which the run below used, are release candidates.

## What mongot-decaf is

[mongot-decaf](https://github.com/jeroenvervaeke/mongot-decaf) is a proof of concept created by
Jeroen Vervaeke: an implementation of mongot in Rust. It is not an official MongoDB product, and it
is not affiliated with or endorsed by MongoDB, Inc. It is under the same license as the Community
edition of mongot, the Server Side Public License (SSPL).

It is meant to answer the same commands as Java mongot. The evidence for that comes from outside
this repository: decaf passes the mongot conformance suite in its own repository, 2363 of 2363
scenarios, against mongod 9.0.9. Each scenario drives mongod and mongot through a series of steps
and asserts the expected replies and statuses, and the commands that mongot sends to mongod. The
scenarios were written against Java mongot and are run against it as the reference. The suite is
public, in [`conformance/`](https://github.com/jeroenvervaeke/mongot-decaf/tree/master/conformance)
of the mongot-decaf repository. This benchmark measures speed and resources, not compatibility.

Both images run as containers from their public images with the same configuration file
([`config/mongot.yml`](config/mongot.yml)), against the same mongod, on the same cores. The only
per-image setting is the Java heap size, explained under [Setup](#setup-of-the-run).

## Results

<!-- RESULTS:BEGIN -->
Run of 28 December 2026. The raw data is in [`results/20261228T044215/`](results/20261228T044215): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.26` (amd64 image `sha256:ed805931…335f2`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 170 (170-170) | 3.30x |
| start, empty data directory, to healthy | s | 1.98 (1.93-2.23) | 0.399 (0.394-0.462) | 4.95x |
| RSS 5 s after start, no indexes | MiB | 338 (334-344) | 22.7 (21.8-23.1) | 14.88x |
| initial sync, text documents | docs/s | 91,023 (90,919-92,638) | 192,969 (191,923-195,736) | 2.12x |
| initial sync, 768-dim vectors | docs/s | 5,853 (5,820-5,867) | 11,300 (11,228-11,386) | 1.93x |
| lag at 1000 writes/s, p50 | ms | 1,013 (938-1,015) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,053 (1,033-1,055) | 5.33 (5.25-5.63) | 198x |
| term, 1 client, p50 | ms | 0.236 (0.233-0.257) | 0.073 (0.072-0.073) | 3.23x |
| term, 1 client, p99 | ms | 0.439 (0.416-0.459) | 0.093 (0.093-0.093) | 4.72x |
| term, 1 client, throughput | queries/s | 3,983 (3,676-4,067) | 13,207 (13,160-13,410) | 3.32x |
| term, 8 clients, p50 | ms | 0.427 (0.418-0.45) | 0.128 (0.128-0.129) | 3.34x |
| term, 8 clients, p99 | ms | 1.16 (1.08-1.17) | 0.253 (0.252-0.254) | 4.59x |
| term, 8 clients, throughput | queries/s | 16,442 (15,802-17,055) | 55,502 (54,965-55,659) | 3.38x |
| term, 32 clients, p50 | ms | 1.17 (1.14-1.23) | 0.308 (0.307-0.309) | 3.80x |
| term, 32 clients, p99 | ms | 6.86 (6.38-7.27) | 0.706 (0.706-0.71) | 9.72x |
| term, 32 clients, throughput | queries/s | 19,845 (18,877-20,289) | 96,865 (96,609-96,960) | 4.88x |
| phrase, 1 client, p50 | ms | 0.236 (0.234-0.252) | 0.081 (0.08-0.082) | 2.91x |
| phrase, 1 client, p99 | ms | 1.35 (1.32-1.41) | 0.332 (0.328-0.333) | 4.06x |
| phrase, 1 client, throughput | queries/s | 2,998 (2,826-3,003) | 9,910 (9,848-10,053) | 3.31x |
| phrase, 8 clients, p50 | ms | 0.451 (0.443-0.467) | 0.155 (0.155-0.155) | 2.91x |
| phrase, 8 clients, p99 | ms | 2.33 (2.33-2.41) | 0.92 (0.917-0.927) | 2.53x |
| phrase, 8 clients, throughput | queries/s | 12,804 (12,311-12,868) | 36,185 (36,152-36,227) | 2.83x |
| phrase, 32 clients, p50 | ms | 1.17 (1.17-1.22) | 0.5 (0.498-0.502) | 2.34x |
| phrase, 32 clients, p99 | ms | 14.4 (13.9-14.9) | 3.45 (3.41-3.47) | 4.17x |
| phrase, 32 clients, throughput | queries/s | 14,380 (13,674-14,558) | 45,716 (45,707-45,773) | 3.18x |
| compound, 1 client, p50 | ms | 0.442 (0.428-0.455) | 0.178 (0.178-0.18) | 2.48x |
| compound, 1 client, p99 | ms | 1.03 (1.02-1.06) | 0.268 (0.264-0.269) | 3.86x |
| compound, 1 client, throughput | queries/s | 2,000 (1,919-2,053) | 5,384 (5,332-5,415) | 2.69x |
| compound, 8 clients, p50 | ms | 0.784 (0.748-0.796) | 0.312 (0.31-0.312) | 2.51x |
| compound, 8 clients, p99 | ms | 2.05 (1.93-2.07) | 0.628 (0.626-0.631) | 3.26x |
| compound, 8 clients, throughput | queries/s | 8,830 (8,599-9,191) | 23,702 (23,700-23,800) | 2.68x |
| compound, 32 clients, p50 | ms | 2.1 (2.04-2.2) | 0.863 (0.862-0.864) | 2.43x |
| compound, 32 clients, p99 | ms | 14.3 (14.3-15) | 3.24 (3.23-3.25) | 4.42x |
| compound, 32 clients, throughput | queries/s | 10,003 (9,535-10,281) | 31,465 (31,412-31,483) | 3.15x |
| fuzzy, 1 client, p50 | ms | 6.74 (6.65-6.8) | 0.731 (0.73-0.731) | 9.22x |
| fuzzy, 1 client, p99 | ms | 12.8 (12-12.9) | 1.19 (1.19-1.2) | 10.69x |
| fuzzy, 1 client, throughput | queries/s | 153 (152-155) | 1,271 (1,270-1,272) | 8.29x |
| fuzzy, 8 clients, p50 | ms | 10.7 (10.5-10.7) | 2.68 (2.67-2.68) | 3.98x |
| fuzzy, 8 clients, p99 | ms | 22.5 (21.4-22.9) | 7.97 (7.92-8.04) | 2.83x |
| fuzzy, 8 clients, throughput | queries/s | 733 (733-746) | 2,579 (2,577-2,591) | 3.52x |
| fuzzy, 32 clients, p50 | ms | 39.7 (39.5-40.1) | 9.64 (9.58-9.64) | 4.12x |
| fuzzy, 32 clients, p99 | ms | 98.1 (97.5-99.2) | 30.3 (29.7-30.4) | 3.24x |
| fuzzy, 32 clients, throughput | queries/s | 745 (742-747) | 2,931 (2,931-2,935) | 3.94x |
| wildcard, 1 client, p50 | ms | 0.348 (0.34-0.37) | 0.136 (0.136-0.137) | 2.56x |
| wildcard, 1 client, p99 | ms | 0.47 (0.453-0.496) | 0.178 (0.178-0.18) | 2.64x |
| wildcard, 1 client, throughput | queries/s | 3,109 (2,873-3,157) | 7,207 (7,136-7,214) | 2.32x |
| wildcard, 8 clients, p50 | ms | 0.605 (0.592-0.636) | 0.238 (0.238-0.238) | 2.54x |
| wildcard, 8 clients, p99 | ms | 1.35 (1.3-1.41) | 0.426 (0.424-0.426) | 3.16x |
| wildcard, 8 clients, throughput | queries/s | 12,918 (12,157-12,987) | 32,184 (32,174-32,187) | 2.49x |
| wildcard, 32 clients, p50 | ms | 1.43 (1.42-1.5) | 0.618 (0.618-0.62) | 2.31x |
| wildcard, 32 clients, p99 | ms | 10.7 (10.2-11.2) | 2 (2-2.01) | 5.37x |
| wildcard, 32 clients, throughput | queries/s | 14,785 (13,934-15,095) | 45,556 (45,464-45,606) | 3.08x |
| facet, 1 client, p50 | ms | 0.36 (0.357-0.384) | 0.162 (0.161-0.163) | 2.22x |
| facet, 1 client, p99 | ms | 6.47 (6.17-7.44) | 0.684 (0.682-0.684) | 9.46x |
| facet, 1 client, throughput | queries/s | 1,546 (1,482-1,588) | 5,173 (5,148-5,177) | 3.35x |
| facet, 8 clients, p50 | ms | 0.713 (0.693-0.726) | 0.273 (0.272-0.274) | 2.61x |
| facet, 8 clients, p99 | ms | 10.9 (10.5-12) | 1.1 (1.1-1.1) | 9.91x |
| facet, 8 clients, throughput | queries/s | 6,928 (6,675-7,066) | 24,702 (24,557-24,718) | 3.57x |
| facet, 32 clients, p50 | ms | 2.11 (2.01-2.13) | 0.791 (0.788-0.793) | 2.67x |
| facet, 32 clients, p99 | ms | 38.6 (37.1-42.6) | 3.31 (3.3-3.33) | 11.66x |
| facet, 32 clients, throughput | queries/s | 7,454 (7,184-7,582) | 33,058 (32,969-33,143) | 4.44x |
| sort, 1 client, p50 | ms | 0.372 (0.368-0.391) | 0.152 (0.151-0.153) | 2.45x |
| sort, 1 client, p99 | ms | 0.665 (0.638-0.68) | 0.238 (0.237-0.24) | 2.79x |
| sort, 1 client, throughput | queries/s | 2,429 (2,354-2,436) | 6,233 (6,188-6,283) | 2.57x |
| sort, 8 clients, p50 | ms | 0.674 (0.674-0.7) | 0.249 (0.249-0.251) | 2.71x |
| sort, 8 clients, p99 | ms | 1.56 (1.56-1.59) | 0.449 (0.448-0.452) | 3.49x |
| sort, 8 clients, throughput | queries/s | 10,636 (10,462-10,672) | 30,183 (30,060-30,210) | 2.84x |
| sort, 32 clients, p50 | ms | 1.7 (1.7-1.74) | 0.649 (0.648-0.65) | 2.62x |
| sort, 32 clients, p99 | ms | 12.8 (12.8-12.9) | 2.33 (2.32-2.34) | 5.52x |
| sort, 32 clients, throughput | queries/s | 11,953 (11,759-11,992) | 42,239 (42,163-42,250) | 3.53x |
| highlight, 1 client, p50 | ms | 0.536 (0.533-0.559) | 0.185 (0.183-0.186) | 2.90x |
| highlight, 1 client, p99 | ms | 0.72 (0.714-0.726) | 0.25 (0.249-0.251) | 2.88x |
| highlight, 1 client, throughput | queries/s | 1,814 (1,743-1,825) | 5,112 (5,085-5,158) | 2.82x |
| highlight, 8 clients, p50 | ms | 0.872 (0.864-0.91) | 0.307 (0.306-0.308) | 2.84x |
| highlight, 8 clients, p99 | ms | 1.86 (1.82-1.91) | 0.504 (0.503-0.505) | 3.70x |
| highlight, 8 clients, throughput | queries/s | 8,273 (7,954-8,371) | 24,001 (23,983-24,086) | 2.90x |
| highlight, 32 clients, p50 | ms | 2.34 (2.28-2.45) | 0.777 (0.775-0.777) | 3.01x |
| highlight, 32 clients, p99 | ms | 14.8 (14.7-15.3) | 2.44 (2.4-2.44) | 6.07x |
| highlight, 32 clients, throughput | queries/s | 9,273 (8,857-9,378) | 35,669 (35,591-35,704) | 3.85x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.62-1.64) | 1.18 (1.18-1.18) | 1.38x |
| vector-ann, 1 client, p99 | ms | 2.31 (2.08-2.33) | 1.28 (1.27-1.28) | 1.81x |
| vector-ann, 1 client, throughput | queries/s | 604 (600-611) | 843 (842-844) | 1.40x |
| vector-ann, 8 clients, p50 | ms | 8.07 (8.05-8.24) | 3.43 (3.42-3.44) | 2.35x |
| vector-ann, 8 clients, p99 | ms | 17.3 (16.9-17.4) | 7.37 (7.3-7.57) | 2.35x |
| vector-ann, 8 clients, throughput | queries/s | 948 (934-953) | 2,146 (2,143-2,151) | 2.26x |
| vector-ann, 32 clients, p50 | ms | 30.2 (29.9-30.7) | 12.7 (12.6-12.7) | 2.38x |
| vector-ann, 32 clients, p99 | ms | 57.3 (56.7-57.5) | 33.1 (32.8-33.4) | 1.73x |
| vector-ann, 32 clients, throughput | queries/s | 1,030 (1,016-1,039) | 2,312 (2,311-2,318) | 2.24x |
| vector-exact, 1 client, p50 | ms | 17.1 (17.1-17.1) | 5.41 (5.4-5.43) | 3.16x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.3-18.4) | 6.07 (6.07-6.08) | 3.02x |
| vector-exact, 1 client, throughput | queries/s | 58.3 (58.1-58.3) | 183 (183-183) | 3.14x |
| vector-exact, 8 clients, p50 | ms | 42 (42-42.1) | 9.26 (9.22-9.57) | 4.54x |
| vector-exact, 8 clients, p99 | ms | 63 (61.4-64.1) | 12.3 (12.1-12.7) | 5.14x |
| vector-exact, 8 clients, throughput | queries/s | 186 (186-187) | 827 (804-828) | 4.44x |
| vector-exact, 32 clients, p50 | ms | 169 (168-170) | 28.8 (27.8-29.2) | 5.89x |
| vector-exact, 32 clients, p99 | ms | 223 (220-231) | 45.5 (45.4-52.7) | 4.91x |
| vector-exact, 32 clients, throughput | queries/s | 190 (189-190) | 1,016 (976-1,034) | 5.35x |
| peak RSS over the run | MiB | 2,895 (2,354-3,898) | 1,494 (1,483-1,507) | 1.94x |
| RSS at the end | MiB | 2,069 (2,066-2,098) | 873 (869-873) | 2.37x |
| Java heap used at the end | MiB | 439 (289-479) | n/a | n/a |
| disk at the end | MiB | 553 (550-555) | 469 (469-470) | 1.18x |
| restart with built indexes, to healthy | s | 2.78 (2.75-2.79) | 0.741 (0.736-0.742) | 3.75x |
| restart with built indexes, to first query | s | 3.2 (3.13-3.26) | 0.742 (0.737-0.743) | 4.32x |
| RSS after the restart | MiB | 609 (568-657) | 364 (362-365) | 1.67x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 843 queries per second and Java 604. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Since rc3.26, that walk takes 16 candidates at a time in a fixed order, so a query returns the
  same rows on every run however many cores are free. In rc3.16 to rc3.24 the result could depend
  on thread timing. This costs throughput at 1 client: 843 queries per second against 1,111 for
  rc3.24.
  Since rc3.23, the 8-bit form of each vector is stored together with its scale and length, so a
  comparison reads one place in memory instead of three.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Phrase**: since rc3.26, decaf stops a phrase query as soon as no document can still hold all
  its words, and skips word positions a word at a time. Against rc3.24, phrase throughput rose
  from 7,838 to 9,910 queries per second at 1 client and from 31,109 to 45,716 at 32 clients.
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Since
  rc3.22, the highest score a block of documents can reach is computed exactly, without a safety
  margin, so a block whose best document can only tie the current tenth hit is skipped. Decaf
  answered 31,465 compound queries per second at 32 clients and Java 10,003 (3.15x).
- **Fuzzy**: since rc3.19, decaf sums the scores of a disjunction of many terms, such as the
  terms a fuzzy query expands to, once per block of documents instead of walking every term
  separately. The scores are the same as before. Decaf answered 1,271 fuzzy queries per second
  at 1 client and Java 153 (8.29x); at 32 clients 2,931 and 745 (3.94x).
- **Facet**: since rc3.22, a facet query that counts buckets finds its ten hits as a query
  without facets does, and counts the facets over the matching documents without scoring each
  of them. Decaf's p99 at 32 clients was 3.31 ms and Java's 38.6 ms.
- **Vector-exact**: since rc3.22, exact searches that run at the same time share one pass over
  the vectors and score up to four queries per vector at once. Decaf answered 827 exact queries
  per second at 8 clients and Java 186 (4.44x).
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
- **The load client** sustained 96,865 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 604 queries per second at 1 client, 948 at 8 (1.6x) and
  1,030 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 17.5 to 20.5 in the Java
  rounds and 23.1 to 26.0 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.56 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261228T044215-recall)) | 0.4090 | 0.4615 | 0.1 | 0.1 | 86 of 200 | 108 of 200 |
| 2 ([data](results/20261228T044215-recall-build2)) | 0.4015 | 0.4540 | 0.0 | 0.0 | 85 of 200 | 86 of 200 |
| 3 ([data](results/20261228T044215-recall-build3)) | 0.3935 | 0.4670 | 0.0 | 0.1 | 96 of 200 | 100 of 200 |

Java's mean recall ranged from 0.3935 to 0.4090 and decaf's from 0.4540 to 0.4670. Decaf's recall
was higher in each of the three builds, by 0.05 to 0.07. Decaf also found the exact top hit in more
queries than Java in each build. Three builds are a small
sample. In any case decaf does not buy its vector speed with worse results.

Exact search returned the same top 10 ids with the same scores, in the same order, on both
images for all 200 queries in every build. The recall of both images is low because the vectors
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
