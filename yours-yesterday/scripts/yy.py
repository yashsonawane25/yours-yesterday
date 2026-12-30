"""Yours, Yesterday. A local project notebook for short handoffs."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

LIMIT = 1000
MARKERS = {"package.json": "Node", "pyproject.toml": "Python", "go.mod": "Go",
           "Cargo.toml": "Rust", "requirements.txt": "Python"}


def discover(start):
    for folder in (start, *start.parents):
        if (folder / ".git").exists() or (folder / ".agents/skills/yours-yesterday").is_dir():
            return folder
    return start


def location(root):
    home = Path(os.environ.get("YY_HOME") or Path.home() / ".yours-yesterday").expanduser()
    if not home.is_absolute():
        raise ValueError("Set YY_HOME to an absolute directory")
    return home / sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()


def connect(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(folder / "notes.db")
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT, todo TEXT,
        path TEXT, digest TEXT, stamp TEXT, UNIQUE(body,todo,path,digest))""")
    return db


def fingerprint(root, path):
    target = (root / path).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError("Expected a project file")
    with target.open("rb") as stream:
        data = stream.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError("Evidence exceeds 2 MB")
    return sha256(data).hexdigest()


def clean(value, size):
    result = " ".join(value.split())
    if not result or len(result.encode()) > size:
        raise ValueError(f"Expected 1–{size} UTF-8 bytes")
    return result


def save(db, root, args, folder):
    body = clean(args.text, 400)
    todo = clean(args.next, 280) if args.next is not None else ""
    path = args.file or ""
    if args.file is not None and (Path(path).anchor or clean(path, 180) != path):
        raise ValueError("Use a relative path without extra whitespace")
    digest = fingerprint(root, path) if path else ""
    values = (body, todo, path, digest)
    with db:
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT id FROM notes WHERE body=? AND todo=? AND path=? AND digest=?",
                           values).fetchone()
        if prior:
            return f"Already saved #{prior[0]} (order unchanged)"
        (folder / "dashboard.html").unlink(missing_ok=True)
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        row = db.execute("INSERT INTO notes(body,todo,path,digest,stamp) VALUES(?,?,?,?,?)",
                         (*values, stamp))
        db.execute("DELETE FROM notes WHERE id IN (SELECT id FROM notes ORDER BY id DESC LIMIT -1 OFFSET ?)", (LIMIT,))
    return f"Saved #{row.lastrowid}"


def evidence(root, row):
    if not row["path"]:
        return ""
    try:
        same = fingerprint(root, row["path"]) == row["digest"]
        state = "unchanged" if same else "CHANGED"
    except (OSError, ValueError, RuntimeError):
        state = "unavailable"
    return f'{state} · {row["path"]}'


def render(root, row, available):
    lines = [f'#{row["id"]} {row["stamp"][:10]} · {row["body"]}']
    if row["todo"]:
        lines.append("Next: " + row["todo"])
    if row["path"]:
        # Avoid reading linked files when even the shortest status cannot fit.
        shortest = "\n".join([*lines, "CHANGED · " + row["path"]])
        if len(shortest.encode()) > available:
            return None
        lines.append(evidence(root, row))
    text = "\n".join(lines)
    return text if len(text.encode()) <= available else None


def words(text):
    return set(re.findall(r"[^\W_]+", text.casefold()))


def retrieve(db, root, args):
    if args.command == "resume":
        if args.id is None:
            rows = db.execute("SELECT * FROM notes WHERE todo != '' ORDER BY id DESC LIMIT 1")
        else:
            rows = db.execute("SELECT * FROM notes WHERE id=?", (args.id,))
    else:
        terms = words(clean(args.query, 150))
        if not terms:
            raise ValueError("Enter a keyword")
        results = []
        for row in db.execute("SELECT * FROM notes ORDER BY id DESC"):
            keys = words(" ".join(row[k] for k in ("body", "todo", "path")))
            score = len(terms & keys)
            if score:
                results.append((score, row))
        rows = (r for _, r in sorted(results, key=lambda x: -x[0]))
    output = []
    matched = False
    remaining = args.budget
    for row in rows:
        matched = True
        entry = render(root, row, remaining)
        if entry is None:
            continue
        output.append(entry)
        remaining -= len(entry.encode()) + 1
        if len(output) == 3 or remaining <= 0:
            break
    if output:
        return "\n".join(output)
    if matched:
        return "Match exceeds budget. Raise --budget."
    return "No matching notes." if args.command == "find" else "No checkpoint or note found."


