# Requirements and checks

Scope follows the conversation and fresh-start approval. No previous implementation or standalone requirements file was available.

| Requirement | Implementation and evidence | Status |
| --- | --- | --- |
| Phase 0 and human name | PHASE_ZERO.md, Yours, Yesterday | Research complete at documented depth |
| Fresh install, clean build, lightweight ZIP | build.py, test_bundle and PowerShell demo | Passed on Windows |
| Persistence and recovery | SQLite, test_resume, test_corrupt_database | Context recovery passed. No file rollback or database repair |
| Token efficiency | test_budget, test_search_skips_large_hits_but_resume_keeps_latest, test_retention_and_budget and BENCHMARKS.md | Output bounded. Actual host tokens unknown |
| Relevant recall and deduplication | test_rank and test_resume | Keyword matching and exact duplicates only |
| Freshness | test_evidence checks changed, unchanged, missing, outside-root and absolute paths | Passed |
| Discovery and selection | test_scope exercises nested Go in Node, nested Git and two same-name roots | Manifest selection only. No service orchestration |
| Storage management | test_retention_and_budget and test_snapshot | 1,000-record ceiling and explicit forget |
| Dashboard | test_snapshot and browser_test.py | Offline search and filters passed. No live telemetry |
| Genuine activity | Inspect desk.html and dashboard() | Saved records only. Cannot attest who wrote the text |
| Agent integration | Workspace discovery in desktop app, SKILL.md and CLI tests | Partial. Live model invocation untested |
| Agent portability | CLI accessible to tools with local Python | Other agent integrations untested |
| Documentation and diagnostics | README example, status, UTF-8 errors | Windows tested. Uninstall documented only |
| CPU, RAM, storage and latency | bench.py | Local harness measured |
| Popularity | Outside the test suite | No star projection |

Automatic transcript capture, background consolidation, cloud synchronization, cross-machine recall, advanced dashboard settings and live service controls are outside this preview. No claim of feature parity with other memory projects.
