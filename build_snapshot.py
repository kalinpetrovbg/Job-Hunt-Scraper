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
        if p.scheme != "https" or p.netloc != "dev.bg" or not p.path.startswith("/company/jobads/"):
            continue
        if not row.get("title") or not row.get("company"):
            continue
        jobs[url] = {k: str(row.get(k, "")) for k in ("title", "company", "city", "location", "url")}
        job = jobs[url]
        for key in ("posted_at", "posted_label", "company_logo"):
            if isinstance(row.get(key), str) and row[key]:
                job[key] = row[key]
        if isinstance(row.get("tech_stack"), list):
            job["tech_stack"] = [s for s in row["tech_stack"] if isinstance(s, dict) and isinstance(s.get("name"), str)]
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

def build(output, live=False, snapshot=None):
    if live and snapshot is not None:
        raise ValueError("Choose live collection or a saved snapshot")
    generated_at = datetime.now(timezone.utc).isoformat()
    mode = "demo"
    jobs = DEMO
    if snapshot is not None:
        saved = json.loads(Path(snapshot).read_text(encoding="utf-8"))
        jobs = normalize(saved["jobs"])
        if not jobs or jobs != saved["jobs"] or saved["mode"] not in {"live", "snapshot"}:
            raise ValueError("Invalid public snapshot")
        generated_at = saved["generated_at"]
        if datetime.fromisoformat(generated_at).tzinfo is None:
            raise ValueError("Collection time must include a time zone")
        mode = "snapshot"
    elif live:
        mode = "live"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "jobs.json"
            subprocess.run([sys.executable, "-m", "scrapy", "crawl", "devbg", "-O", str(path)],
                           cwd=ROOT / "jobhunt", check=True, timeout=600)
            jobs = normalize(json.loads(path.read_text(encoding="utf-8")))
            if not jobs:
                raise RuntimeError("No jobs extracted; check source availability and selectors.")
        generated_at = datetime.now(timezone.utc).isoformat()
    output = Path(output)
    shutil.copytree(ROOT / "site", output, dirs_exist_ok=True)
    (output / "jobs.json").write_text(json.dumps({
        "mode": mode,
        "generated_at": generated_at,
        "scope": "Python · Mid-level · Sofia / Remote", "jobs": jobs,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="dist")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--snapshot", type=Path, help="Publish a saved DEV.BG snapshot")
    source.add_argument("--live", action="store_true", help="Enable live collection only with source authorization")
    args = parser.parse_args()
    build(args.output, args.live, args.snapshot)
