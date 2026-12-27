Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [17.8, 17.9, 16.3], decaf [20.4, 22.5, 24.7].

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
