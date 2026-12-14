"""Build a static dashboard without a database or previous-run state."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent

def normalize(rows):
    jobs = {}
    for row in rows:
        url = row.get("url", "")
        p = urlsplit(url)
        if p.scheme != "https" or p.hostname != "dev.bg":
            continue
        if not row.get("title") or not row.get("company"):
            continue
        jobs[url] = {k: str(row.get(k, "")) for k in ("title", "company", "location", "url")}
    return sorted(jobs.values(), key=lambda r: (r["company"].casefold(), r["title"].casefold(), r["url"]))

DEMO = [
    {"title": title, "company": company, "location": location, "url": ""}
    for title, company, location in [
        ("Python Backend Developer", "Example Studio", "Hybrid"),
        ("Data Engineer", "Example Analytics", "Remote"),
        ("FastAPI Developer", "Example Systems", "Remote"),
        ("Python Automation Engineer", "Example Labs", "Hybrid"),
        ("Software Engineer — Python", "Example Systems", "On-site"),
        ("Python Platform Engineer", "Example Studio", "Remote"),
    ]
]

def build(output, live=False):
    jobs = DEMO
    if live:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "jobs.json"
            subprocess.run([sys.executable, "-m", "scrapy", "crawl", "devbg", "-O", str(path)],
                           cwd=ROOT / "jobhunt", check=True, timeout=600)
            jobs = normalize(json.loads(path.read_text(encoding="utf-8")))
            if not jobs:
                raise RuntimeError("No jobs extracted; check source availability and selectors.")
    output = Path(output)
    shutil.copytree(ROOT / "site", output, dirs_exist_ok=True)
    (output / "jobs.json").write_text(json.dumps({
        "mode": "live" if live else "demo",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": "Python · Mid-level · Sofia / Remote", "jobs": jobs,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="dist")
    parser.add_argument("--live", action="store_true", help="Enable live collection only with source authorization")
    args = parser.parse_args()
    build(args.output, args.live)
