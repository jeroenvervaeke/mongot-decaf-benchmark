<p align="center"><img src="assets/versus-banner.svg" alt="mongot vs mongot-decaf benchmarks" width="100%"></p>

# mongot-decaf benchmark

Same server. Less Java.

This repository compares two builds of mongot, the search server behind MongoDB `$search` and
`$vectorSearch`, on one machine with one script:

- **Java mongot**: the official MongoDB Community Search image,
  `mongodb/mongodb-community-search@sha256:4eab2db5e2516124ca1a0d7cd28cc7061ac331e05f352a9e99f943c0baba8812`.
- **mongot-decaf**: a reimplementation in Rust, published as the multi-arch image
  `jeroenvervaeke/mongot-decaf`. The run below used the tag `rc3.14`.

Both run as containers from their public images with the same configuration file
([`config/mongot.yml`](config/mongot.yml)), against the same mongod, on the same cores.

## Results

<!-- RESULTS:BEGIN -->
Run of 23 December 2026, raw data in [`results/20261223T204822/`](results/20261223T204822): one JSON file per round,
`run.json` with the machine and the image digests, `table.md` and the log.

- **Machine**: Intel Core i9-12900K (8 performance cores with 2 threads each, 8 efficiency
  cores; 24 logical CPUs), 31 GiB RAM, Samsung 990 PRO NVMe SSD, Linux 7.3.8, Docker 29.10.2, x86_64.
- **Cores**: mongot under test on 0-7 (4 performance cores), load client on 8-15 (the other 4
  performance cores), mongod on 16-23 (the efficiency cores).
- **Images**: Java `mongodb/mongodb-community-search@sha256:4eab2db5…8812`; decaf
  `jeroenvervaeke/mongot-decaf:rc3.14` (amd64 image `sha256:175b6570…edde62`); mongod 9.0.9.
- **Rounds**: 3 per image, in the order Java, decaf, decaf, Java, Java, decaf. The cores of the
  mongot under test were at least 99.6 % idle before every query measurement.

