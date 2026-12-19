# Final Release Process Records

| Field | Value |
|---|---|
| Sprint | Final — complete product, integration and end-to-end tests, SonarQube analysis, live demonstration |
| Dates | 2026-12-15 to 2026-12-27 |
| Release | `v1.0.0` |
| Owner (Accountable) | Feyza Sayar — Scrum Master and Agile Process Coach |

## 1 Sprint 3 Retrospective Actions

The actions agreed in the Sprint 3 retrospective ([sprint-3.md](sprint-3.md), section 5) and their status in the final release.

| Action | Owner | Status |
|---|---|---|
| Open a draft pull request on the first day of each task, so that blocked work is visible early | Everyone | In progress |
| When the QA review of a pull request is not done within one day, the second code owner reviews it | Kemal, Berke | In progress |
| Complete the stand-up log every evening from the GitHub activity of the day | Feyza | In progress: from the final release on, stand-ups are not collected in the team chat; the log is written only from the GitHub activity of each day |
| Plan the final deliverables in the first two days: integration and end-to-end test report, SonarQube report, US-04, US-05, and US-09 | Elif, Kemal, Çağrı | Met: the "Final" milestone and its issues (#187–#198) were opened on 15 December |
| Keep a feature freeze two days before the final submission | Elif, Berke | Planned for 24 December, 23:59 |

## 2 Final Release Planning

**Goal:** Deliver the complete CollecTree product, started with one `docker compose up` command, with the remaining social and trading stories, an automated integration and end-to-end test report, and a SonarQube static-code analysis and technical-debt report, ready for the live demonstration and the architectural defense before the jury.

### 2.1 Scope

| Scope | Items | Story points |
|---|---|---|
| User stories | US-04 Social discovery (#7), US-05 Direct messaging (#8), US-09 Trade and cash offers (#24) | 21 |
| Course deliverables | Integration and end-to-end test report, SonarQube and technical-debt report, live demonstration and architectural defense | – |
| Known defect of `v0.3.0-sprint3` | "1 models" on the portfolio card (#192) | – |
| Technical debt | TD-4: module dependency rules checked in CI (#193) | – |

### 2.2 Timeline

| Phase | Dates | Work |
|---|---|---|
| Planning | 15 Dec | "Final" milestone, issues, and owners |
| Infrastructure | 17 – 19 Dec | SonarQube analysis in CI, Playwright end-to-end tests in CI, process records |
| Wave 1: backend | 17 – 21 Dec | Profile, messaging, and offer endpoints with their API tests |
| Wave 2: frontend | 20 – 23 Dec | Profile, messaging, and offer pages; end-to-end tests of the new journeys |
| Feature freeze | 24 Dec 23:59 | After this, only bug fixes |
| Reports | 25 Dec | SonarQube report, test report, architecture documents, traceability matrix |
| Release | 26 Dec | `v1.0.0`, merged into `main` with a merge commit; demo video |
| Submission | 27 Dec 23:59 | Submission document and upload on Teams |

The date of the in-class demonstration and defense has not been announced yet.

### 2.3 Tasks

| Task | Owner | Issue / PR | Estimate |
|---|---|---|---|
| US-04 Profile endpoint | Çağrı | #62 | 4 h |
| US-04 Public profile and collection page | Çağrı | #63 | 4 h |
| US-05 Conversation and message endpoints | Berke | #72/#199 | 6 h |
| US-05 Inbox and conversation pages | Berke | #73/#200 | 5 h |
| US-09 Offer endpoints and status changes | Ata | #76 | 8 h |
| US-09 Make offer form and offers list | Ata | #78 | 5 h |
| API tests for the acceptance criteria of US-04, US-05, US-09 | Kemal | #84, #85, #86 | 9 h |
| SonarQube analysis in CI | Çağrı | #187 | 5 h |
| SonarQube and technical-debt report | Çağrı | #188 | 4 h |
| End-to-end test setup with Playwright | Kemal | #189 | 6 h |
| End-to-end tests of US-04, US-05, US-09 | Kemal | #190 | 5 h |
| Integration and end-to-end test report | Kemal | #191 | 4 h |
| "1 models" on the portfolio card | Ata | #192 | 1 h |
| Module dependency rules in CI (TD-4) | Berke | #193/#201 | 3 h |
| Architecture documents aligned with the final release | Berke | #194 | 4 h |
| Backlog and traceability matrix | Elif | #195 | 3 h |
| Final release process records | Feyza | #196 (this document) | 3 h |
| Live demonstration and architectural defense | Berke | #197 | 6 h |
| Release `v1.0.0` and final submission | Berke | #198 | 4 h |
| Product Owner acceptance of US-04, US-05, US-09 | Elif | #7, #8, #24 | – |

### 2.4 Decisions taken during planning

- The scope is the stories that were moved from Sprint 3 (US-04, US-05, US-09) and the four course deliverables of the final submission; no new stories are added.
- US-05 (#72, #73) moved from Kemal to Berke on 17 December, so that Kemal can focus on the end-to-end tests, the API tests, and the test report. Kemal keeps the US-05 API tests (#85).
- Stand-ups are not collected in the team chat; the stand-up log is written from the GitHub activity of each day (pull requests, commits, reviews, and issues). A day without activity has no row.
- The static analysis uses SonarQube Cloud, which is free for public repositories, and runs in the CI pipeline on every pull request.
- The end-to-end tests run with Playwright against the system started with `docker compose up`, in a separate CI job.
- The release pull request (`develop` → `main`) is merged only with **Create a merge commit**.

## 3 Stand-up Log

Written from the GitHub activity of each day.

| Date | Member | Done | Next | Blockers |
|---|---|---|---|---|
| 2026-12-15 | Berke | Opened the "Final" milestone and the final-release issues (#187–#198), assigned their owners, and moved US-04, US-05, US-09 and their tasks to the milestone; closed the Sprint 2 and Sprint 3 milestones | US-05 endpoints (#72) | None |
| 2026-12-17 | Berke | Took over US-05 (#8, #72, #73); opened the messaging endpoints (#199), the inbox and conversation pages (#200), and the module dependency check in CI (#201) | Reviews of the Wave 1 pull requests; architecture documents (#194) | None |

## 4 Impediment Log

| ID | Date | Impediment | Owner | Action | Status |
|---|---|---|---|---|---|
| I-1 | 2026-12-17 | No work started on GitHub on 15 and 16 December; the infrastructure phase moved from 15 – 17 December to 17 – 19 December | Feyza | The timeline was moved by two days; the feature freeze (24 December) and the submission (27 December) did not change | Open |
