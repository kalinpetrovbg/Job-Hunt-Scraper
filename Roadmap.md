# Job Hunt Scraper — Roadmap

Goal: evolve the static job explorer into a personalized job intelligence platform.

## P0 — Reliable job data (implementation started)
- [ ] Verify authorized live collection and detail selectors against real listings.
- [ ] Publish enriched snapshot with company logos, technology names/icons and actual posting dates.
- [ ] Verify technology filters, newest-first sorting and Tech Market Radar in production.
- [ ] Add parser fixtures, missing-data handling and deployment smoke tests.

## P1 — Accounts and personalized matching
- [ ] Configure Supabase project and public client configuration.
- [ ] Email registration, verification, login, logout and password reset.
- [ ] PostgreSQL profiles with row-level security; users can access only their own records.
- [ ] Editable skills, experience, seniority and preferences.
- [ ] Local PDF/DOCX CV parsing; explicit review before saving extracted skills. No original CV retention by default.
- [ ] Normalize skills and aliases; distinguish explicit requirements from unknown data.
- [ ] Smart Job Match: explainable skill coverage, missing skills and Best Match sorting.
- [ ] Test authentication, isolation, parsing and matching; never expose service-role keys.

## P2 — Career intelligence
- [ ] Career Gap Analyzer: rank missing skills by incremental job coverage.
- [ ] Salary Intelligence: disclosed compensation only, with currency and period.
- [ ] Job Lifecycle Tracker: opt-in historical snapshots, first seen vs actual publication, repost detection.
- [ ] Saved jobs and application tracker.

## P3 — Alerts and polish
- [ ] Opt-in personalized job alerts, preferences and unsubscribe.
- [ ] Accessibility, responsive layout, performance and privacy controls.

## Architecture
GitHub Pages frontend + Scrapy JSON snapshots + Supabase Auth/PostgreSQL for private profiles. No paid AI API required for initial matching. Source collection must respect authorization and source restrictions. CV text is processed locally where feasible; no third-party AI transmission by default.

## Acceptance criteria
Unknown requirements must not produce a misleading match score. Missing posting dates must not be invented. Account deletion must remove personal profile data. Public listings remain available without login. Production completion requires passing tests and verified deployment.

## Progress
P0 enrichment code exists but live data and deployment are not yet verified. P1 matching engine is the first independent implementation target; authentication requires Supabase configuration.
