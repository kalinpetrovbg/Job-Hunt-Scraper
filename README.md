# Job Hunt Scraper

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
python build_snapshot.py
python -m http.server 8000 --directory dist
```

Open http://localhost:8000. Demo listings are fictional and clearly labeled. The DEV.BG spider respects robots.txt, uses a single concurrent request with throttling, and extracts only title, company, work mode and source URL. Live collection is optional: after confirming source permission, use `python build_snapshot.py --live`.

## GitHub Pages

In Settings → Pages select GitHub Actions. The workflow builds on push, hourly schedule and manual dispatch, then uploads a fresh Pages artifact. To enable authorized live collection, set repository Actions variable `LIVE_SOURCE_AUTHORIZED` to `true`. Otherwise the workflow publishes the demo. Scheduled workflows may run late or be disabled after prolonged inactivity.

Expected site: https://kalinpetrovbg.github.io/job-hunt-scraper/

The original source search is linked directly in the dashboard. No copied job descriptions, credentials or email addresses are published.
