<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.22`, which the run below used, are release candidates.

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
Run of 26 December 2026. The raw data is in [`results/20261226T084407/`](results/20261226T084407): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. An
earlier run used a data generator that repeated the same documents many times; it was
discarded and its results were removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.22` (amd64 image `sha256:3ca33c5c…1e77`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 170 (170-170) | 3.30x |
| start, empty data directory, to healthy | s | 1.93 (1.92-2.19) | 0.484 (0.397-0.824) | 3.99x |
| RSS 5 s after start, no indexes | MiB | 314 (310-328) | 22 (21.4-22) | 14.28x |
| initial sync, text documents | docs/s | 93,765 (90,046-94,337) | 194,002 (191,609-196,339) | 2.07x |
| initial sync, 768-dim vectors | docs/s | 5,685 (5,641-5,824) | 9,623 (9,612-9,753) | 1.69x |
| lag at 1000 writes/s, p50 | ms | 1,005 (930-1,021) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,057 (1,042-1,064) | 5.35 (5.34-5.5) | 198x |
| term, 1 client, p50 | ms | 0.242 (0.241-0.258) | 0.08 (0.08-0.08) | 3.02x |
| term, 1 client, p99 | ms | 0.451 (0.395-0.459) | 0.104 (0.103-0.104) | 4.34x |
| term, 1 client, throughput | queries/s | 3,910 (3,677-3,957) | 12,069 (12,019-12,096) | 3.09x |
| term, 8 clients, p50 | ms | 0.441 (0.429-0.462) | 0.127 (0.126-0.127) | 3.47x |
| term, 8 clients, p99 | ms | 1.1 (1.08-1.44) | 0.213 (0.212-0.214) | 5.16x |
| term, 8 clients, throughput | queries/s | 16,276 (14,868-16,624) | 59,418 (59,372-59,718) | 3.65x |
| term, 32 clients, p50 | ms | 1.19 (1.17-1.2) | 0.323 (0.321-0.324) | 3.67x |
| term, 32 clients, p99 | ms | 7.27 (6.64-7.54) | 1.16 (1.15-1.16) | 6.28x |
| term, 32 clients, throughput | queries/s | 19,278 (18,702-19,774) | 83,779 (83,693-84,058) | 4.35x |
| phrase, 1 client, p50 | ms | 0.242 (0.241-0.247) | 0.102 (0.101-0.102) | 2.37x |
| phrase, 1 client, p99 | ms | 1.41 (1.37-1.42) | 0.45 (0.449-0.451) | 3.13x |
| phrase, 1 client, throughput | queries/s | 2,905 (2,859-2,939) | 7,747 (7,744-7,788) | 2.67x |
| phrase, 8 clients, p50 | ms | 0.459 (0.452-0.47) | 0.197 (0.196-0.197) | 2.33x |
| phrase, 8 clients, p99 | ms | 2.39 (2.33-2.46) | 1.25 (1.25-1.25) | 1.92x |
| phrase, 8 clients, throughput | queries/s | 12,545 (12,240-12,732) | 27,281 (27,192-27,319) | 2.17x |
| phrase, 32 clients, p50 | ms | 1.17 (1.16-1.23) | 0.644 (0.642-0.644) | 1.81x |
| phrase, 32 clients, p99 | ms | 14.3 (14.1-14.4) | 5.87 (5.84-5.94) | 2.44x |
| phrase, 32 clients, throughput | queries/s | 14,084 (13,781-14,383) | 30,018 (29,982-30,102) | 2.13x |
| compound, 1 client, p50 | ms | 0.455 (0.445-0.461) | 0.206 (0.205-0.206) | 2.21x |
| compound, 1 client, p99 | ms | 1.09 (1.05-1.09) | 0.295 (0.294-0.295) | 3.71x |
| compound, 1 client, throughput | queries/s | 1,923 (1,908-1,973) | 4,703 (4,697-4,712) | 2.45x |
| compound, 8 clients, p50 | ms | 0.774 (0.764-0.781) | 0.32 (0.318-0.32) | 2.42x |
| compound, 8 clients, p99 | ms | 2.01 (1.95-2.01) | 0.644 (0.642-0.649) | 3.12x |
| compound, 8 clients, throughput | queries/s | 8,843 (8,758-8,987) | 22,984 (22,961-23,080) | 2.60x |
| compound, 32 clients, p50 | ms | 2.12 (2.1-2.14) | 0.866 (0.861-0.868) | 2.45x |
| compound, 32 clients, p99 | ms | 14.5 (14.3-14.6) | 4.53 (4.52-4.55) | 3.20x |
| compound, 32 clients, throughput | queries/s | 9,845 (9,745-9,988) | 27,061 (26,999-27,064) | 2.75x |
| fuzzy, 1 client, p50 | ms | 6.71 (6.66-6.72) | 0.749 (0.748-0.749) | 8.96x |
| fuzzy, 1 client, p99 | ms | 12.2 (12.1-12.7) | 1.22 (1.22-1.22) | 10.03x |
| fuzzy, 1 client, throughput | queries/s | 154 (154-155) | 1,240 (1,240-1,241) | 8.05x |
| fuzzy, 8 clients, p50 | ms | 10.7 (10.6-10.7) | 2.69 (2.69-2.7) | 3.97x |
| fuzzy, 8 clients, p99 | ms | 22.1 (21.7-22.6) | 7.97 (7.92-8.05) | 2.77x |
| fuzzy, 8 clients, throughput | queries/s | 736 (733-740) | 2,561 (2,558-2,568) | 3.48x |
| fuzzy, 32 clients, p50 | ms | 39.4 (39.2-39.5) | 9.83 (9.82-9.89) | 4.00x |
| fuzzy, 32 clients, p99 | ms | 97.5 (97.2-100) | 29.9 (29.8-30.1) | 3.26x |
| fuzzy, 32 clients, throughput | queries/s | 751 (747-756) | 2,883 (2,877-2,884) | 3.84x |
| wildcard, 1 client, p50 | ms | 0.368 (0.35-0.368) | 0.149 (0.148-0.149) | 2.47x |
| wildcard, 1 client, p99 | ms | 0.491 (0.478-0.492) | 0.192 (0.192-0.193) | 2.56x |
| wildcard, 1 client, throughput | queries/s | 2,895 (2,883-3,057) | 6,593 (6,589-6,618) | 2.28x |
| wildcard, 8 clients, p50 | ms | 0.617 (0.602-0.631) | 0.237 (0.237-0.238) | 2.60x |
| wildcard, 8 clients, p99 | ms | 1.42 (1.32-1.48) | 0.442 (0.442-0.444) | 3.21x |
| wildcard, 8 clients, throughput | queries/s | 12,407 (12,226-12,660) | 31,800 (31,779-31,823) | 2.56x |
| wildcard, 32 clients, p50 | ms | 1.46 (1.44-1.47) | 0.586 (0.584-0.59) | 2.50x |
| wildcard, 32 clients, p99 | ms | 10.8 (10.4-11.3) | 3.31 (3.29-3.31) | 3.26x |
| wildcard, 32 clients, throughput | queries/s | 14,320 (14,100-14,764) | 39,973 (39,913-39,979) | 2.79x |
| facet, 1 client, p50 | ms | 0.395 (0.369-0.396) | 0.182 (0.181-0.182) | 2.17x |
| facet, 1 client, p99 | ms | 7.07 (6.97-7.8) | 0.7 (0.699-0.701) | 10.09x |
| facet, 1 client, throughput | queries/s | 1,444 (1,394-1,519) | 4,702 (4,700-4,741) | 3.26x |
| facet, 8 clients, p50 | ms | 0.736 (0.709-0.742) | 0.281 (0.281-0.282) | 2.62x |
| facet, 8 clients, p99 | ms | 11.8 (11.5-12.5) | 1.14 (1.14-1.14) | 10.36x |
| facet, 8 clients, throughput | queries/s | 6,589 (6,412-6,814) | 24,228 (24,156-24,229) | 3.68x |
| facet, 32 clients, p50 | ms | 2.23 (2.08-2.24) | 0.769 (0.767-0.772) | 2.90x |
| facet, 32 clients, p99 | ms | 42 (40.6-44.1) | 4.53 (4.5-4.54) | 9.26x |
| facet, 32 clients, throughput | queries/s | 7,059 (6,891-7,346) | 29,137 (29,104-29,168) | 4.13x |
| sort, 1 client, p50 | ms | 0.387 (0.369-0.391) | 0.168 (0.168-0.168) | 2.30x |
| sort, 1 client, p99 | ms | 0.663 (0.633-0.673) | 0.26 (0.26-0.26) | 2.55x |
| sort, 1 client, throughput | queries/s | 2,350 (2,333-2,457) | 5,662 (5,643-5,670) | 2.41x |
| sort, 8 clients, p50 | ms | 0.686 (0.685-0.689) | 0.251 (0.25-0.253) | 2.73x |
| sort, 8 clients, p99 | ms | 1.61 (1.59-1.61) | 0.457 (0.455-0.459) | 3.51x |
| sort, 8 clients, throughput | queries/s | 10,502 (10,467-10,580) | 29,772 (29,530-29,784) | 2.83x |
| sort, 32 clients, p50 | ms | 1.74 (1.73-1.77) | 0.624 (0.624-0.627) | 2.78x |
| sort, 32 clients, p99 | ms | 12.7 (12.5-12.8) | 3.62 (3.6-3.63) | 3.51x |
| sort, 32 clients, throughput | queries/s | 11,839 (11,805-11,937) | 36,508 (36,459-36,617) | 3.08x |
| highlight, 1 client, p50 | ms | 0.548 (0.542-0.562) | 0.2 (0.2-0.201) | 2.74x |
| highlight, 1 client, p99 | ms | 0.711 (0.708-0.73) | 0.265 (0.265-0.265) | 2.68x |
| highlight, 1 client, throughput | queries/s | 1,772 (1,731-1,798) | 4,756 (4,736-4,762) | 2.68x |
| highlight, 8 clients, p50 | ms | 0.897 (0.88-0.907) | 0.317 (0.317-0.318) | 2.83x |
| highlight, 8 clients, p99 | ms | 1.93 (1.85-1.96) | 0.506 (0.505-0.507) | 3.82x |
| highlight, 8 clients, throughput | queries/s | 8,015 (7,929-8,224) | 23,316 (23,266-23,330) | 2.91x |
| highlight, 32 clients, p50 | ms | 2.37 (2.35-2.46) | 0.724 (0.723-0.726) | 3.27x |
| highlight, 32 clients, p99 | ms | 15 (14.6-15.1) | 3.83 (3.83-3.83) | 3.93x |
| highlight, 32 clients, throughput | queries/s | 9,021 (8,883-9,211) | 31,980 (31,887-31,983) | 3.55x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.63-1.65) | 1.09 (1.06-1.1) | 1.50x |
| vector-ann, 1 client, p99 | ms | 2.15 (2.06-2.24) | 1.21 (1.2-1.21) | 1.79x |
| vector-ann, 1 client, throughput | queries/s | 610 (609-611) | 917 (904-932) | 1.50x |
| vector-ann, 8 clients, p50 | ms | 8.05 (8.03-8.06) | 4.08 (4.08-4.09) | 1.97x |
| vector-ann, 8 clients, p99 | ms | 17 (16.9-17.1) | 7.08 (7.07-7.14) | 2.40x |
| vector-ann, 8 clients, throughput | queries/s | 952 (948-954) | 1,873 (1,873-1,873) | 1.97x |
| vector-ann, 32 clients, p50 | ms | 29.9 (29.8-29.9) | 15.8 (15.7-15.8) | 1.89x |
| vector-ann, 32 clients, p99 | ms | 56.6 (53.7-57.4) | 36.9 (36.9-37.3) | 1.53x |
| vector-ann, 32 clients, throughput | queries/s | 1,040 (1,038-1,044) | 1,915 (1,914-1,921) | 1.84x |
| vector-exact, 1 client, p50 | ms | 17.1 (17.1-17.2) | 5.45 (5.38-5.47) | 3.15x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.3-18.5) | 6.4 (6.3-6.41) | 2.86x |
| vector-exact, 1 client, throughput | queries/s | 58.1 (58-58.3) | 181 (180-184) | 3.12x |
| vector-exact, 8 clients, p50 | ms | 41.9 (41.5-42) | 9.14 (9.06-9.31) | 4.58x |
| vector-exact, 8 clients, p99 | ms | 62.8 (62.7-63.3) | 11.8 (11.8-12) | 5.31x |
| vector-exact, 8 clients, throughput | queries/s | 187 (187-189) | 853 (843-861) | 4.57x |
| vector-exact, 32 clients, p50 | ms | 170 (167-170) | 27.7 (27.4-30.1) | 6.13x |
| vector-exact, 32 clients, p99 | ms | 224 (224-226) | 46.8 (46.6-49) | 4.80x |
| vector-exact, 32 clients, throughput | queries/s | 189 (188-192) | 1,011 (959-1,038) | 5.36x |
| peak RSS over the run | MiB | 2,277 (2,244-3,381) | 1,565 (1,542-1,567) | 1.45x |
| RSS at the end | MiB | 2,076 (1,722-2,119) | 877 (874-879) | 2.37x |
| Java heap used at the end | MiB | 396 (385-402) | n/a | n/a |
| disk at the end | MiB | 552 (551-552) | 469 (469-469) | 1.18x |
| restart with built indexes, to healthy | s | 2.9 (2.8-2.91) | 0.741 (0.735-0.747) | 3.91x |
| restart with built indexes, to first query | s | 3.45 (3.32-3.46) | 0.742 (0.736-0.748) | 4.65x |
| RSS after the restart | MiB | 654 (651-723) | 365 (362-365) | 1.79x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client**: decaf answered 917 queries per second and Java 610. Since
  rc3.16, decaf walks the graph of one query on the cores that the running queries leave free.
  Decaf's recall in these queries was higher in all three builds of the recall check (see below).
