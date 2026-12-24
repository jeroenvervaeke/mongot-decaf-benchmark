Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [20.2, 19.9, 17.3], decaf [26.2, 31.3, 30.2].

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 1.93 (1.9-2.05) | 0.338 (0.334-0.44) | 5.73x |
| RSS 5 s after start, no indexes | MiB | 331 (324-336) | 22.4 (21.6-22.5) | 14.78x |
| initial sync, text documents | docs/s | 90,815 (89,742-93,113) | 192,796 (190,458-195,114) | 2.12x |
| initial sync, 768-dim vectors | docs/s | 5,776 (5,747-5,972) | 6,510 (6,507-6,847) | 1.13x |
| lag at 1000 writes/s, p50 | ms | 1,021 (826-1,021) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,052 (1,045-1,056) | 5.3 (3.23-5.5) | 198x |
| term, 1 client, p50 | ms | 0.249 (0.232-0.25) | 0.088 (0.087-0.088) | 2.83x |
| term, 1 client, p99 | ms | 0.427 (0.412-0.455) | 0.109 (0.109-0.109) | 3.92x |
| term, 1 client, throughput | queries/s | 3,842 (3,789-4,070) | 10,952 (10,922-11,063) | 2.85x |
| term, 8 clients, p50 | ms | 0.444 (0.43-0.446) | 0.14 (0.14-0.14) | 3.17x |
| term, 8 clients, p99 | ms | 1.13 (1.01-1.28) | 0.226 (0.226-0.227) | 5.00x |
| term, 8 clients, throughput | queries/s | 16,118 (16,014-16,149) | 54,129 (54,121-54,271) | 3.36x |
| term, 32 clients, p50 | ms | 1.2 (1.17-1.21) | 0.352 (0.352-0.352) | 3.41x |
| term, 32 clients, p99 | ms | 7.23 (6.61-7.29) | 1.45 (1.44-1.46) | 4.99x |
| term, 32 clients, throughput | queries/s | 19,067 (18,917-20,143) | 74,180 (74,045-74,350) | 3.89x |
| phrase, 1 client, p50 | ms | 0.248 (0.238-0.25) | 0.111 (0.111-0.112) | 2.23x |
| phrase, 1 client, p99 | ms | 1.39 (1.38-1.41) | 0.46 (0.46-0.461) | 3.02x |
| phrase, 1 client, throughput | queries/s | 2,852 (2,845-2,947) | 7,215 (7,197-7,222) | 2.53x |
| phrase, 8 clients, p50 | ms | 0.456 (0.441-0.463) | 0.222 (0.222-0.223) | 2.05x |
| phrase, 8 clients, p99 | ms | 2.39 (2.32-2.4) | 1.29 (1.29-1.29) | 1.85x |
| phrase, 8 clients, throughput | queries/s | 12,530 (12,448-12,936) | 24,939 (24,904-24,957) | 1.99x |
| phrase, 32 clients, p50 | ms | 1.18 (1.16-1.2) | 0.739 (0.738-0.743) | 1.60x |
| phrase, 32 clients, p99 | ms | 14.4 (14.1-14.4) | 6.04 (6.04-6.07) | 2.38x |
| phrase, 32 clients, throughput | queries/s | 13,913 (13,903-14,396) | 27,273 (27,194-27,322) | 1.96x |
| compound, 1 client, p50 | ms | 0.455 (0.436-0.459) | 0.309 (0.3-0.309) | 1.47x |
| compound, 1 client, p99 | ms | 1.08 (1.02-1.08) | 0.675 (0.668-0.675) | 1.60x |
| compound, 1 client, throughput | queries/s | 1,924 (1,912-2,018) | 3,149 (3,142-3,197) | 1.64x |
| compound, 8 clients, p50 | ms | 0.781 (0.759-0.786) | 0.554 (0.554-0.555) | 1.41x |
| compound, 8 clients, p99 | ms | 2 (1.98-2.06) | 1.44 (1.44-1.44) | 1.39x |
| compound, 8 clients, throughput | queries/s | 8,783 (8,731-9,069) | 12,615 (12,613-12,627) | 1.44x |
| compound, 32 clients, p50 | ms | 2.12 (2.03-2.12) | 1.9 (1.9-1.9) | 1.11x |
| compound, 32 clients, p99 | ms | 14.7 (14.6-14.8) | 7.54 (7.54-7.61) | 1.95x |
| compound, 32 clients, throughput | queries/s | 9,786 (9,764-10,192) | 13,552 (13,547-13,559) | 1.38x |
| fuzzy, 1 client, p50 | ms | 6.79 (6.76-6.81) | 3.16 (3.16-3.17) | 2.15x |
| fuzzy, 1 client, p99 | ms | 12.9 (12.8-12.9) | 6.07 (6.04-6.1) | 2.12x |
| fuzzy, 1 client, throughput | queries/s | 152 (152-153) | 323 (322-323) | 2.12x |
| fuzzy, 8 clients, p50 | ms | 10.8 (10.7-10.8) | 6.87 (6.87-6.89) | 1.57x |
| fuzzy, 8 clients, p99 | ms | 22.8 (22.7-23) | 15 (14.9-15) | 1.52x |
| fuzzy, 8 clients, throughput | queries/s | 728 (722-731) | 1,127 (1,127-1,129) | 1.55x |
| fuzzy, 32 clients, p50 | ms | 39.9 (39.3-40.3) | 26 (26-26.1) | 1.54x |
| fuzzy, 32 clients, p99 | ms | 102 (99.9-102) | 62.9 (62.6-63.4) | 1.62x |
| fuzzy, 32 clients, throughput | queries/s | 740 (733-745) | 1,146 (1,144-1,146) | 1.55x |
| wildcard, 1 client, p50 | ms | 0.365 (0.352-0.374) | 0.15 (0.149-0.152) | 2.43x |
| wildcard, 1 client, p99 | ms | 0.49 (0.482-0.497) | 0.192 (0.191-0.194) | 2.55x |
| wildcard, 1 client, throughput | queries/s | 2,927 (2,877-3,071) | 6,503 (6,434-6,557) | 2.22x |
| wildcard, 8 clients, p50 | ms | 0.623 (0.603-0.628) | 0.252 (0.252-0.253) | 2.47x |
| wildcard, 8 clients, p99 | ms | 1.33 (1.29-1.39) | 0.464 (0.461-0.464) | 2.88x |
| wildcard, 8 clients, throughput | queries/s | 12,558 (12,313-12,894) | 29,939 (29,916-29,989) | 2.38x |
| wildcard, 32 clients, p50 | ms | 1.44 (1.42-1.48) | 0.625 (0.624-0.626) | 2.31x |
| wildcard, 32 clients, p99 | ms | 11.2 (10.5-11.4) | 3.58 (3.56-3.6) | 3.12x |
| wildcard, 32 clients, throughput | queries/s | 14,254 (14,132-14,898) | 36,959 (36,937-36,985) | 2.59x |
| facet, 1 client, p50 | ms | 0.383 (0.365-0.383) | 0.201 (0.201-0.204) | 1.91x |
| facet, 1 client, p99 | ms | 7.05 (7.03-7.96) | 3.15 (3.15-3.16) | 2.24x |
| facet, 1 client, throughput | queries/s | 1,474 (1,398-1,524) | 2,894 (2,886-2,912) | 1.96x |
| facet, 8 clients, p50 | ms | 0.742 (0.721-0.743) | 0.346 (0.345-0.346) | 2.14x |
| facet, 8 clients, p99 | ms | 11.7 (11.6-12.9) | 5.19 (5.18-5.21) | 2.25x |
| facet, 8 clients, throughput | queries/s | 6,612 (6,322-6,713) | 13,948 (13,901-13,970) | 2.11x |
| facet, 32 clients, p50 | ms | 2.21 (2.1-2.25) | 1.44 (1.43-1.45) | 1.53x |
| facet, 32 clients, p99 | ms | 41 (40.7-45.6) | 10.3 (10.3-10.4) | 3.97x |
| facet, 32 clients, throughput | queries/s | 7,144 (6,779-7,283) | 14,835 (14,797-14,878) | 2.08x |
| sort, 1 client, p50 | ms | 0.382 (0.364-0.39) | 0.177 (0.177-0.178) | 2.16x |
| sort, 1 client, p99 | ms | 0.661 (0.652-0.691) | 0.276 (0.276-0.276) | 2.39x |
| sort, 1 client, throughput | queries/s | 2,381 (2,314-2,460) | 5,372 (5,349-5,383) | 2.26x |
| sort, 8 clients, p50 | ms | 0.693 (0.679-0.693) | 0.274 (0.273-0.274) | 2.53x |
| sort, 8 clients, p99 | ms | 1.6 (1.59-1.64) | 0.497 (0.494-0.498) | 3.21x |
| sort, 8 clients, throughput | queries/s | 10,466 (10,396-10,549) | 27,372 (27,354-27,428) | 2.62x |
| sort, 32 clients, p50 | ms | 1.73 (1.69-1.76) | 0.696 (0.694-0.697) | 2.49x |
| sort, 32 clients, p99 | ms | 12.9 (12.8-13.1) | 3.92 (3.91-3.93) | 3.30x |
| sort, 32 clients, throughput | queries/s | 11,797 (11,673-12,002) | 32,921 (32,846-32,947) | 2.79x |
| highlight, 1 client, p50 | ms | 0.549 (0.535-0.553) | 0.21 (0.209-0.21) | 2.61x |
| highlight, 1 client, p99 | ms | 0.693 (0.685-0.7) | 0.274 (0.274-0.275) | 2.53x |
| highlight, 1 client, throughput | queries/s | 1,778 (1,763-1,818) | 4,552 (4,535-4,556) | 2.56x |
| highlight, 8 clients, p50 | ms | 0.897 (0.871-0.898) | 0.331 (0.331-0.331) | 2.71x |
| highlight, 8 clients, p99 | ms | 1.9 (1.88-1.99) | 0.523 (0.522-0.523) | 3.64x |
| highlight, 8 clients, throughput | queries/s | 8,051 (7,972-8,267) | 22,431 (22,429-22,466) | 2.79x |
| highlight, 32 clients, p50 | ms | 2.35 (2.33-2.44) | 0.764 (0.761-0.765) | 3.07x |
| highlight, 32 clients, p99 | ms | 14.9 (14.9-15.3) | 4.01 (4-4.02) | 3.72x |
| highlight, 32 clients, throughput | queries/s | 9,046 (9,022-9,300) | 30,265 (30,248-30,351) | 3.35x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.62-1.64) | 1.06 (1.05-1.06) | 1.53x |
| vector-ann, 1 client, p99 | ms | 2.12 (2.12-2.16) | 1.17 (1.16-1.18) | 1.81x |
| vector-ann, 1 client, throughput | queries/s | 615 (613-616) | 937 (936-946) | 1.52x |
| vector-ann, 8 clients, p50 | ms | 8.04 (7.88-8.21) | 4.21 (4.2-4.21) | 1.91x |
| vector-ann, 8 clients, p99 | ms | 16.9 (16.6-17.2) | 7.14 (7.1-7.19) | 2.37x |
| vector-ann, 8 clients, throughput | queries/s | 956 (941-972) | 1,812 (1,811-1,825) | 1.89x |
| vector-ann, 32 clients, p50 | ms | 29.9 (29.1-30) | 16.3 (16.3-16.3) | 1.84x |
| vector-ann, 32 clients, p99 | ms | 53.8 (53.6-55.6) | 37.9 (37.3-38.2) | 1.42x |
| vector-ann, 32 clients, throughput | queries/s | 1,043 (1,043-1,071) | 1,854 (1,854-1,857) | 1.78x |
| vector-exact, 1 client, p50 | ms | 17.1 (17-17.2) | 5.35 (5.29-5.36) | 3.19x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.2-18.4) | 6.9 (6.81-6.93) | 2.65x |
| vector-exact, 1 client, throughput | queries/s | 58.3 (57.7-58.6) | 183 (183-186) | 3.15x |
| vector-exact, 8 clients, p50 | ms | 42.1 (41.3-42.2) | 23.8 (21.8-28.1) | 1.77x |
| vector-exact, 8 clients, p99 | ms | 62.1 (61.9-62.9) | 32.5 (28.1-33.4) | 1.91x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-189) | 339 (307-342) | 1.82x |
| vector-exact, 32 clients, p50 | ms | 167 (167-168) | 77.3 (76.9-77.8) | 2.16x |
| vector-exact, 32 clients, p99 | ms | 224 (223-232) | 98.1 (97.1-107) | 2.28x |
| vector-exact, 32 clients, throughput | queries/s | 192 (190-193) | 441 (429-441) | 2.29x |
| peak RSS over the run | MiB | 3,288 (2,333-3,336) | 1,941 (1,925-1,975) | 1.69x |
| RSS at the end | MiB | 2,120 (1,745-2,133) | 872 (870-884) | 2.43x |
| Java heap used at the end | MiB | 236 (121-456) | n/a | n/a |
| disk at the end | MiB | 543 (519-549) | 469 (468-469) | 1.16x |
| restart with built indexes, to healthy | s | 2.83 (2.8-2.86) | 0.709 (0.706-0.712) | 4.00x |
| restart with built indexes, to first query | s | 3.24 (3.08-3.38) | 0.709 (0.707-0.713) | 4.56x |
| RSS after the restart | MiB | 658 (520-691) | 360 (359-363) | 1.83x |

Query errors: none. Incomplete rounds: none.
