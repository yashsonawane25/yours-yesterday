# Release readiness · 0.2.0

**Local preview. Full release sign-off remains open.** This is a fresh implementation. No pre-existing RecallOS code was available to audit or migrate.

## Reproducible evidence

- Run `python -m unittest -v`. Twelve tests passed in three consecutive runs in 13.472, 12.430 and 11.545 seconds. [Requirements matrix](REQUIREMENTS_MATRIX.md) maps coverage and limits. First run during development caught a Windows stderr decoding failure. test_budget now exercises UTF-8 decoding of invalid budget errors.
- Run `python browser_test.py "PATH_TO_CHROME"`. Three consecutive final-package runs passed at 390 and 1280 pixel window widths. Tests exercise all three filters, search, zero matches, reset and horizontal overflow. [Example capture](example.png) uses synthetic records. Snapshot invalidation and escaping are covered separately in test_snapshot.
- Run `python build.py`. A clean temporary folder containing just build.py and the skill produced the same SHA-256 as the distribution and Windows Get-FileHash. The archive contains SKILL.md, scripts/yy.py and scripts/desk.html. Python standard library only. No dashboard libraries, cloud SDK, tracking, service daemon or bundled notes.
- Fresh PowerShell Expand-Archive into .agents/skills followed by demo, save, resume, search, dashboard and forget returned CHANGED for checkout.py in the isolated demo, Saved #1 in the empty real notebook and no remaining checkpoint after deletion. Also tested Python zipfile extraction on Windows. YY_HOME isolated test data.
- [Official Antigravity specification](https://antigravity.google/docs/skills/) checked against workspace path, lowercase name, required description, Markdown instructions, scripts folder and slash-command defaults. The installed Antigravity desktop app in YesterdayDemo with the 0.1.0 build and identical manifest metadata offered yours-yesterday and the correct description after typing /yours. No live prompt submitted. The standalone IDE launch returned an Error window and closed. CLI agy was unavailable.
- [Measurements](BENCHMARKS.md) cover process startup, search latency, memory, CPU, storage and example context. No independent comparative token savings established.

- The optional media renderer uses demo output and the test dashboard. FFprobe reported H.264, 1080 × 1920, 20 seconds. The silent walkthrough uses sample data and an animated command layout.
- Regression tests cover isolated demo data, invalid paths and IDs, unknown deletions, nested manifest lookup and a ten-record smoke run of the benchmark.

### ZIP SHA-256

```text
2b4e95fe76c84472f8e4f3c3b2df623a5b04d187961793abf7a3897ab951bd0a
```

## Remaining release checks

Validate end-to-end model behavior in two chats, including an unrelated prompt, changed evidence and an empty notebook. Measure actual host context consumption. Check standalone IDE and non-Windows installs and removal. The source is offered as an MIT-licensed preview.
