Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [18.5, 18.5, 20.5], decaf [23.9, 29.7, 21.5].

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 2.01 (1.91-2.05) | 0.357 (0.318-0.392) | 5.62x |
| RSS 5 s after start, no indexes | MiB | 349 (335-352) | 22.7 (22.3-22.7) | 15.37x |
| initial sync, text documents | docs/s | 91,932 (91,338-92,893) | 195,231 (193,075-197,344) | 2.12x |
| initial sync, 768-dim vectors | docs/s | 5,899 (5,776-5,921) | 6,461 (6,424-6,955) | 1.10x |
| lag at 1000 writes/s, p50 | ms | 1,016 (991-1,020) | < 1 (every round) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,087 (1,034-1,089) | 5.44 (5.43-5.68) | 200x |
| term, 1 client, p50 | ms | 0.234 (0.23-0.247) | 0.083 (0.081-0.083) | 2.82x |
| term, 1 client, p99 | ms | 0.428 (0.424-0.444) | 0.105 (0.104-0.105) | 4.08x |
| term, 1 client, throughput | queries/s | 4,031 (3,831-4,097) | 11,638 (11,583-11,881) | 2.89x |
| term, 8 clients, p50 | ms | 0.423 (0.42-0.44) | 0.129 (0.129-0.13) | 3.28x |
| term, 8 clients, p99 | ms | 1.04 (1.02-1.08) | 0.214 (0.212-0.216) | 4.86x |
| term, 8 clients, throughput | queries/s | 17,052 (16,300-17,064) | 58,276 (58,134-58,636) | 3.42x |
| term, 32 clients, p50 | ms | 1.19 (1.17-1.2) | 0.328 (0.328-0.329) | 3.62x |
| term, 32 clients, p99 | ms | 6.59 (6.35-7.4) | 1.2 (1.19-1.21) | 5.47x |
| term, 32 clients, throughput | queries/s | 19,971 (19,145-20,056) | 82,087 (81,796-82,105) | 4.11x |
| phrase, 1 client, p50 | ms | 0.241 (0.24-0.246) | 0.104 (0.104-0.105) | 2.32x |
| phrase, 1 client, p99 | ms | 1.36 (1.36-1.42) | 0.448 (0.445-0.449) | 3.03x |
| phrase, 1 client, throughput | queries/s | 2,947 (2,866-2,952) | 7,636 (7,554-7,648) | 2.59x |
| phrase, 8 clients, p50 | ms | 0.449 (0.444-0.459) | 0.202 (0.202-0.202) | 2.22x |
| phrase, 8 clients, p99 | ms | 2.32 (2.31-2.42) | 1.25 (1.24-1.25) | 1.86x |
| phrase, 8 clients, throughput | queries/s | 12,772 (12,480-12,898) | 26,840 (26,831-26,910) | 2.10x |
| phrase, 32 clients, p50 | ms | 1.17 (1.16-1.2) | 0.663 (0.662-0.664) | 1.77x |
| phrase, 32 clients, p99 | ms | 14.2 (14.1-14.7) | 5.87 (5.85-5.87) | 2.42x |
| phrase, 32 clients, throughput | queries/s | 14,396 (13,891-14,422) | 29,479 (29,409-29,502) | 2.05x |
| compound, 1 client, p50 | ms | 0.436 (0.435-0.445) | 0.252 (0.252-0.253) | 1.73x |
| compound, 1 client, p99 | ms | 1.07 (1.06-1.08) | 0.333 (0.333-0.334) | 3.22x |
| compound, 1 client, throughput | queries/s | 2,017 (1,967-2,027) | 3,875 (3,874-3,888) | 1.92x |
| compound, 8 clients, p50 | ms | 0.752 (0.749-0.779) | 0.448 (0.447-0.451) | 1.68x |
| compound, 8 clients, p99 | ms | 1.95 (1.91-2.03) | 0.845 (0.844-0.847) | 2.31x |
| compound, 8 clients, throughput | queries/s | 9,103 (8,786-9,179) | 16,681 (16,604-16,706) | 1.83x |
| compound, 32 clients, p50 | ms | 2.06 (2.02-2.13) | 1.35 (1.35-1.35) | 1.53x |
| compound, 32 clients, p99 | ms | 14.5 (14.3-14.8) | 5.81 (5.81-5.84) | 2.49x |
| compound, 32 clients, throughput | queries/s | 10,140 (9,785-10,221) | 18,446 (18,426-18,450) | 1.82x |
| fuzzy, 1 client, p50 | ms | 6.81 (6.71-6.83) | 0.745 (0.744-0.746) | 9.14x |
| fuzzy, 1 client, p99 | ms | 12.9 (12.6-13) | 1.21 (1.21-1.21) | 10.65x |
| fuzzy, 1 client, throughput | queries/s | 152 (151-154) | 1,246 (1,243-1,248) | 8.22x |
| fuzzy, 8 clients, p50 | ms | 10.8 (10.7-10.9) | 2.7 (2.69-2.7) | 4.02x |
| fuzzy, 8 clients, p99 | ms | 22.6 (22.3-23.3) | 7.98 (7.93-8.05) | 2.83x |
| fuzzy, 8 clients, throughput | queries/s | 725 (719-737) | 2,560 (2,553-2,564) | 3.53x |
| fuzzy, 32 clients, p50 | ms | 40 (39.4-40.2) | 9.88 (9.83-9.91) | 4.05x |
| fuzzy, 32 clients, p99 | ms | 101 (99.4-102) | 30.1 (29.6-30.4) | 3.35x |
| fuzzy, 32 clients, throughput | queries/s | 738 (736-747) | 2,871 (2,870-2,875) | 3.89x |
| wildcard, 1 client, p50 | ms | 0.359 (0.349-0.359) | 0.149 (0.149-0.149) | 2.41x |
| wildcard, 1 client, p99 | ms | 0.478 (0.474-0.481) | 0.191 (0.19-0.191) | 2.50x |
| wildcard, 1 client, throughput | queries/s | 3,020 (2,994-3,075) | 6,593 (6,581-6,613) | 2.18x |
| wildcard, 8 clients, p50 | ms | 0.61 (0.6-0.617) | 0.241 (0.24-0.241) | 2.53x |
| wildcard, 8 clients, p99 | ms | 1.36 (1.3-1.43) | 0.446 (0.445-0.447) | 3.04x |
| wildcard, 8 clients, throughput | queries/s | 12,833 (12,396-12,888) | 31,419 (31,393-31,451) | 2.45x |
| wildcard, 32 clients, p50 | ms | 1.44 (1.41-1.49) | 0.593 (0.593-0.595) | 2.44x |
| wildcard, 32 clients, p99 | ms | 10.8 (10.3-11) | 3.36 (3.35-3.38) | 3.20x |
| wildcard, 32 clients, throughput | queries/s | 14,757 (14,320-14,876) | 39,246 (39,237-39,395) | 2.66x |
| facet, 1 client, p50 | ms | 0.37 (0.365-0.384) | 0.201 (0.198-0.201) | 1.84x |
| facet, 1 client, p99 | ms | 6.88 (6.54-7.82) | 3.05 (3.05-3.05) | 2.26x |
| facet, 1 client, throughput | queries/s | 1,521 (1,411-1,560) | 2,946 (2,937-2,990) | 1.94x |
| facet, 8 clients, p50 | ms | 0.702 (0.695-0.736) | 0.338 (0.338-0.339) | 2.08x |
| facet, 8 clients, p99 | ms | 11.4 (11.1-12.6) | 5.07 (5.06-5.07) | 2.25x |
| facet, 8 clients, throughput | queries/s | 6,919 (6,436-6,960) | 14,289 (14,238-14,299) | 2.07x |
| facet, 32 clients, p50 | ms | 2.04 (2.03-2.2) | 1.39 (1.39-1.39) | 1.47x |
| facet, 32 clients, p99 | ms | 40.2 (39.5-44) | 10.1 (10-10.1) | 3.98x |
| facet, 32 clients, throughput | queries/s | 7,436 (6,928-7,489) | 15,243 (15,226-15,249) | 2.05x |
| sort, 1 client, p50 | ms | 0.376 (0.37-0.382) | 0.172 (0.172-0.173) | 2.19x |
| sort, 1 client, p99 | ms | 0.645 (0.64-0.652) | 0.265 (0.265-0.266) | 2.43x |
| sort, 1 client, throughput | queries/s | 2,421 (2,386-2,447) | 5,531 (5,505-5,538) | 2.28x |
| sort, 8 clients, p50 | ms | 0.684 (0.673-0.687) | 0.26 (0.259-0.26) | 2.63x |
| sort, 8 clients, p99 | ms | 1.58 (1.55-1.64) | 0.471 (0.47-0.472) | 3.35x |
| sort, 8 clients, throughput | queries/s | 10,605 (10,505-10,733) | 28,762 (28,746-28,778) | 2.71x |
| sort, 32 clients, p50 | ms | 1.72 (1.7-1.73) | 0.653 (0.649-0.655) | 2.64x |
| sort, 32 clients, p99 | ms | 12.7 (12.7-12.7) | 3.75 (3.72-3.77) | 3.37x |
| sort, 32 clients, throughput | queries/s | 11,944 (11,932-12,068) | 34,982 (34,966-35,089) | 2.93x |
| highlight, 1 client, p50 | ms | 0.534 (0.52-0.546) | 0.203 (0.2-0.203) | 2.63x |
| highlight, 1 client, p99 | ms | 0.719 (0.676-0.787) | 0.268 (0.267-0.269) | 2.68x |
| highlight, 1 client, throughput | queries/s | 1,817 (1,783-1,870) | 4,695 (4,688-4,761) | 2.58x |
| highlight, 8 clients, p50 | ms | 0.868 (0.856-0.895) | 0.32 (0.32-0.32) | 2.71x |
| highlight, 8 clients, p99 | ms | 1.88 (1.81-1.89) | 0.506 (0.505-0.507) | 3.72x |
| highlight, 8 clients, throughput | queries/s | 8,286 (8,053-8,438) | 23,175 (23,168-23,194) | 2.80x |
| highlight, 32 clients, p50 | ms | 2.33 (2.27-2.39) | 0.733 (0.73-0.735) | 3.18x |
| highlight, 32 clients, p99 | ms | 14.8 (14.8-15.2) | 3.88 (3.86-3.9) | 3.82x |
| highlight, 32 clients, throughput | queries/s | 9,338 (9,025-9,452) | 31,564 (31,502-31,667) | 3.38x |
| vector-ann, 1 client, p50 | ms | 1.63 (1.62-1.63) | 1.03 (1.03-1.05) | 1.59x |
| vector-ann, 1 client, p99 | ms | 2.14 (2.13-2.16) | 1.16 (1.15-1.17) | 1.84x |
| vector-ann, 1 client, throughput | queries/s | 611 (609-614) | 966 (947-967) | 1.58x |
| vector-ann, 8 clients, p50 | ms | 8.25 (8.11-8.34) | 4.2 (4.19-4.22) | 1.97x |
| vector-ann, 8 clients, p99 | ms | 17.2 (16.8-17.3) | 7.14 (7.1-7.19) | 2.41x |
| vector-ann, 8 clients, throughput | queries/s | 930 (925-949) | 1,820 (1,806-1,821) | 1.96x |
| vector-ann, 32 clients, p50 | ms | 30.8 (29.9-31.3) | 16.3 (16.1-16.3) | 1.89x |
| vector-ann, 32 clients, p99 | ms | 56.4 (54.8-59.1) | 37.9 (37.7-38.2) | 1.49x |
| vector-ann, 32 clients, throughput | queries/s | 1,005 (1,002-1,042) | 1,856 (1,854-1,864) | 1.85x |
| vector-exact, 1 client, p50 | ms | 17.1 (17.1-17.2) | 5.31 (5.3-5.35) | 3.22x |
| vector-exact, 1 client, p99 | ms | 18.3 (18.3-18.4) | 6.89 (6.85-6.92) | 2.66x |
| vector-exact, 1 client, throughput | queries/s | 58.3 (58-58.3) | 185 (183-185) | 3.17x |
| vector-exact, 8 clients, p50 | ms | 41.6 (41.5-42) | 29 (25.9-29.7) | 1.43x |
| vector-exact, 8 clients, p99 | ms | 63.2 (62.2-63.3) | 33.6 (30.9-33.9) | 1.88x |
| vector-exact, 8 clients, throughput | queries/s | 188 (187-189) | 305 (302-322) | 1.62x |
| vector-exact, 32 clients, p50 | ms | 170 (169-171) | 76.8 (76.3-76.8) | 2.21x |
| vector-exact, 32 clients, p99 | ms | 228 (222-234) | 95.1 (94.9-99.7) | 2.39x |
| vector-exact, 32 clients, throughput | queries/s | 189 (189-189) | 443 (441-444) | 2.34x |
| peak RSS over the run | MiB | 3,186 (2,793-3,841) | 1,521 (1,509-1,528) | 2.09x |
| RSS at the end | MiB | 2,129 (2,057-2,194) | 884 (870-885) | 2.41x |
| Java heap used at the end | MiB | 577 (146-592) | n/a | n/a |
| disk at the end | MiB | 554 (498-555) | 469 (469-469) | 1.18x |
| restart with built indexes, to healthy | s | 2.78 (2.76-2.79) | 0.743 (0.735-0.744) | 3.74x |
| restart with built indexes, to first query | s | 3.03 (2.94-3.32) | 0.744 (0.736-0.745) | 4.07x |
| RSS after the restart | MiB | 585 (554-727) | 362 (361-367) | 1.62x |

Query errors: none. Incomplete rounds: none.
