# Local measurements

The table below records 0.2.1 after rendering. Under heavy concurrent video rendering the 0.2.1 build measured 13.827 ms warm median and 570.890 ms process median for 1,000 short notes. This loaded run is not directly comparable with the baseline.

Windows 11 AMD64, Python 3.12.10. Run `python bench.py` to rebuild, extract into a temporary directory and generate short synthetic refund checkpoints without file links. CLI times include process creation and interpreter startup. Warm calls share a connection. No measurements include model latency.

| Notes | DB bytes | Warm search median / max ms (200) | CPU ms per warm search | New process search median / max ms (10) | Harness peak working set bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10 | 16,384 | 0.275 / 0.882 | 0.312 | 179.852 / 803.231 | 26,255,360 |
| 1,000 | 159,744 | 10.886 / 19.334 | 8.828 | 156.938 / 179.639 | 27,172,864 |

Fresh status process median 175.905 ms, maximum 196.065 ms across ten trials. CPU via process_time, elapsed via perf_counter_ns. Peak memory includes the benchmark interpreter and excludes subprocesses. An earlier run on a previous build measured 4.625 ms warm and 123.203 ms CLI at 1,000. Machine load varies. SQLite file sizes exclude temporary journals, snapshots and filesystem overhead.

The package is 6,260 bytes compressed, 14,348 bytes extracted. The 943-byte manifest is roughly 236 tokens by bytes/4. One resume returned 69 bytes (~18 tokens), three hits 207 bytes (~52 tokens). A linked-file example using checkout.py returned 83 bytes (~21 tokens). Estimates exclude the final newline. Model billing, metadata overhead, total prompt size and savings versus another product were not measured.

The skill exits after each operation. There is no resident server to sample at idle. This says nothing about Antigravity’s own idle usage. The 100 ms warm median target passed, but normal one-shot searches exceeded 100 ms.
