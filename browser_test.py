"""Optional browser regression. Supply a Chrome executable as argument."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os
import subprocess
import sys
from build import ZIP, build

build()
with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    base = Path(tmp)
    root = base / "Checkout"
    with ZipFile(ZIP) as z:
        z.extractall(root / ".agents/skills")
    def cli(*args):
        return subprocess.check_output([sys.executable, ".agents/skills/yours-yesterday/scripts/yy.py", *args],
            env=dict(os.environ, YY_HOME=str(base / "state")), cwd=root).decode().strip()

    cli("save", "Use integer cents for refunds.", "--next", "Check split payments.")
    cli("save", "Cart layout")
    page = Path(cli("dashboard"))
    if "--preview" in sys.argv:
        preview = Path(__file__).resolve().with_name("example.png")
        subprocess.run([sys.argv[1], "--headless", "--disable-gpu", "--no-first-run",
                        "--disable-background-networking", "--user-data-dir="+str(base / "preview"),
                        "--window-size=1024,660", "--screenshot="+str(preview), page.as_uri()],
                       check=True, timeout=30)
    with page.open("a", encoding="utf8") as f:
        f.write("""<script>
        const check=(value)=>{if(!value)throw Error('dashboard regression')}
        const visible=()=>document.querySelectorAll('article:not([hidden])').length
        check(visible()===2)
        buttons[1].click()
        check(visible()===1 && !cards[1].hidden)
        buttons[2].click()
        check(visible()===1 && !cards[0].hidden)
        input.value='SPLIT'
        input.dispatchEvent(new Event('input'))
        check(visible()===0 && document.querySelector('output').textContent.includes('No matching'))
        buttons[0].click()
        check(visible()===1)
        input.value=''
        input.dispatchEvent(new Event('input'))
        check(visible()===2)
        check(document.documentElement.scrollWidth<=innerWidth)
        document.title='passed'
        </script>""")
    for width in (390, 1280):
        result = subprocess.run([sys.argv[1], "--headless", "--disable-gpu", "--no-first-run",
             "--disable-background-networking", "--user-data-dir="+str(base / str(width)),
             f"--window-size={width},840", "--dump-dom", page.as_uri()],
             capture_output=True, timeout=30)
        if b"<title>passed</title>" not in result.stdout:
            raise RuntimeError((result.stderr[-500:],result.stdout[:300]))
        print(width, "passed")
