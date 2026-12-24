<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

This repository compares two implementations of mongot, the search server behind MongoDB
`$search` and `$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image, version 1.80.0 (from
  `/mongot-on-prem/VERSION.txt` in the image),
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: published as the multi-arch image `jeroenvervaeke/mongot-decaf`. Tags such as
  `rc3.15`, which the run below used, are release candidates.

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
Run of 24 December 2026. The raw data is in [`results/20261224T021653/`](results/20261224T021653): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log. The three recall
checks are in the directories that end in `-recall`, `-recall-build2` and `-recall-build3`. The
first one was made before the check also counted open cursors. An earlier run used a data
generator that repeated the same documents many times; it was discarded and its results were
removed.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java 1.80.0, `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.15` (amd64 image `sha256:2618fce0…7afc7`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf.

### Speed and resources

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates. The p50 lag row has no ratio, because decaf's median lag
is below what the method resolves.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 1.93 (1.9-1.94) | 0.382 (0.362-0.581) | 5.05x |
| RSS 5 s after start, no indexes | MiB | 330 (327-337) | 22.6 (22.4-22.6) | 14.62x |
| initial sync, text documents | docs/s | 88,817 (88,620-93,180) | 197,583 (190,255-200,707) | 2.22x |
| initial sync, 768-dim vectors | docs/s | 5,863 (5,748-5,991) | 7,088 (6,595-7,316) | 1.21x |
| lag at 1000 writes/s, p50 | ms | 962 (913-1,007) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,048 (1,033-1,052) | 5.45 (5.19-5.63) | 192x |
| term, 1 client, p50 | ms | 0.236 (0.229-0.243) | 0.088 (0.087-0.089) | 2.68x |
| term, 1 client, p99 | ms | 0.438 (0.386-0.445) | 0.11 (0.109-0.11) | 3.98x |
| term, 1 client, throughput | queries/s | 3,971 (3,889-4,193) | 10,891 (10,870-11,058) | 2.74x |
| term, 8 clients, p50 | ms | 0.431 (0.414-0.434) | 0.139 (0.139-0.14) | 3.10x |
| term, 8 clients, p99 | ms | 1.17 (0.916-1.28) | 0.227 (0.227-0.229) | 5.13x |
| term, 8 clients, throughput | queries/s | 16,233 (16,091-17,472) | 54,195 (54,162-54,285) | 3.34x |
| term, 32 clients, p50 | ms | 1.14 (1.12-1.17) | 0.35 (0.35-0.351) | 3.25x |
| term, 32 clients, p99 | ms | 6.77 (6.68-6.78) | 1.44 (1.44-1.45) | 4.69x |
| term, 32 clients, throughput | queries/s | 19,909 (19,689-20,489) | 74,428 (74,382-74,479) | 3.74x |
| phrase, 1 client, p50 | ms | 0.234 (0.233-0.245) | 0.112 (0.11-0.112) | 2.09x |
| phrase, 1 client, p99 | ms | 1.38 (1.36-1.4) | 0.459 (0.455-0.46) | 3.01x |
| phrase, 1 client, throughput | queries/s | 2,995 (2,882-2,996) | 7,201 (7,198-7,324) | 2.40x |
| phrase, 8 clients, p50 | ms | 0.457 (0.445-0.459) | 0.224 (0.222-0.224) | 2.04x |
| phrase, 8 clients, p99 | ms | 2.41 (2.33-2.43) | 1.29 (1.28-1.29) | 1.87x |
| phrase, 8 clients, throughput | queries/s | 12,535 (12,470-12,882) | 24,833 (24,806-25,015) | 1.98x |
| phrase, 32 clients, p50 | ms | 1.19 (1.14-1.2) | 0.741 (0.738-0.743) | 1.60x |
| phrase, 32 clients, p99 | ms | 14.1 (14.1-14.3) | 6.06 (6.05-6.1) | 2.34x |
| phrase, 32 clients, throughput | queries/s | 14,298 (14,076-14,461) | 27,229 (27,206-27,348) | 1.90x |
| compound, 1 client, p50 | ms | 0.433 (0.43-0.436) | 0.303 (0.3-0.306) | 1.43x |
| compound, 1 client, p99 | ms | 1.03 (1.02-1.06) | 0.676 (0.674-0.681) | 1.52x |
| compound, 1 client, throughput | queries/s | 2,031 (2,009-2,036) | 3,169 (3,161-3,200) | 1.56x |
| compound, 8 clients, p50 | ms | 0.754 (0.751-0.759) | 0.553 (0.552-0.553) | 1.36x |
| compound, 8 clients, p99 | ms | 1.95 (1.94-1.99) | 1.45 (1.45-1.46) | 1.34x |
| compound, 8 clients, throughput | queries/s | 9,067 (9,065-9,133) | 12,633 (12,631-12,665) | 1.39x |
| compound, 32 clients, p50 | ms | 2.04 (2.01-2.07) | 1.9 (1.89-1.9) | 1.07x |
| compound, 32 clients, p99 | ms | 14.5 (14.1-14.6) | 7.51 (7.44-7.51) | 1.93x |
| compound, 32 clients, throughput | queries/s | 10,110 (10,077-10,306) | 13,598 (13,588-13,621) | 1.34x |
| fuzzy, 1 client, p50 | ms | 6.8 (6.77-6.82) | 3.18 (3.17-3.2) | 2.14x |
| fuzzy, 1 client, p99 | ms | 12.8 (12.8-12.8) | 6.03 (5.94-6.06) | 2.13x |
| fuzzy, 1 client, throughput | queries/s | 152 (152-153) | 321 (320-322) | 2.11x |
| fuzzy, 8 clients, p50 | ms | 10.8 (10.6-10.8) | 6.92 (6.91-6.94) | 1.56x |
| fuzzy, 8 clients, p99 | ms | 22.9 (22.9-23) | 15 (15-15) | 1.53x |
| fuzzy, 8 clients, throughput | queries/s | 727 (725-734) | 1,121 (1,120-1,122) | 1.54x |
| fuzzy, 32 clients, p50 | ms | 39.8 (39.5-40.2) | 26.1 (26-26.2) | 1.53x |
| fuzzy, 32 clients, p99 | ms | 99.7 (98.7-101) | 62.6 (62.5-64.2) | 1.59x |
| fuzzy, 32 clients, throughput | queries/s | 739 (732-743) | 1,144 (1,144-1,145) | 1.55x |
| wildcard, 1 client, p50 | ms | 0.351 (0.346-0.356) | 0.151 (0.15-0.151) | 2.32x |
| wildcard, 1 client, p99 | ms | 0.479 (0.471-0.485) | 0.193 (0.192-0.193) | 2.48x |
| wildcard, 1 client, throughput | queries/s | 3,072 (3,032-3,089) | 6,494 (6,466-6,518) | 2.11x |
| wildcard, 8 clients, p50 | ms | 0.605 (0.605-0.606) | 0.252 (0.252-0.253) | 2.40x |
| wildcard, 8 clients, p99 | ms | 1.36 (1.27-1.52) | 0.465 (0.464-0.466) | 2.92x |
| wildcard, 8 clients, throughput | queries/s | 12,711 (12,455-13,090) | 29,953 (29,892-29,968) | 2.36x |
| wildcard, 32 clients, p50 | ms | 1.45 (1.38-1.48) | 0.625 (0.622-0.626) | 2.32x |
| wildcard, 32 clients, p99 | ms | 10.7 (10.1-10.8) | 3.59 (3.56-3.6) | 2.98x |
| wildcard, 32 clients, throughput | queries/s | 14,732 (14,676-14,882) | 36,987 (36,979-37,082) | 2.51x |
| facet, 1 client, p50 | ms | 0.369 (0.362-0.374) | 0.203 (0.203-0.206) | 1.82x |
| facet, 1 client, p99 | ms | 6.45 (6.37-7.03) | 3.1 (3.1-3.1) | 2.08x |
| facet, 1 client, throughput | queries/s | 1,552 (1,507-1,572) | 2,885 (2,870-2,906) | 1.86x |
| facet, 8 clients, p50 | ms | 0.724 (0.692-0.725) | 0.345 (0.345-0.346) | 2.10x |
| facet, 8 clients, p99 | ms | 10.9 (10.8-11.7) | 5.14 (5.14-5.14) | 2.12x |
| facet, 8 clients, throughput | queries/s | 6,888 (6,866-6,892) | 14,002 (13,995-14,018) | 2.03x |
| facet, 32 clients, p50 | ms | 2.06 (2.06-2.09) | 1.43 (1.43-1.44) | 1.43x |
| facet, 32 clients, p99 | ms | 39.1 (38.5-41.3) | 10.3 (10.3-10.3) | 3.80x |
| facet, 32 clients, throughput | queries/s | 7,479 (7,352-7,499) | 14,875 (14,831-14,907) | 1.99x |
| sort, 1 client, p50 | ms | 0.374 (0.367-0.379) | 0.175 (0.175-0.175) | 2.14x |
| sort, 1 client, p99 | ms | 0.65 (0.64-0.669) | 0.274 (0.273-0.275) | 2.37x |
| sort, 1 client, throughput | queries/s | 2,418 (2,387-2,479) | 5,416 (5,414-5,426) | 2.24x |
| sort, 8 clients, p50 | ms | 0.688 (0.68-0.693) | 0.271 (0.27-0.271) | 2.54x |
| sort, 8 clients, p99 | ms | 1.63 (1.62-1.66) | 0.496 (0.492-0.498) | 3.29x |
| sort, 8 clients, throughput | queries/s | 10,491 (10,384-10,690) | 27,597 (27,515-27,704) | 2.63x |
| sort, 32 clients, p50 | ms | 1.75 (1.7-1.75) | 0.687 (0.686-0.688) | 2.55x |
| sort, 32 clients, p99 | ms | 12.7 (12.6-12.8) | 3.89 (3.87-3.91) | 3.26x |
| sort, 32 clients, throughput | queries/s | 11,875 (11,842-12,161) | 33,261 (33,244-33,365) | 2.80x |
| highlight, 1 client, p50 | ms | 0.534 (0.525-0.542) | 0.209 (0.207-0.21) | 2.56x |
| highlight, 1 client, p99 | ms | 0.697 (0.688-0.702) | 0.274 (0.274-0.275) | 2.54x |
| highlight, 1 client, throughput | queries/s | 1,817 (1,795-1,856) | 4,570 (4,536-4,595) | 2.51x |
| highlight, 8 clients, p50 | ms | 0.874 (0.861-0.884) | 0.33 (0.33-0.331) | 2.65x |
| highlight, 8 clients, p99 | ms | 1.86 (1.76-1.89) | 0.524 (0.523-0.527) | 3.54x |
| highlight, 8 clients, throughput | queries/s | 8,233 (8,184-8,447) | 22,508 (22,450-22,519) | 2.73x |
| highlight, 32 clients, p50 | ms | 2.35 (2.23-2.38) | 0.763 (0.761-0.766) | 3.08x |
| highlight, 32 clients, p99 | ms | 14.9 (14.7-15) | 4.04 (3.99-4.05) | 3.68x |
| highlight, 32 clients, throughput | queries/s | 9,245 (9,168-9,483) | 30,306 (30,295-30,314) | 3.28x |
| vector-ann, 1 client, p50 | ms | 1.62 (1.61-1.64) | 2.53 (2.48-2.54) | 0.64x |
| vector-ann, 1 client, p99 | ms | 2.27 (2.14-2.28) | 2.7 (2.67-2.71) | 0.84x |
| vector-ann, 1 client, throughput | queries/s | 606 (604-622) | 394 (393-403) | 0.65x |
| vector-ann, 8 clients, p50 | ms | 7.94 (7.8-8.02) | 4.13 (4.12-4.13) | 1.92x |
| vector-ann, 8 clients, p99 | ms | 16.6 (16.6-16.9) | 6.92 (6.92-6.94) | 2.41x |
| vector-ann, 8 clients, throughput | queries/s | 971 (957-982) | 1,866 (1,859-1,872) | 1.92x |
| vector-ann, 32 clients, p50 | ms | 29.5 (28.6-29.6) | 15.9 (15.9-16) | 1.85x |
| vector-ann, 32 clients, p99 | ms | 55.3 (53.5-55.4) | 36.9 (36.7-37.6) | 1.50x |
| vector-ann, 32 clients, throughput | queries/s | 1,053 (1,048-1,086) | 1,893 (1,887-1,903) | 1.80x |
| vector-exact, 1 client, p50 | ms | 17.2 (17.1-17.3) | 5.37 (5.37-5.41) | 3.20x |
| vector-exact, 1 client, p99 | ms | 18.5 (18.4-19.1) | 6.93 (6.88-6.99) | 2.67x |
| vector-exact, 1 client, throughput | queries/s | 57.9 (57.7-58.3) | 183 (181-183) | 3.15x |
| vector-exact, 8 clients, p50 | ms | 41.8 (41.7-42.1) | 23.9 (23.3-30.1) | 1.75x |
| vector-exact, 8 clients, p99 | ms | 62.9 (62.1-63.1) | 33 (28.7-35.1) | 1.91x |
| vector-exact, 8 clients, throughput | queries/s | 188 (187-188) | 319 (300-346) | 1.70x |
| vector-exact, 32 clients, p50 | ms | 168 (167-169) | 76.4 (76.1-77.4) | 2.20x |
| vector-exact, 32 clients, p99 | ms | 232 (228-242) | 96.9 (95.2-99) | 2.39x |
| vector-exact, 32 clients, throughput | queries/s | 191 (189-192) | 441 (441-444) | 2.31x |
| peak RSS over the run | MiB | 2,984 (2,809-3,353) | 1,850 (1,830-2,025) | 1.61x |
| RSS at the end | MiB | 2,072 (1,811-2,116) | 866 (862-872) | 2.39x |
| Java heap used at the end | MiB | 292 (180-321) | n/a | n/a |
| disk at the end | MiB | 545 (544-556) | 469 (469-469) | 1.16x |
| restart with built indexes, to healthy | s | 2.84 (2.82-2.88) | 0.75 (0.733-0.774) | 3.79x |
| restart with built indexes, to first query | s | 3.37 (3.34-3.42) | 0.751 (0.734-0.775) | 4.49x |
| RSS after the restart | MiB | 720 (713-722) | 364 (358-367) | 1.98x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- **Vector-ann at 1 client** is the one class where Java is faster: 606 against 394 queries per
  second. At 8 and 32 clients decaf is faster. Decaf's recall in these queries was slightly higher
  in all three builds of the recall check (see below).
- **Compound at 32 clients** has almost the same median latency on both images (1.07x); decaf's
  p99 and throughput are better.
- **Open cursors.** A reply leaves a cursor open when the query has more hits than the first
  batch; the client then kills it, and the latency includes that. In a count with the recall
  check, both images left a cursor open for the same queries: all 200 of term, compound, fuzzy,
  wildcard, facet, sort and highlight, 41 of 200 phrase queries, and none of the vector queries.
  So the extra round trip weighs the same on both images.
- **The Java heap** in use at the end depends on when the last garbage collection ran. Peak RSS
  is the better measure of what the process needed.
- **The load client** sustained 74,428 term queries per second at 32 clients against decaf, the
  highest rate in the table. Every other row has a lower rate, so the client was not their limit.
  For the term row at 32 clients itself we cannot rule it out: we did not measure the client's
  CPU use during the run.
- **Java's vector-ann scaling** is flat: 606 queries per second at 1 client, 971 at 8 (1.6x) and
  1,053 at 32. Java had 8 cores and an 8 GB heap. We did not investigate why it scales this way.
- **Machine load.** The highest one-minute load of the whole machine was 16.9 to 20.0 in the Java
  rounds and 25.3 to 26.2 in the decaf rounds. The load counts every thread that is running or
  waiting to run, on the whole machine. It includes the benchmark's own mongot, client and mongod,
  which are pinned to separate core sets that together cover all 24 logical CPUs. A load above 24
  means that threads were queued for a CPU at times. The load was higher in the decaf rounds; we
  did not break it down by process, so we cannot say which threads made the difference. The cores
  of the mongot under test were at least 99.6 % idle just before every query measurement; we did
  not measure what else ran during the measurements.

### Vector search recall

Recall@10 of the 200 vector-ann queries (`numCandidates` 100, `limit` 10), measured as described
under [Correctness](#correctness), on the same data as the benchmark. The check builds the vector
index anew each time, and the graph of an approximate index differs from build to build, so it
ran three times. "Top hit found" counts the queries whose first ANN hit is the first exact hit.

| build | Java mean recall@10 | decaf mean recall@10 | Java lowest | decaf lowest | Java top hit found | decaf top hit found |
|---|---|---|---|---|---|---|
| 1 ([data](results/20261224T021653-recall)) | 0.393 | 0.441 | 0.0 | 0.1 | 91 of 200 | 94 of 200 |
| 2 ([data](results/20261224T021653-recall-build2)) | 0.407 | 0.440 | 0.0 | 0.1 | 84 of 200 | 86 of 200 |
| 3 ([data](results/20261224T021653-recall-build3)) | 0.411 | 0.473 | 0.1 | 0.1 | 87 of 200 | 96 of 200 |

Java's mean recall ranged from 0.393 to 0.411 and decaf's from 0.440 to 0.473. The ranges do not
overlap: decaf's recall was higher in all three builds, by 0.03 to 0.06. Three builds are a small
sample. In any case decaf does not buy its vector speed with worse results.

Exact search returned the same top 10 ids with the same scores on both images for all 200
queries in every build. The order differed in one query in one build, between hits with equal
scores. The recall of both images is low because the vectors are uniformly random, which puts most
vectors at a similar distance from any query and makes approximate search hard; 100 candidates is
also a small number for 768 dimensions.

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