A cell gives the median of the 3 rounds and, in brackets, the lowest and the highest round. The
last column divides the medians so that a value above 1 means decaf did better: Java / decaf for
times and sizes, decaf / Java for rates.

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 2.04 (1.99-2.78) | 0.623 (0.546-0.677) | 3.27x |
| RSS 5 s after start, no indexes | MiB | 346 (333-347) | 22.8 (22.6-23) | 15.18x |
| initial sync, text documents | docs/s | 92,286 (89,804-92,991) | 194,608 (191,886-195,351) | 2.11x |
| initial sync, 768-dim vectors | docs/s | 6,246 (6,073-6,836) | 10,944 (10,895-11,208) | 1.75x |
| lag at 1000 writes/s, p50 | ms | 917 (841-1,022) | 0.492 (0.484-0.546) | 1,865x |
| lag at 1000 writes/s, max of 50 | ms | 1,064 (1,051-1,082) | 5.3 (5.23-5.3) | 201x |
| term, 1 client, p50 | ms | 0.234 (0.232-0.238) | 0.083 (0.081-0.083) | 2.82x |
| term, 1 client, p99 | ms | 0.414 (0.385-0.432) | 0.102 (0.101-0.103) | 4.06x |
| term, 1 client, throughput | queries/s | 4,325 (4,211-4,394) | 12,121 (12,019-12,314) | 2.80x |
| term, 8 clients, p50 | ms | 0.416 (0.415-0.419) | 0.129 (0.129-0.129) | 3.22x |
| term, 8 clients, p99 | ms | 1.04 (0.997-1.18) | 0.213 (0.213-0.214) | 4.90x |
| term, 8 clients, throughput | queries/s | 17,973 (17,445-17,986) | 60,597 (60,261-60,623) | 3.37x |
| term, 32 clients, p50 | ms | 1.06 (1.04-1.09) | 0.327 (0.326-0.327) | 3.24x |
| term, 32 clients, p99 | ms | 6.53 (6.49-6.87) | 1.35 (1.33-1.35) | 4.84x |
| term, 32 clients, throughput | queries/s | 21,281 (21,200-21,289) | 82,059 (82,026-82,626) | 3.86x |
| phrase, 1 client, p50 | ms | 0.204 (0.199-0.205) | 0.099 (0.098-0.1) | 2.06x |
| phrase, 1 client, p99 | ms | 1.43 (1.4-1.45) | 0.43 (0.429-0.432) | 3.33x |
| phrase, 1 client, throughput | queries/s | 3,569 (3,527-3,583) | 8,668 (8,572-8,681) | 2.43x |
| phrase, 8 clients, p50 | ms | 0.39 (0.383-0.392) | 0.189 (0.189-0.19) | 2.06x |
| phrase, 8 clients, p99 | ms | 2.4 (2.4-2.43) | 1.29 (1.28-1.29) | 1.87x |
| phrase, 8 clients, throughput | queries/s | 14,657 (14,594-14,799) | 30,324 (30,313-30,442) | 2.07x |
| phrase, 32 clients, p50 | ms | 0.964 (0.954-0.969) | 0.56 (0.56-0.563) | 1.72x |
| phrase, 32 clients, p99 | ms | 13.3 (13.2-13.3) | 5.69 (5.67-5.74) | 2.33x |
| phrase, 32 clients, throughput | queries/s | 16,707 (16,574-16,732) | 33,227 (33,195-33,352) | 1.99x |
| compound, 1 client, p50 | ms | 0.435 (0.434-0.439) | 0.294 (0.291-0.296) | 1.48x |
| compound, 1 client, p99 | ms | 1.52 (1.52-1.53) | 0.917 (0.911-0.918) | 1.66x |
| compound, 1 client, throughput | queries/s | 2,148 (2,133-2,150) | 3,248 (3,244-3,285) | 1.51x |
| compound, 8 clients, p50 | ms | 0.74 (0.729-0.74) | 0.579 (0.578-0.58) | 1.28x |
| compound, 8 clients, p99 | ms | 2.44 (2.41-2.45) | 1.99 (1.99-2) | 1.22x |
| compound, 8 clients, throughput | queries/s | 9,477 (9,458-9,633) | 12,821 (12,804-12,824) | 1.35x |
| compound, 32 clients, p50 | ms | 1.87 (1.87-1.88) | 1.87 (1.86-1.88) | 1.00x |
| compound, 32 clients, p99 | ms | 14.2 (14-14.4) | 7.88 (7.86-7.93) | 1.80x |
| compound, 32 clients, throughput | queries/s | 10,635 (10,621-10,710) | 13,783 (13,761-13,813) | 1.30x |
| fuzzy, 1 client, p50 | ms | 6.53 (6.49-6.67) | 3.13 (3.11-3.17) | 2.09x |
| fuzzy, 1 client, p99 | ms | 13.1 (13-13.3) | 6.29 (6.29-6.49) | 2.09x |
| fuzzy, 1 client, throughput | queries/s | 158 (155-159) | 328 (323-332) | 2.07x |
| fuzzy, 8 clients, p50 | ms | 10.6 (10.4-10.6) | 6.82 (6.8-6.83) | 1.55x |
| fuzzy, 8 clients, p99 | ms | 24.1 (23.7-24.3) | 15.3 (15.1-15.3) | 1.58x |
| fuzzy, 8 clients, throughput | queries/s | 741 (736-756) | 1,150 (1,148-1,151) | 1.55x |
| fuzzy, 32 clients, p50 | ms | 38.6 (38-39.1) | 25.4 (25.3-25.5) | 1.52x |
| fuzzy, 32 clients, p99 | ms | 102 (101-104) | 63.5 (62.2-63.8) | 1.61x |
| fuzzy, 32 clients, throughput | queries/s | 758 (749-763) | 1,169 (1,168-1,173) | 1.54x |
| wildcard, 1 client, p50 | ms | 0.354 (0.344-0.36) | 0.15 (0.149-0.151) | 2.36x |
| wildcard, 1 client, p99 | ms | 0.475 (0.475-0.489) | 0.227 (0.226-0.228) | 2.09x |
| wildcard, 1 client, throughput | queries/s | 2,971 (2,937-3,018) | 6,512 (6,482-6,569) | 2.19x |
| wildcard, 8 clients, p50 | ms | 0.614 (0.604-0.617) | 0.26 (0.26-0.26) | 2.36x |
| wildcard, 8 clients, p99 | ms | 1.48 (1.45-1.52) | 0.495 (0.495-0.495) | 2.99x |
| wildcard, 8 clients, throughput | queries/s | 12,361 (12,315-12,397) | 29,047 (29,007-29,048) | 2.35x |
| wildcard, 32 clients, p50 | ms | 1.46 (1.45-1.48) | 0.65 (0.648-0.651) | 2.24x |
| wildcard, 32 clients, p99 | ms | 10.9 (10.3-11) | 3.75 (3.72-3.76) | 2.91x |
| wildcard, 32 clients, throughput | queries/s | 14,469 (14,397-14,635) | 35,409 (35,373-35,519) | 2.45x |
| facet, 1 client, p50 | ms | 0.366 (0.363-0.368) | 0.191 (0.189-0.192) | 1.92x |
| facet, 1 client, p99 | ms | 7.52 (7.18-8.15) | 3.4 (3.39-3.42) | 2.21x |
| facet, 1 client, throughput | queries/s | 1,535 (1,464-1,589) | 3,089 (3,074-3,100) | 2.01x |
| facet, 8 clients, p50 | ms | 0.696 (0.682-0.701) | 0.318 (0.317-0.32) | 2.19x |
| facet, 8 clients, p99 | ms | 12.6 (11.9-13.6) | 5.61 (5.6-5.61) | 2.26x |
| facet, 8 clients, throughput | queries/s | 6,756 (6,513-7,022) | 14,687 (14,632-14,771) | 2.17x |
| facet, 32 clients, p50 | ms | 1.97 (1.92-2.03) | 1.3 (1.3-1.31) | 1.51x |
| facet, 32 clients, p99 | ms | 45.8 (42.2-48.3) | 11 (11-11.1) | 4.17x |
| facet, 32 clients, throughput | queries/s | 7,265 (7,028-7,565) | 15,541 (15,446-15,559) | 2.14x |
| sort, 1 client, p50 | ms | 0.348 (0.343-0.351) | 0.171 (0.169-0.172) | 2.04x |
| sort, 1 client, p99 | ms | 0.67 (0.644-0.713) | 0.353 (0.349-0.357) | 1.90x |
| sort, 1 client, throughput | queries/s | 2,769 (2,752-2,818) | 5,723 (5,672-5,786) | 2.07x |
| sort, 8 clients, p50 | ms | 0.618 (0.615-0.62) | 0.267 (0.265-0.267) | 2.31x |
| sort, 8 clients, p99 | ms | 1.59 (1.54-1.63) | 0.573 (0.572-0.576) | 2.77x |
| sort, 8 clients, throughput | queries/s | 11,813 (11,799-11,916) | 28,462 (28,448-28,679) | 2.41x |
| sort, 32 clients, p50 | ms | 1.5 (1.48-1.5) | 0.681 (0.678-0.683) | 2.20x |
| sort, 32 clients, p99 | ms | 11.6 (11.6-11.8) | 4.03 (4.02-4.06) | 2.88x |
| sort, 32 clients, throughput | queries/s | 13,659 (13,578-13,803) | 33,878 (33,839-33,879) | 2.48x |
| highlight, 1 client, p50 | ms | 0.52 (0.517-0.525) | 0.196 (0.195-0.196) | 2.65x |
| highlight, 1 client, p99 | ms | 0.659 (0.651-0.688) | 0.246 (0.244-0.246) | 2.68x |
| highlight, 1 client, throughput | queries/s | 1,964 (1,937-1,966) | 5,154 (5,152-5,167) | 2.62x |
| highlight, 8 clients, p50 | ms | 0.861 (0.861-0.863) | 0.306 (0.305-0.307) | 2.81x |
| highlight, 8 clients, p99 | ms | 1.9 (1.86-1.93) | 0.496 (0.495-0.497) | 3.83x |
| highlight, 8 clients, throughput | queries/s | 8,647 (8,592-8,654) | 25,401 (25,385-25,468) | 2.94x |
| highlight, 32 clients, p50 | ms | 2.2 (2.15-2.2) | 0.683 (0.68-0.684) | 3.22x |
| highlight, 32 clients, p99 | ms | 14.6 (14.5-14.7) | 3.94 (3.94-3.96) | 3.71x |
| highlight, 32 clients, throughput | queries/s | 9,747 (9,707-9,756) | 33,675 (33,631-33,776) | 3.45x |
| vector-ann, 1 client, p50 | ms | 1.11 (1.1-1.12) | 0.346 (0.341-0.352) | 3.21x |
| vector-ann, 1 client, p99 | ms | 1.47 (1.45-1.47) | 0.391 (0.389-0.392) | 3.75x |
| vector-ann, 1 client, throughput | queries/s | 890 (887-896) | 2,860 (2,821-2,901) | 3.22x |
| vector-ann, 8 clients, p50 | ms | 4.7 (4.53-4.86) | 0.495 (0.495-0.496) | 9.50x |
| vector-ann, 8 clients, p99 | ms | 11.1 (10.7-11.3) | 0.868 (0.867-0.871) | 12.76x |
| vector-ann, 8 clients, throughput | queries/s | 1,599 (1,553-1,654) | 15,488 (15,484-15,526) | 9.68x |
| vector-ann, 32 clients, p50 | ms | 17.4 (16.7-17.8) | 1.67 (1.66-1.68) | 10.39x |
| vector-ann, 32 clients, p99 | ms | 37.1 (36.5-37.4) | 7.67 (7.66-7.68) | 4.83x |
| vector-ann, 32 clients, throughput | queries/s | 1,796 (1,744-1,865) | 14,627 (14,619-14,689) | 8.14x |
| vector-exact, 1 client, p50 | ms | 17.9 (17.8-18.1) | 5.33 (5.32-5.42) | 3.35x |
| vector-exact, 1 client, p99 | ms | 19.2 (19.1-19.3) | 6.93 (6.92-7.02) | 2.77x |
| vector-exact, 1 client, throughput | queries/s | 55.7 (55.1-55.9) | 184 (181-184) | 3.30x |
| vector-exact, 8 clients, p50 | ms | 42.2 (42-42.3) | 26 (24.3-26.2) | 1.63x |
| vector-exact, 8 clients, p99 | ms | 59.5 (59.4-60.2) | 32.4 (31.6-34.4) | 1.84x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-189) | 318 (313-325) | 1.70x |
| vector-exact, 32 clients, p50 | ms | 169 (168-170) | 78.5 (78.1-78.9) | 2.15x |
| vector-exact, 32 clients, p99 | ms | 222 (215-223) | 102 (99.4-106) | 2.17x |
| vector-exact, 32 clients, throughput | queries/s | 191 (190-191) | 429 (426-432) | 2.25x |
| peak RSS over the run | MiB | 2,905 (2,213-3,288) | 1,964 (1,931-2,084) | 1.48x |
| RSS at the end | MiB | 2,002 (1,727-2,136) | 853 (850-858) | 2.35x |
| Java heap used at the end | MiB | 134 (109-493) | n/a | n/a |
| disk at the end | MiB | 474 (472-483) | 446 (446-446) | 1.06x |
| restart with built indexes, to healthy | s | 2.78 (2.74-2.83) | 0.711 (0.706-0.737) | 3.91x |
| restart with built indexes, to first query | s | 3.25 (3.2-3.26) | 0.711 (0.707-0.738) | 4.57x |
| RSS after the restart | MiB | 630 (578-745) | 365 (360-366) | 1.73x |

