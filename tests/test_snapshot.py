import json
from pathlib import Path

import pytest
from build_snapshot import build, normalize

def test_demo(tmp_path):
    build(tmp_path)
    data = json.loads((tmp_path / "jobs.json").read_text())
    assert data["mode"] == "demo"
    assert len(data["jobs"]) == 6
    assert (tmp_path / "index.html").exists()
    assert all(not job["url"] for job in data["jobs"])

def test_normalize():
    row = {"title": "Python", "company": "Test", "location": "Remote", "city": "", "url": "https://dev.bg/company/jobads/test-python/"}
    assert normalize([row, row, dict(row, url="https://other.example/job/1")]) == [row]


def test_publish_saved_jobs(tmp_path):
    path = Path(__file__).resolve().parents[1] / "data" / "devbg.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    build(tmp_path, snapshot=path)
    data = json.loads((tmp_path / "jobs.json").read_text(encoding="utf-8"))
    assert data["mode"] == "snapshot"
    assert data["generated_at"] == saved["generated_at"]
    assert data["jobs"] == saved["jobs"]
    assert len({job["url"] for job in data["jobs"]}) == len(data["jobs"]) > 0
    assert all(job["url"].startswith("https://dev.bg/company/jobads/") for job in data["jobs"])


def test_invalid_snapshot_cannot_replace_the_dashboard(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"mode": "snapshot", "jobs": []}))
    with pytest.raises(ValueError):
        build(tmp_path, snapshot=bad)
    assert not (tmp_path / "jobs.json").exists()


def test_city_does_not_imply_office_work():
    from scrapy.http import HtmlResponse
    from jobhunt.jobhunt.spiders.devbg import DevBgSpider, SOURCE
    html = """
        <article class="job-list-item">
          <h6 class="job-title">Python Developer</h6>
          <div class="company-name">Example</div>
          <span class="badge">София</span>
          <a class="overlay-link" href="/company/jobads/python/"></a>
        </article>"""
    response = HtmlResponse(url=SOURCE, body=html.encode(), encoding="utf-8")
    request, = DevBgSpider().parse(response)
    row = request.cb_kwargs["row"]
    assert row["location"] == "Not specified"
    assert row["city"] == "Sofia"
