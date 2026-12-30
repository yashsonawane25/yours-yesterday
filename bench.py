"""Local measurements. Synthetic notes live only in a temporary project."""
import ctypes as c
from contextlib import ExitStack
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from argparse import Namespace
from pathlib import Path
from zipfile import ZipFile
from build import ZIP, build


def peak():
    if sys.platform != "win32":
        return "n/a"
    class Counters(c.Structure):
        _fields_ = [("cb", c.c_uint32), ("faults", c.c_uint32), ("peak", c.c_size_t),
                    ("rest", c.c_size_t*7)]
    obj = Counters()
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1), c.byref(obj), c.sizeof(obj)):
        raise OSError("memory measurement failed")
    return obj.peak


print(platform.system(), platform.release(), platform.machine(), platform.python_version())
print(build(), ZIP.stat().st_size)
with tempfile.TemporaryDirectory() as tmp, ExitStack() as resources:
    root = Path(tmp) / "fresh project"
    with ZipFile(ZIP) as z:
        z.extractall(root / ".agents/skills")
        print("installed bytes", sum(f.file_size for f in z.infolist()))
    os.environ["YY_HOME"] = str(Path(tmp) / "store")
    scripts = root / ".agents/skills/yours-yesterday/scripts"
    sys.path.insert(0, str(scripts))
    sys.dont_write_bytecode = True
    import yy

    def sample(fn, n):
        times = []
        for _ in range(n):
            t = time.perf_counter_ns()
            fn()
            times.append((time.perf_counter_ns()-t)/1e6)
        return [round(x, 3) for x in (statistics.median(times), max(times))]

    def launch(*args):
        return subprocess.check_output([sys.executable, scripts / "yy.py", *args], cwd=root)

    print("status ms med/max 10", sample(lambda: launch("status"), 10))
    folder = yy.location(root)
    db = yy.connect(folder)
    resources.callback(db.close)
    args = Namespace(command="find", query="refund", budget=1200)
    for count in ((10,) if "--smoke" in sys.argv else (10, 1000)):
        for i in range(db.execute("SELECT count(*) FROM notes").fetchone()[0], count):
            yy.save(db, root, Namespace(text=f"Keep refund {i} in cents", next="Run checkout tests", file=None), folder)
        print(count, "db bytes", (folder / "notes.db").stat().st_size)
        t = time.process_time()
        warm = sample(lambda: yy.retrieve(db, root, args), 200)
        print("warm med/max ms", warm, "CPU ms/query", round((time.process_time()-t)*5, 3))
        print("CLI find med/max ms", sample(lambda: launch("find", "refund"), 10))
        print("peak harness bytes", peak())
    print("resume", launch("resume","--stats"))
    print("find", launch("find","refund","--stats"))
