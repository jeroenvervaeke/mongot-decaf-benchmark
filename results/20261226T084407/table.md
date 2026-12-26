Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [17.7, 20.2, 20.6], decaf [23.3, 32.2, 26.0].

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
