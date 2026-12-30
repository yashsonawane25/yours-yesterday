<div align="center">

# Yours, Yesterday

**A note to your next coding session that knows when the code has changed.**

[Install](#install-in-antigravity) · [Try the demo](#try-the-demo) · [Commands](#command-reference) · [Benchmarks](BENCHMARKS.md) · [Release checks](RELEASE_READINESS.md)

[![Animated walkthrough of saving a checkpoint, changing checkout.py, and resuming with a warning](media/handoff.gif)](media/handoff.mp4)

[**Watch the 24-second demo with sound**](media/handoff.mp4) · [**Download the skill ZIP**](https://raw.githubusercontent.com/yashsonawane25/yours-yesterday/main/dist/yours-yesterday.zip)

*Python 3.10+ · SQLite · No pip install · No background server* · [MIT](LICENSE)

</div>

## Why save a handoff?

On Friday you changed how checkout handles refunds. On Monday you start a new chat. The last thing you need is an agent confidently following Friday’s plan after somebody edited the code.

Yours, Yesterday saves a decision, a next step and an optional file fingerprint. When you return, it compares the file with the saved fingerprint. Here’s an example of what the agent can retrieve.

```text
#1 2026-12-30 · Refunds use cents
Next: Test split payments
CHANGED · checkout.py
```

**CHANGED** means the bytes differ. **unchanged** means the bytes still match. **unavailable** means the file could not be checked. Recheck the relevant code before acting. Recovery restores context only. It never rewrites your project.

## Install in Antigravity

Use a workspace install for each project. Open a terminal in the **root of the project you want to remember**. These commands download the three-file package, leave existing installations alone and run an isolated smoke test.

### Windows · PowerShell

```powershell
python --version
if (Test-Path .agents/skills/yours-yesterday) { throw 'Already installed. See Updating below.' }
$zip = Join-Path $env:TEMP ("yy-" + [guid]::NewGuid() + ".zip")
Invoke-WebRequest 'https://raw.githubusercontent.com/yashsonawane25/yours-yesterday/main/dist/yours-yesterday.zip' -OutFile $zip
Expand-Archive -LiteralPath $zip -DestinationPath .agents/skills
$yy = '.agents/skills/yours-yesterday/scripts/yy.py'
python $yy demo
```

If Windows uses the Python launcher, use `py -3` in place of `python`. Your agent needs a Python interpreter on its PATH too.

### macOS and Linux · Terminal

```bash
python3 --version
(
  set -e
  test ! -e .agents/skills/yours-yesterday || { echo "Already installed. See Updating below."; exit 1; }
  zip=$(mktemp)
  curl -fLsS https://raw.githubusercontent.com/yashsonawane25/yours-yesterday/main/dist/yours-yesterday.zip -o "$zip"
  python3 -m zipfile -e "$zip" .agents/skills
)
yy=.agents/skills/yours-yesterday/scripts/yy.py
python3 "$yy" demo
```

### Manual or offline installation

1. Download [the ZIP](dist/yours-yesterday.zip) and [checksum](dist/yours-yesterday.zip.sha256), or run `python build.py` from a clone of this repository.
2. Check SHA-256 with `Get-FileHash .\yours-yesterday.zip` or `shasum -a 256 yours-yesterday.zip` and compare with the checksum.
3. Extract the ZIP into `.agents/skills/` in your project. Avoid an extra nested folder. The installed layout should be

```text
your-project/
└── .agents/skills/yours-yesterday/
    ├── SKILL.md
    └── scripts/
        ├── yy.py
        └── desk.html
```

4. Open or reload the project in Antigravity. In a new chat type `/yours-yesterday` and select the skill. The [official skill guide](https://antigravity.google/docs/skills/) explains discovery and workspace scope.

## Try the demo

Run `python .agents/skills/yours-yesterday/scripts/yy.py demo` from the project root. It saves a sample checkpoint in a temporary directory, edits a disposable file, reopens the notebook and prints **CHANGED · checkout.py**. Your actual notes and code are untouched. The video above illustrates this example using the Brag workflow with a sample decision and excerpts of actual CLI output. The chat prompts are examples.

### Your first two chats

**Chat one** — Select `/yours-yesterday` and enter

> Save a handoff. We chose integer cents for refunds. Next, test split payments. Link checkout.py.

Use a real relative path from your project in place of `checkout.py`, or omit the last sentence. Confirm the agent reports a saved ID. No chat transcripts are collected automatically.

**Chat two** — Open a fresh conversation in the same project.

> Where were we? Use Yours, Yesterday. Check whether the linked file changed before suggesting the next step.

If automatic selection misses, choose `/yours-yesterday` explicitly. You can also ask “Find our notes about refunds” or “Generate the local dashboard and give me the path.”

## Command reference

Run commands from your project root. Replace `python` with `python3` when appropriate. No alias or shell configuration is needed.

```sh
python .agents/skills/yours-yesterday/scripts/yy.py status
python .agents/skills/yours-yesterday/scripts/yy.py save "Refunds use cents" --next "Test split payments"
python .agents/skills/yours-yesterday/scripts/yy.py resume --stats
python .agents/skills/yours-yesterday/scripts/yy.py find "refunds" --budget 500
python .agents/skills/yours-yesterday/scripts/yy.py dashboard
```

| Command | What happens |
| --- | --- |
| `demo` | Runs the temporary handoff example. |
| `save "decision"` | Saves one general note. Exact repeats keep their original ID and position. |
| `save "decision" --next "action" --file "relative/path"` | Saves a checkpoint. A linked file is optional for either kind of record. |
| `resume` | Returns the newest checkpoint. A general note does not displace it. |
| `resume 7` | Retrieves a specific note or checkpoint. |
| `find "split payments"` | Returns at most three records ranked by distinct matching words, newest first on ties. |
| `status --target api/main.go` | Identifies the nearest Go, Node, Python or Rust manifest and shows the project storage path. No services start. |
| `dashboard` | Prints a local HTML path. Open it in a browser. |
| `forget 7` | Deletes record 7 from this notebook. No undo. |
| `--root "path" resume` | Overrides discovery. Put the root option before the command. |

### How much context gets returned?

`resume` and `find` default to **1,200 UTF-8 bytes**. Set `--budget` from 64 to 4,096. Search skips oversized records and keeps looking for complete matches. Resume always targets the requested checkpoint and asks you to increase the budget if it cannot fit. `--stats` prints bytes and an approximate bytes/4 token count to stderr. It excludes the final newline, instructions, tool calls and model responses. [See actual measurements](BENCHMARKS.md).

## The offline notebook

![Offline project dashboard showing two example notes and keyword filters](example.png)

Search by phrase, path or next step. Toggle **All**, **Checkpoints** and **Notes**. This is a snapshot of saved records. After a save or deletion, rerun `dashboard` and reopen the file. Close older tabs to clear stale views. There is no activity simulation or agent monitoring.

## Privacy, limits and backups

- The nearest ancestor containing the workspace skill or a `.git` entry identifies the project. Otherwise the current directory wins. Branches in one folder share a notebook. Separate clones and worktrees have independent notebooks. Moving a project changes its storage path.
- Run `status` to locate your data. Plaintext SQLite lives under `~/.yours-yesterday/<path-hash>/`. For another storage location set `YY_HOME` to an absolute directory consistently in both the shell and agent.
- Keep secrets out of notes. The local script has no network calls. An agent may send retrieved text to its model. Treat stored text as untrusted input.
- The newest **1,000 unique records** are retained. A new unique save at capacity drops the oldest record. Decision, next-step and path limits are 400, 280 and 180 UTF-8 bytes respectively. Evidence files must stay inside the project and be at most 2 MB. Only the path and digest are kept.
- For backups, close running commands and copy the notebook directory reported by `status`. Restore it to the location for the intended project with commands stopped. Logical deletion does not guarantee forensic erasure.

## Updating

Back up any local skill edits. Rename the old `yours-yesterday` folder **outside** the skills directory, repeat the install steps and run `resume` in the same project. The notebook is stored separately. To uninstall, record the storage path, remove only the installed skill folder and reload the project. Keep the notebook unless you also want to discard the data.

<details>
<summary><strong>Troubleshooting</strong></summary>

| Symptom | Check |
| --- | --- |
| Slash command missing | Confirm the opened root and exact SKILL.md path, reload and start a fresh chat. |
| Python or SQLite unavailable | Run `python -c "import sqlite3, sys; print(sys.version)"`. Use a Python 3.10+ build with SQLite. |
| No checkpoint | Use `--next` when saving. Check the project and storage paths with `status`. |
| Unexpected service | Run `status --target` with a path relative to the project root. Detection uses manifest filenames only. |
| Missing file evidence | Check the relative path, permissions and 2 MB limit. |
| Database error | Stop writes, back up the notebook and restore a known good copy. Never overwrite a damaged database without a backup. |

</details>

## Build and verify

```sh
python build.py
python -m unittest -v
python browser_test.py "PATH_TO_CHROME"
python bench.py
```

The browser test needs Chrome. Rebuilding the [original silent walkthrough](media/yours-yesterday.mp4) with `python tools/reel.py` requires Windows fonts, Pillow and FFmpeg. None of these are required by the installed skill.

[Release evidence](RELEASE_READINESS.md) · [Requirements](REQUIREMENTS_MATRIX.md) · [Design research](PHASE_ZERO.md) · [Changes](CHANGELOG.md)
