# Job Hunt Scraper — Roadmap

Goal: evolve the static job explorer into a personalized job intelligence platform.

## P0 — Reliable job data (implementation started)
- [ ] Verify authorized live collection and detail selectors against real listings.
- [x] Publish enriched snapshot with company logos, technology names/icons and actual posting dates.
- [x] Display technology filters, sorting controls and Tech Market Radar in production.
- [ ] Verify filter and sorting behavior end to end.
- [ ] Add parser fixtures, missing-data handling and deployment smoke tests.

- [x] Responsive UI with project branding and enriched job cards.

## P1 — Accounts and personalized matching
- [ ] Build Flask backend and SQLite schema.
- [ ] Username registration, login and logout; recovery workflow later.
- [ ] SQLite profiles scoped to authenticated user IDs.
- [ ] Editable skills, experience, seniority and preferences.
- [ ] PDF/DOCX CV parsing and editable skill review (implementation committed; tests and deployment pending).
- [ ] Configurable local Ollama Qwen2.5 1.5B model; verify inference, resource usage and privacy in production.
- [ ] Normalize skills and aliases; distinguish explicit requirements from unknown data.
- [ ] Smart Job Match: explainable skill coverage, missing skills and Best Match sorting.
- [ ] Test authentication, isolation, parsing and matching; protect session secrets and enforce CSRF.

## P2 — Career intelligence
- [ ] Career Gap Analyzer: rank missing skills by incremental job coverage.
- [ ] Salary Intelligence: disclosed compensation only, with currency and period.
- [ ] Job Lifecycle Tracker: opt-in historical snapshots, first seen vs actual publication, repost detection.
- [ ] Saved jobs and application tracker.

## P3 — Alerts and polish
- [ ] Opt-in personalized job alerts, preferences and unsubscribe.
- [ ] Accessibility, responsive layout, performance and privacy controls.

## Architecture
Flask serves the existing frontend and API on the same origin; Scrapy JSON snapshots + Flask-Login, Werkzeug PBKDF2-SHA256 and SQLAlchemy/SQLite for private profiles. GitHub Pages remains a public demo. No paid AI API required for initial matching. Source collection must respect authorization and source restrictions. CV text is processed on the backend with local Ollama; JOB_HUNT_MODEL selects the model and JOB_HUNT_OLLAMA_URL selects the trusted inference endpoint. No third-party AI transmission by default.

## Acceptance criteria
Unknown requirements must not produce a misleading match score. Missing posting dates must not be invented. Account deletion must remove personal profile data. Public listings remain available without login. Production completion requires passing tests and verified deployment.

## Maintenance rule
Update this roadmap alongside every project change. Record implementation, test and deployment status separately; mark tasks complete only when their acceptance criteria are verified. Keep the next priority current.

## Progress

P0: public UI milestones checked above; remaining verification is open. P1: implementation reported, not yet verified in production.
As of 2026-12-19, the public UI has been observed displaying enriched listings, company logos, technology icons, posting ages, technology filters and Market Radar. Full source authorization, parser coverage and deployment smoke tests remain to be verified. P1 authentication and profile implementation has been reported, but production deployment and end-to-end verification remain pending.

Next priority: PDF/DOCX CV upload and automatic skill extraction, followed by profile-based Smart Job Match. Verify the existing backend and profile functionality before marking P1 tasks complete.


CV update: parser, authenticated upload API and profile review UI committed. Next: parser/API tests, local model setup and backend deployment. GitHub Pages remains static.

PR validation: a read-only workflow runs the Python and JavaScript tests and builds the saved snapshot before merge. GitHub Actions verification is pending on the first run.
