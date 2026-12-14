import json
from build_snapshot import build, normalize

def test_demo(tmp_path):
    build(tmp_path)
    data = json.loads((tmp_path / "jobs.json").read_text())
    assert data["mode"] == "demo"
    assert len(data["jobs"]) == 6
    assert (tmp_path / "index.html").exists()
    assert all(not job["url"] for job in data["jobs"])

def test_normalize():
    row = {"title": "Python", "company": "Test", "location": "Remote", "url": "https://dev.bg/job/1"}
    assert normalize([row, row, dict(row, url="https://other.example/job/1")]) == [row]