Query errors: none. Incomplete rounds: none.

Notes on reading the table:

- The lag of decaf, below 1 ms at the median, is close to what the method can resolve (see
  [replication lag](#what-is-measured-and-how)). The ratio for it says more about Java's lag of
  about one second than about the exact value for decaf.
- The Java heap in use at the end depends on when the last garbage collection ran, which explains
  the wide range. Peak RSS is the better measure of what the process needed.
- At 32 clients the compound queries have the same median latency on both images; decaf's p99
  and throughput are better.
- The highest one-minute load in `table.md` counts the benchmark's own client and server threads
  during the 32-client measurements, on a machine with 24 logical CPUs.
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
   round loads the same data. Word frequencies are skewed, as in natural text.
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
   acknowledged the insert, a search takes to find it. The search repeats about every millisecond,
   so a lag below about one millisecond plus one query cannot be resolved.
7. **Memory and disk.** Ten seconds after the lag test the script reads the RSS, the peak RSS of
   the process since it started (`VmHWM`), the Java heap in use (from `jcmd GC.heap_info`, Java
   only) and the size of the data directory.
8. **Restart.** mongot stops and starts again on the built indexes. The script times until the
   health check answers `SERVING` and until the first query succeeds, and reads the RSS after it.

The container image size is the uncompressed size that Docker reports for the image on the
machine's architecture.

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
| vector-ann | `$vectorSearch`, 100 candidates, limit 10 |
| vector-exact | `$vectorSearch` with `exact: true`, limit 10 |

### The load client

mongod talks to mongot over gRPC, with each command as a BSON document on the
`mongodb.BsonCommandService` service. The load client ([`loadgen/`](loadgen)) does the same and
sends queries to mongot directly, without mongod in between. This measures mongot itself, not
mongod's query planning or the network between them. Each client has its own HTTP/2 connection
and opens a new stream per query, as mongod does, and kills a cursor that a reply leaves open.

The load client runs on its own cores. The highest rate in the table is 82,000 term queries per
second at 32 clients against decaf. In a short check on the same cores, with an index of 10,000
documents, the client sent 140,000 phrase queries per second, so it has room above every rate in
the table and is not what limits them.

## Setup of the run

The machine, cores and images of the reported run are listed with the results and in `run.json`.

- **mongot under test**: Java mongot gets `--jvm-flags -Xmx8g`; both containers have a memory
  limit of 16 GB.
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
./run.sh --smoke                           # a quick check of the setup, a few minutes
./run.sh --decaf-image jeroenvervaeke/mongot-decaf:<tag> --rounds 3
./run.sh --server-cpus 0-7 --client-cpus 8-15 --mongod-cpus 16-23
```

By default the mongot under test gets the first half of the cores and the load client and mongod
the second half. Choose the sets so that nothing else runs on them, and keep the server and
client sets apart. On CPUs with two kinds of cores, give both sets the same kind.

Each run writes to `results/<timestamp>/`: one JSON file per round, `run.json` with the machine
and the settings, `table.md` and the log. `python3 bench/table.py results/<timestamp>` renders
the table again from the JSON files. Data lives in `work/` (ignored by git) and is removed after
each round.

The script uses the container names `bench-mongod`, `bench-mongot`, `bench-runner` and
`bench-build`, and the ports 28918 (mongod), 28929, 28949 and 28982 (mongot) on 127.0.0.1.

## License

The scripts and the load client in this repository are under the MIT license, see
[`LICENSE`](LICENSE). The images under test have their own licenses.
