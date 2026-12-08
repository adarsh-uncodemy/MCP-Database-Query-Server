"""Rebuild js/code-data.js from the real project files.

Run from the project root after changing any file:  python3 website/build_code.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = [
    {"id": "backend", "label": "Backend code", "files": [
        "backend/app/server.py", "backend/app/config.py", "backend/app/database.py",
        "backend/app/security.py", "backend/app/tools/metadata.py", "backend/app/tools/query.py",
        "backend/requirements.txt", "backend/pytest.ini"]},
    {"id": "database", "label": "Database code", "files": [
        "database/schema.sql", "database/seed.sql", "database/create_readonly_user.sql"]},
    {"id": "frontend", "label": "Frontend code", "files": [
        "website/index.html", "website/css/styles.css", "website/js/main.js", "website/build_code.py", "website/build_images.py", "website/build_zip.py"]},
    {"id": "tests", "label": "Tests", "files": ["backend/tests/test_security.py"]},
    {"id": "config", "label": "Config and docs", "files": [".env.example", ".gitignore", "README.md", "PREREQUISITES.md"]},
]
files = {p: (ROOT / p).read_text(encoding="utf-8") for g in GROUPS for p in g["files"]}
out = f"window.PROJECT_GROUPS = {json.dumps(GROUPS)};\nwindow.PROJECT_FILES = {json.dumps(files, indent=1)};\n"
(ROOT / "website/js/code-data.js").write_text(out, encoding="utf-8")
print(f"Wrote code-data.js with {len(files)} files")
