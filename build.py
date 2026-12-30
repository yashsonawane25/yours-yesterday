from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
ZIP = ROOT / "dist/yours-yesterday.zip"
FILES = ("SKILL.md", "scripts/yy.py", "scripts/desk.html")


def build():
    ZIP.parent.mkdir(exist_ok=True)
    with ZipFile(ZIP, "w") as archive:
        for file in FILES:
            name = "yours-yesterday/" + file
            data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            if name.endswith(".py"):
                compile(data, name, "exec")
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    digest = sha256(ZIP.read_bytes()).hexdigest()
    ZIP.with_suffix(".zip.sha256").write_text(f"{digest}  {ZIP.name}\n", encoding="ascii")
    return digest


if __name__ == "__main__":
    print(build())
