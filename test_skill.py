import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from build import build, ZIP, FILES


class Journey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / "demo repo"
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(self.root / ".agents/skills")
        self.skill = self.root / ".agents/skills/yours-yesterday"
        self.cli = self.skill / "scripts/yy.py"

    def call(self, *args, cwd=None, fail=False):
        p = subprocess.run([sys.executable, self.cli, *args], cwd=cwd or self.root,
                           env=dict(os.environ, YY_HOME=str(self.home / "data")), capture_output=True)
        self.assertEqual(p.returncode, int(fail), p.stderr)
        self.err = p.stderr.decode()
        return p.stdout.decode().rstrip("\n")

    def test_bundle(self):
        with zipfile.ZipFile(ZIP) as z:
            self.assertEqual(z.namelist(), ["yours-yesterday/"+f for f in FILES])
        skill = (self.skill / "SKILL.md").read_text(encoding="utf8")
        self.assertTrue(skill.startswith("---\nname: yours-yesterday\ndescription: "))
        self.assertEqual(skill.count("---"), 2)
        self.assertLess(len(skill.encode()), 1100)
        self.assertEqual(build(), build())

    def test_resume(self):
        self.assertIn("No checkpoint", self.call("resume"))
        self.call("save", "First", "--next", "Test")
        self.call("save", "Second", "--next", "Check")
        self.call("save", "Third")
        self.assertIn("Second", self.call("resume"))
        self.assertIn("First", self.call("resume", "1"))
        self.assertIn("Already", self.call("save", "First", "--next", "Test"))
        self.assertIn("Second", self.call("resume"))

    def test_evidence(self):
        path = self.root / "app.py"
        path.write_text("a")
        args = ("save", "Fix", "--next", "Review", "--file", path.name)
        self.call(*args)
        self.assertIn("unchanged", self.call("resume"))
        path.write_text("b")
        self.assertIn("CHANGED", self.call("resume"))
        self.assertIn("#2", self.call(*args))
        path.unlink()
        self.assertIn("unavailable", self.call("resume"))
        (self.home / "outside").touch()
        self.call("save", "no", "--file", "../outside", fail=True)
        self.call("save", "no", "--file", str(self.cli), fail=True)

    def test_rank(self):
        self.call("save", "fix café index")
        for i in range(5):
            self.call("save", f"index {i}")
        hits = self.call("find", "CAFÉ index")
        self.assertTrue(hits.startswith("#1 "))
        self.assertEqual(hits.count("#"), 3)
        self.assertEqual(self.call("find", "unrelated"), "No matching notes.")

    def test_budget(self):
        self.call("save", "word " + "改"*100, "--next", "Test")
        self.assertIn("exceeds", self.call("resume", "--budget", "64"))
        out = self.call("resume", "--stats")
        self.assertIn(str(len(out.encode()))+" bytes", self.err)
        self.call("resume", "--budget", "0", fail=True)
        self.call("save", " ", fail=True)
        self.call("save", "改"*140, fail=True)

    def test_search_skips_large_hits_but_resume_keeps_latest(self):
        self.call("save", "Refunds use cents", "--next", "Test")
        (self.root / "checkout.py").write_text("fee = 30")
        for i in range(4):
            self.call("save", f"Refunds {i} " + "改"*50, "--next", "Review",
                      "--file", "checkout.py")
        result = self.call("find", "refunds", "--budget", "64")
        self.assertIn("Refunds use cents", result)
        self.assertLessEqual(len(result.encode()), 64)
        self.assertIn("exceeds", self.call("resume", "--budget", "64"))
        self.assertIn("exceeds", self.call("find", "Review", "--budget", "64"))
        self.call("save", "Refunds updated")
        result = self.call("find", "refunds", "--budget", "100")
        self.assertIn("Refunds updated", result)
        self.assertIn("Refunds use cents", result)
        self.assertLessEqual(len(result.encode()), 100)

    def test_scope(self):
        child = self.root / "api"
        child.mkdir()
        (child/"go.mod").touch()
        self.assertEqual(json.loads(self.call("status", cwd=child))["service"]["stacks"], ["Go"])
        (self.root/"package.json").touch()
        self.call("save", "alpha", cwd=child)
        self.assertIn("alpha", self.call("find", "alpha"))
        other = self.home / "b/demo repo"
        other.mkdir(parents=True)
        self.assertNotIn("alpha", self.call("find", "alpha", cwd=other))
        result = json.loads(self.call("status", "--target", "api/main.go"))
        self.assertEqual(result["service"], dict(directory="api", stacks=["Go"]))
        self.call("status", "--target", "..", fail=True)
        (child/".git").mkdir()
        self.assertNotIn("alpha", self.call("find", "alpha", cwd=child))

    def test_snapshot(self):
        path = Path(self.call("dashboard"))
        self.assertNotIn("<article ", path.read_text(encoding="utf8"))
        self.call("save", "<script>alert(1)</script>")
        self.assertFalse(path.exists())
        self.call("dashboard")
        self.assertIn("Unknown", self.call("forget", "999"))
        self.assertTrue(path.exists())
        page = path.read_text(encoding="utf8")
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>alert", page)
        self.call("forget", "1")
        self.assertFalse(path.exists())
        self.assertNotIn("alert", self.call("find", "alert"))
        self.assertIn("Unknown", self.call("forget", "1"))

    def test_demo(self):
        demo = self.call("demo")
        self.assertIn("CHANGED · checkout.py", demo)
        self.assertIn("Next: Test split payments", demo)
        self.assertFalse((self.home / "data").exists())
        self.assertFalse((self.root / "checkout.py").exists())

    def test_benchmark_smoke(self):
        run = subprocess.run([sys.executable, Path(__file__).with_name("bench.py"), "--smoke"],
                             capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(b"10 db bytes", run.stdout)
        self.assertIn(b"Keep refund 9", run.stdout)

    def test_invalid_inputs(self):
        self.call("save", "empty file", "--file", "", fail=True)
        self.call("resume", "9"*24, fail=True)
        self.assertNotIn("Traceback", self.err)
        self.call("save", "test_refunds")
        self.assertIn("test_refunds", self.call("find", "refunds"))
        p = subprocess.run([sys.executable, self.cli, "status"], cwd=self.root,
                           env=dict(os.environ, YY_HOME="relative"), capture_output=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn(b"absolute", p.stderr)

    def test_retention_and_budget(self):
        import sqlite3
        folder = Path(json.loads(self.call("status"))["storage"])
        self.call("save", "oldest")
        db = sqlite3.connect(folder / "notes.db")
        try:
            with db:
                db.executemany("INSERT INTO notes(body,todo,path,digest,stamp) VALUES(?,?,?,?,?)",
                               [(f"demo {i}", "", "", "", "2026-01-01") for i in range(999)])
        finally:
            db.close()
        self.call("save", "demo latest")
        self.assertIn("No checkpoint", self.call("resume", "1"))
        self.assertIn("demo 0", self.call("resume", "2"))
        result = self.call("find", "demo", "--budget", "64")
        self.assertLessEqual(len(result.encode()), 64)
        self.assertIn("latest", result)

    def test_corrupt_database(self):
        folder = Path(json.loads(self.call("status"))["storage"])
        folder.mkdir(parents=True)
        db = folder / "notes.db"
        db.write_bytes(b"broken database")
        self.call("resume", fail=True)
        self.assertIn("Could not resume", self.err)
        self.assertEqual(db.read_bytes(), b"broken database")