def dashboard(db, root, folder):
    cards = []
    for row in db.execute("SELECT * FROM notes ORDER BY id DESC"):
        kind = "Checkpoint" if row["todo"] else "Note"
        todo = "<p><b>Next</b> " + escape(row["todo"]) + "</p>" if row["todo"] else ""
        path = "<code>" + escape(row["path"]) + "</code>" if row["path"] else ""
        timestamp = escape(row["stamp"][:16].replace("T", " "))
        cards.append(f"""<article data-kind="{kind}"><small>{kind} &nbsp; #{row['id']} · {timestamp} UTC</small>
        <h2>{escape(row['body'])}</h2>{todo}{path}</article>""")
    page = Path(__file__).with_name("desk.html").read_text(encoding="utf8")
    target = folder / "dashboard.html"
    target.write_text(page.replace("@DATE@", datetime.now(timezone.utc).strftime("%d %b %Y · %H:%M UTC"))
                      .replace("@PROJECT@", escape(root.name)).replace("<!--cards-->", "".join(cards)),
                      encoding="utf8")
    return str(target)


def select_service(root, target):
    path = (root / target).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Target must be inside the project")
    while True:
        stacks = sorted({v for k, v in MARKERS.items() if (path / k).is_file()})
        if stacks or path == root:
            return dict(directory=str(path.relative_to(root)), stacks=stacks)
        path = path.parent


def demo():
    """Exercise the real storage and recovery paths outside the user's data."""
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        folder = root / "state"
        source = root / "checkout.py"
        source.write_text("fee = 25\n", encoding="utf8")
        db = connect(folder)
        try:
            record = argparse.Namespace(text="Refunds use cents", next="Test split payments",
                                        file=source.name)
            saved = save(db, root, record, folder)
        finally:
            db.close()
        source.write_text("fee = 30\n", encoding="utf8")
        db = connect(folder)
        try:
            result = retrieve(db, root, argparse.Namespace(command="resume", id=None, budget=1200))
        finally:
            db.close()
        return f"Temporary demo · {saved}\nEdited checkout.py and reopened the notebook\n{result}"


def run(args):
    if args.command == "demo":
        return demo()
    root = args.root.resolve(strict=True) if args.root else discover(Path.cwd())
    if not root.is_dir():
        raise ValueError("Expected a project directory")
    folder = location(root)
    if args.command == "status":
        service = select_service(root, args.target or (root if args.root else Path.cwd()))
        return json.dumps(dict(project=str(root), service=service, storage=str(folder),
                               background=False))
    db = connect(folder)
    try:
        if args.command == "save":
            return save(db, root, args, folder)
        if args.command == "dashboard":
            with db:
                db.execute("BEGIN IMMEDIATE")
                return dashboard(db, root, folder)
        if args.command == "forget":
            with db:
                count = db.execute("DELETE FROM notes WHERE id=?", (args.id,)).rowcount
                if count:
                    (folder / "dashboard.html").unlink(missing_ok=True)
            return "Forgot note" if count else "Unknown ID"
        return retrieve(db, root, args)
    finally:
        db.close()


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    record = sub.add_parser("save")
    record.add_argument("text")
    record.add_argument("--next")
    record.add_argument("--file")
    for name in ("resume", "find"):
        read = sub.add_parser(name)
        if name == "resume":
            read.add_argument("id", type=int, nargs="?")
        else:
            read.add_argument("query")
        read.add_argument("--budget", type=int, default=1200)
        read.add_argument("--stats", action="store_true")
    sub.add_parser("forget").add_argument("id", type=int)
    sub.add_parser("dashboard")
    sub.add_parser("demo", help="Run a disposable example without touching your notes")
    sub.add_parser("status").add_argument("--target")
    args = parser.parse_args()
    try:
        if not 64 <= getattr(args, "budget", 1200) <= 4096:
            raise ValueError("Budget must be 64–4096 bytes")
        answer = run(args)
        payload = answer.encode()
        sys.stdout.buffer.write(payload + b"\n")
        if getattr(args, "stats", False):
            print(f"{len(payload)} bytes, ~{(len(payload)+3)//4} tokens (estimate)", file=sys.stderr)
    except (ValueError, OSError, sqlite3.Error, RuntimeError, OverflowError) as exc:
        parser.exit(1, f"Could not {args.command}: {exc}\n")


if __name__ == "__main__":
    main()
