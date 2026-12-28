Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [17.5, 17.8, 20.5], decaf [23.1, 26.0, 24.4].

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
