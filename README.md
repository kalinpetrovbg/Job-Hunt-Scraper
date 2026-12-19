# Job Hunt Scraper

<img src="site/brand-logo.svg" alt="Job Hunt Scraper logo" width="280">

A lightweight Python job explorer demonstrating Scrapy, data extraction, snapshot generation and automated static deployment.

## Architecture

Scrapy → JSON snapshot → HTML/CSS/JavaScript dashboard → GitHub Pages.

No database, persistent application server or prior-run state. Every build replaces the public snapshot. The dashboard includes search, work-mode and company filters and current snapshot statistics. Email alerts and historical comparisons are intentionally omitted.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
python build_snapshot.py --snapshot data/devbg.json
python -m http.server 8000 --directory dist
```

Open http://localhost:8000. The public dashboard uses a dated snapshot of the DEV.BG Python search for Sofia and remote roles. The mid-level filter can return titles with other seniority levels. Each job opens its original listing. Run `python build_snapshot.py` without arguments for fictional test data. The DEV.BG spider respects robots.txt, uses a single concurrent request with throttling, and extracts only title, company, city, work mode and source URL. After confirming source permission, use `python build_snapshot.py --live`.

## GitHub Pages

GitHub Pages serves the root of the `gh-pages` branch. On pushes to `main`, hourly runs and manual dispatches from `main`, the workflow tests the dashboard, publishes only static files to `gh-pages` and verifies the Pages build for that commit. The dashboard reads only the current snapshot. Older published snapshots can remain in Git history. To enable authorized live collection, set repository Actions variable `LIVE_SOURCE_AUTHORIZED` to `true`. Otherwise the workflow uses `data/devbg.json` and preserves its collection time on every build. Replace this file with the reviewed `dist/jobs.json` from a live run to update the saved snapshot. Scheduled workflows may run late or be disabled after prolonged inactivity.

[Open the Job Hunt dashboard](https://kalinpetrovbg.github.io/Job-Hunt-Scraper/)

The original source search is linked directly in the dashboard. No copied job descriptions, credentials or email addresses are published.
