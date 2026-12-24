Machine: 12th Gen Intel(R) Core(TM) i9-12900K, 24 logical CPUs, 31.1 GiB, x86_64, kernel 7.3.8-arch1-1, Docker 29.10.2. Cores: mongot 0-7, load client 8-15, mongod 16-23. db version v9.0.9. Rounds: Java 3, decaf 3, in the order java decaf decaf java java decaf. Highest one-minute load of the machine per round: Java [18.3, 20.0, 16.9], decaf [25.6, 26.2, 25.3].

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