- **Compound**: since rc3.18, decaf asks the cheapest clause of a compound query first, so the
  required text clause no longer scores every document that the other clauses rule out. Since
  rc3.22, the highest score a block of documents can reach is computed exactly, without a safety
  margin, so a block whose best document can only tie the current tenth hit is skipped. Decaf
  answered 27,061 compound queries per second at 32 clients and Java 9,845 (2.75x).
- **Fuzzy**: since rc3.19, decaf sums the scores of a disjunction of many terms, such as the
  terms a fuzzy query expands to, once per block of documents instead of walking every term
  separately. The scores are the same as before. Decaf answered 1,246 fuzzy queries per second
  at 1 client and Java 154 (8.05x); at 32 clients 2,883 and 751 (3.84x).
- **Facet**: since rc3.22, a facet query that counts buckets finds its ten hits as a query
  without facets does, and counts the facets over the matching documents without scoring each
  of them. Decaf's p99 at 32 clients was 4.53 ms and Java's 42 ms.
- **Vector-exact**: since rc3.22, exact searches that run at the same time share one pass over
  the vectors and score up to four queries per vector at once. Decaf answered 853 exact queries
  per second at 8 clients and Java 187 (4.57x).
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 83,779 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 610 queries per second at 1 client, 952 at 8 (1.6x) and
  1,040 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 17.7 to 20.6 in the Java
  rounds and 23.3 to 32.2 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.24 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261226T084407-recall)) | 0.4020 | 0.4485 | 0.1 | 0.1 | 94 of 200 | 94 of 200 |
| 2 ([data](results/20261226T084407-recall-build2)) | 0.4015 | 0.4940 | 0.1 | 0.1 | 88 of 200 | 105 of 200 |
| 3 ([data](results/20261226T084407-recall-build3)) | 0.4325 | 0.4825 | 0.1 | 0.1 | 87 of 200 | 110 of 200 |

Java's mean recall ranged from 0.4015 to 0.4325 and decaf's from 0.4485 to 0.4940. Decaf's recall
was higher in each of the three builds, by 0.05 to 0.09. Three builds are a small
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
