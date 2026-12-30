# Local measurements

Windows 11 AMD64, Python 3.12.10. Run `python bench.py` to rebuild, extract into a temporary directory and generate short synthetic refund checkpoints without file links. CLI times include process creation and interpreter startup. Warm calls share a connection. No measurements include model latency.

| Notes | DB bytes | Warm search median / max ms (200) | CPU ms per warm search | New process search median / max ms (10) | Harness peak working set bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10 | 16,384 | 0.196 / 0.460 | 0.234 | 120.023 / 168.411 | 26,083,328 |
| 1,000 | 159,744 | 4.882 / 12.260 | 5.234 | 124.524 / 134.752 | 27,049,984 |

Fresh status process median 148.007 ms, maximum 185.855 ms across ten trials. CPU via process_time, elapsed via perf_counter_ns. Peak memory includes the benchmark interpreter and excludes subprocesses. An earlier run on a previous build measured 4.625 ms warm and 123.203 ms CLI at 1,000. Machine load varies. SQLite file sizes exclude temporary journals, snapshots and filesystem overhead.

The package is 6,112 bytes compressed, 13,864 bytes extracted. The 943-byte manifest is roughly 236 tokens by bytes/4. One resume returned 69 bytes (~18 tokens), three hits 207 bytes (~52 tokens). The linked-file README example returned 93 bytes (~24 tokens). Estimates exclude the final newline. Model billing, metadata overhead, total prompt size and savings versus another product were not measured.

The skill exits after each operation. There is no resident server to sample at idle. This says nothing about Antigravity’s own idle usage. The 100 ms warm target passed, but normal one-shot searches exceeded 100 ms.
