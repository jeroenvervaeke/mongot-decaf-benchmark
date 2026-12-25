Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [17.9, 17.4, 19.2], decaf [28.1, 27.3, 23.2].

| measure | unit | Java median (min-max) | decaf median (min-max) | decaf better by |
|---|---|---|---|---|
| container image size (uncompressed) | MB | 560 (560-560) | 169 (169-169) | 3.31x |
| start, empty data directory, to healthy | s | 2.08 (1.94-2.17) | 0.436 (0.306-1.03) | 4.76x |
| RSS 5 s after start, no indexes | MiB | 342 (331-344) | 23.1 (22.1-23.4) | 14.79x |
| initial sync, text documents | docs/s | 91,131 (90,436-91,371) | 191,928 (191,438-195,111) | 2.11x |
| initial sync, 768-dim vectors | docs/s | 5,880 (5,820-5,896) | 6,969 (6,560-6,974) | 1.19x |
| lag at 1000 writes/s, p50 | ms | 1,011 (872-1,011) | < 1 (< 1-2.73) | - |
| lag at 1000 writes/s, max of 50 | ms | 1,052 (1,049-1,053) | 5.26 (5.19-5.35) | 200x |
| term, 1 client, p50 | ms | 0.245 (0.236-0.253) | 0.082 (0.082-0.082) | 2.99x |
| term, 1 client, p99 | ms | 0.429 (0.422-0.459) | 0.104 (0.103-0.104) | 4.12x |
| term, 1 client, throughput | queries/s | 3,908 (3,740-3,990) | 11,792 (11,702-11,811) | 3.02x |
| term, 8 clients, p50 | ms | 0.446 (0.426-0.45) | 0.129 (0.129-0.13) | 3.46x |
| term, 8 clients, p99 | ms | 1.08 (1.08-1.13) | 0.213 (0.212-0.215) | 5.08x |
| term, 8 clients, throughput | queries/s | 16,104 (15,912-16,597) | 58,376 (58,092-58,439) | 3.62x |
| term, 32 clients, p50 | ms | 1.21 (1.17-1.22) | 0.328 (0.328-0.329) | 3.69x |
| term, 32 clients, p99 | ms | 7.51 (6.56-7.56) | 1.19 (1.18-1.21) | 6.29x |
| term, 32 clients, throughput | queries/s | 18,882 (18,742-20,123) | 81,994 (81,994-82,282) | 4.34x |
| phrase, 1 client, p50 | ms | 0.252 (0.239-0.256) | 0.104 (0.102-0.104) | 2.42x |
| phrase, 1 client, p99 | ms | 1.42 (1.41-1.42) | 0.453 (0.451-0.453) | 3.13x |
| phrase, 1 client, throughput | queries/s | 2,826 (2,792-2,922) | 7,612 (7,608-7,719) | 2.69x |
| phrase, 8 clients, p50 | ms | 0.463 (0.449-0.48) | 0.2 (0.199-0.2) | 2.31x |
| phrase, 8 clients, p99 | ms | 2.44 (2.43-2.49) | 1.26 (1.26-1.26) | 1.94x |
| phrase, 8 clients, throughput | queries/s | 12,359 (12,102-12,612) | 26,962 (26,920-27,045) | 2.18x |
| phrase, 32 clients, p50 | ms | 1.21 (1.16-1.21) | 0.657 (0.655-0.658) | 1.84x |
| phrase, 32 clients, p99 | ms | 14.7 (14.5-14.8) | 5.9 (5.88-5.93) | 2.50x |
| phrase, 32 clients, throughput | queries/s | 13,649 (13,569-14,191) | 29,582 (29,460-29,593) | 2.17x |
| compound, 1 client, p50 | ms | 0.455 (0.434-0.46) | 0.248 (0.248-0.252) | 1.83x |
| compound, 1 client, p99 | ms | 1.09 (1.07-1.1) | 0.329 (0.328-0.334) | 3.30x |
| compound, 1 client, throughput | queries/s | 1,922 (1,904-2,019) | 3,949 (3,884-3,951) | 2.05x |
| compound, 8 clients, p50 | ms | 0.784 (0.759-0.801) | 0.447 (0.447-0.448) | 1.75x |
| compound, 8 clients, p99 | ms | 2 (1.99-2.05) | 0.84 (0.839-0.848) | 2.39x |
| compound, 8 clients, throughput | queries/s | 8,735 (8,583-9,015) | 16,711 (16,704-16,723) | 1.91x |
| compound, 32 clients, p50 | ms | 2.16 (2.04-2.16) | 1.34 (1.34-1.35) | 1.61x |
| compound, 32 clients, p99 | ms | 14.7 (14.4-15.1) | 5.83 (5.79-5.84) | 2.52x |
| compound, 32 clients, throughput | queries/s | 9,672 (9,538-10,080) | 18,529 (18,502-18,531) | 1.92x |
| fuzzy, 1 client, p50 | ms | 6.89 (6.78-6.94) | 3.11 (3.08-3.13) | 2.22x |
| fuzzy, 1 client, p99 | ms | 13 (12.9-13) | 6.14 (6.13-6.17) | 2.11x |
| fuzzy, 1 client, throughput | queries/s | 150 (148-152) | 327 (323-330) | 2.19x |
| fuzzy, 8 clients, p50 | ms | 10.9 (10.7-11) | 6.74 (6.73-6.75) | 1.62x |
| fuzzy, 8 clients, p99 | ms | 23 (22.9-23.1) | 15.2 (15.2-15.3) | 1.51x |
| fuzzy, 8 clients, throughput | queries/s | 718 (713-729) | 1,142 (1,141-1,144) | 1.59x |
| fuzzy, 32 clients, p50 | ms | 40.4 (39.6-40.7) | 25.5 (25.4-25.6) | 1.58x |
| fuzzy, 32 clients, p99 | ms | 102 (101-103) | 63.5 (62.2-63.8) | 1.61x |
| fuzzy, 32 clients, throughput | queries/s | 730 (724-743) | 1,163 (1,162-1,164) | 1.59x |
| wildcard, 1 client, p50 | ms | 0.369 (0.348-0.371) | 0.148 (0.148-0.149) | 2.49x |
| wildcard, 1 client, p99 | ms | 0.488 (0.469-0.492) | 0.191 (0.191-0.192) | 2.55x |
| wildcard, 1 client, throughput | queries/s | 2,898 (2,897-3,061) | 6,619 (6,595-6,639) | 2.28x |
| wildcard, 8 clients, p50 | ms | 0.63 (0.593-0.64) | 0.24 (0.24-0.241) | 2.62x |
| wildcard, 8 clients, p99 | ms | 1.37 (1.31-1.41) | 0.446 (0.444-0.446) | 3.07x |
| wildcard, 8 clients, throughput | queries/s | 12,438 (12,137-12,885) | 31,478 (31,417-31,534) | 2.53x |
| wildcard, 32 clients, p50 | ms | 1.45 (1.43-1.5) | 0.594 (0.592-0.595) | 2.43x |
| wildcard, 32 clients, p99 | ms | 11.4 (10.2-11.5) | 3.35 (3.34-3.37) | 3.39x |
| wildcard, 32 clients, throughput | queries/s | 14,112 (13,848-14,991) | 39,370 (39,292-39,386) | 2.79x |
| facet, 1 client, p50 | ms | 0.388 (0.366-0.394) | 0.201 (0.197-0.201) | 1.93x |
| facet, 1 client, p99 | ms | 6.56 (6.54-7.13) | 3.11 (3.1-3.12) | 2.11x |
| facet, 1 client, throughput | queries/s | 1,498 (1,454-1,535) | 2,920 (2,917-2,970) | 1.95x |
| facet, 8 clients, p50 | ms | 0.74 (0.699-0.766) | 0.338 (0.338-0.339) | 2.19x |
| facet, 8 clients, p99 | ms | 11.2 (10.8-11.9) | 5.15 (5.14-5.15) | 2.18x |
| facet, 8 clients, throughput | queries/s | 6,779 (6,421-6,933) | 14,186 (14,178-14,187) | 2.09x |
| facet, 32 clients, p50 | ms | 2.15 (2.06-2.26) | 1.4 (1.39-1.4) | 1.54x |
| facet, 32 clients, p99 | ms | 39.5 (38.1-42) | 10.3 (10.3-10.3) | 3.84x |
| facet, 32 clients, throughput | queries/s | 7,320 (6,954-7,439) | 15,139 (15,117-15,158) | 2.07x |
| sort, 1 client, p50 | ms | 0.395 (0.369-0.396) | 0.176 (0.176-0.177) | 2.24x |
| sort, 1 client, p99 | ms | 0.671 (0.631-0.687) | 0.273 (0.271-0.273) | 2.46x |
| sort, 1 client, throughput | queries/s | 2,308 (2,286-2,467) | 5,388 (5,385-5,400) | 2.33x |
| sort, 8 clients, p50 | ms | 0.707 (0.67-0.721) | 0.267 (0.266-0.268) | 2.65x |
| sort, 8 clients, p99 | ms | 1.61 (1.55-1.68) | 0.484 (0.484-0.485) | 3.33x |
| sort, 8 clients, throughput | queries/s | 10,264 (10,080-10,843) | 27,947 (27,916-28,099) | 2.72x |
| sort, 32 clients, p50 | ms | 1.77 (1.68-1.81) | 0.673 (0.671-0.675) | 2.63x |
| sort, 32 clients, p99 | ms | 13.1 (12.7-13.4) | 3.81 (3.78-3.82) | 3.44x |
| sort, 32 clients, throughput | queries/s | 11,511 (11,368-12,236) | 34,003 (33,985-34,096) | 2.95x |
| highlight, 1 client, p50 | ms | 0.555 (0.524-0.568) | 0.202 (0.2-0.203) | 2.75x |
| highlight, 1 client, p99 | ms | 0.7 (0.668-0.745) | 0.267 (0.265-0.269) | 2.62x |
| highlight, 1 client, throughput | queries/s | 1,757 (1,714-1,856) | 4,698 (4,683-4,753) | 2.67x |
| highlight, 8 clients, p50 | ms | 0.911 (0.864-0.918) | 0.321 (0.32-0.322) | 2.84x |
| highlight, 8 clients, p99 | ms | 1.89 (1.87-1.91) | 0.508 (0.506-0.51) | 3.72x |
| highlight, 8 clients, throughput | queries/s | 7,991 (7,887-8,318) | 23,126 (23,009-23,138) | 2.89x |
| highlight, 32 clients, p50 | ms | 2.42 (2.32-2.47) | 0.734 (0.731-0.739) | 3.30x |
| highlight, 32 clients, p99 | ms | 15.2 (14.7-15.5) | 3.9 (3.87-3.9) | 3.90x |
| highlight, 32 clients, throughput | queries/s | 8,900 (8,783-9,386) | 31,475 (31,379-31,593) | 3.54x |
| vector-ann, 1 client, p50 | ms | 1.62 (1.55-1.63) | 1.09 (1.09-1.09) | 1.49x |
| vector-ann, 1 client, p99 | ms | 2.18 (2.12-2.24) | 1.21 (1.19-1.22) | 1.80x |
| vector-ann, 1 client, throughput | queries/s | 615 (612-633) | 910 (910-912) | 1.48x |
| vector-ann, 8 clients, p50 | ms | 7.93 (7.75-8.02) | 4.21 (4.2-4.21) | 1.88x |
| vector-ann, 8 clients, p99 | ms | 17.1 (16.3-17.2) | 7.22 (7.19-7.3) | 2.37x |
| vector-ann, 8 clients, throughput | queries/s | 961 (957-987) | 1,812 (1,808-1,813) | 1.89x |
| vector-ann, 32 clients, p50 | ms | 29.9 (28.6-29.9) | 16.3 (16.3-16.3) | 1.83x |
| vector-ann, 32 clients, p99 | ms | 55.3 (54.9-55.7) | 37.6 (37.4-37.9) | 1.47x |
| vector-ann, 32 clients, throughput | queries/s | 1,044 (1,041-1,080) | 1,855 (1,854-1,858) | 1.78x |
| vector-exact, 1 client, p50 | ms | 17 (16.8-17.3) | 5.36 (5.3-5.44) | 3.17x |
| vector-exact, 1 client, p99 | ms | 18.2 (17.9-18.5) | 6.92 (6.85-6.98) | 2.63x |
| vector-exact, 1 client, throughput | queries/s | 58.7 (57.5-59.1) | 183 (180-185) | 3.12x |
| vector-exact, 8 clients, p50 | ms | 42 (42-42.2) | 23 (22.9-25.9) | 1.83x |
| vector-exact, 8 clients, p99 | ms | 63.7 (61.7-64.4) | 33.5 (32.3-33.8) | 1.90x |
| vector-exact, 8 clients, throughput | queries/s | 187 (186-187) | 329 (320-330) | 1.76x |
| vector-exact, 32 clients, p50 | ms | 169 (169-169) | 76 (75.3-76.1) | 2.23x |
| vector-exact, 32 clients, p99 | ms | 225 (215-239) | 96.5 (95.7-97.5) | 2.34x |
| vector-exact, 32 clients, throughput | queries/s | 190 (189-190) | 446 (444-449) | 2.35x |
| peak RSS over the run | MiB | 2,546 (2,257-2,677) | 1,859 (1,836-1,950) | 1.37x |
| RSS at the end | MiB | 2,068 (1,800-2,135) | 884 (880-887) | 2.34x |
| Java heap used at the end | MiB | 458 (141-618) | n/a | n/a |
| disk at the end | MiB | 535 (490-555) | 469 (469-469) | 1.14x |
| restart with built indexes, to healthy | s | 2.83 (2.79-2.86) | 0.748 (0.731-0.821) | 3.78x |
| restart with built indexes, to first query | s | 3.32 (3.16-3.47) | 0.749 (0.731-0.822) | 4.43x |
| RSS after the restart | MiB | 607 (604-807) | 365 (364-369) | 1.66x |

Query errors: none. Incomplete rounds: none.
