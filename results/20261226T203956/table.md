Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [16.4, 15.9, 19.7], decaf [24.8, 21.2, 23.3].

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
