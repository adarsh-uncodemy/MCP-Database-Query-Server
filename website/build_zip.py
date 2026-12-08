"""Create website/downloads/ with the project zip and the setup guide.

Run from anywhere:  python3 website/build_zip.py
Run build_code.py first so the zip contains the latest code viewer data.
.env, .venv, caches and the downloads folder itself are never included.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DL = ROOT / "website" / "downloads"
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git", "downloads"}
SKIP_FILES = {".env", ".DS_Store"}

DL.mkdir(exist_ok=True)
shutil.copy2(ROOT / "PREREQUISITES.md", DL / "PREREQUISITES.md")
zip_path = DL / f"{ROOT.name}.zip"
count = 0
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if p.is_dir() or SKIP_DIRS & set(rel.parts) or p.name in SKIP_FILES or p.suffix == ".pyc":
            continue
        z.write(p, f"{ROOT.name}/{rel.as_posix()}")
        count += 1
print(f"Wrote {zip_path.name}: {count} files, {zip_path.stat().st_size // 1024} KB")
