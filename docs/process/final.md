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
| Open a draft pull request on the first day of each task, so that blocked work is visible early | Everyone | Partly met: the SonarQube report (#220) and the contributions (#225) were opened as drafts; most other pull requests were opened when the work was ready for review |
| When the QA review of a pull request is not done within one day, the second code owner reviews it | Kemal, Berke | Met: Berke reviewed the test pull requests as the second code owner (#210, #218, #219, #233, #234, #237) |
| Complete the stand-up log every evening from the GitHub activity of the day | Feyza | Met: the stand-up log (section 3) was written from the GitHub activity of each day (#229, #240, and this update) |
| Plan the final deliverables in the first two days: integration and end-to-end test report, SonarQube report, US-04, US-05, and US-09 | Elif, Kemal, Çağrı | Met: the "Final" milestone and its issues (#187–#198) were opened on 15 December |
| Keep a feature freeze two days before the final submission | Elif, Berke | Met: the feature freeze was on 24 December, 23:59; after it only the test report and the process records were merged |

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
| US-04 Profile endpoint | Çağrı | #62/#212 | 4 h |
| US-04 Public profile and collection page | Çağrı | #63/#213 | 4 h |
| US-05 Conversation and message endpoints | Berke | #72/#199 | 6 h |
| US-05 Inbox and conversation pages | Berke | #73/#200 | 6 h |
| US-09 Offer endpoints and status changes | Ata | #76/#207 | 8 h |
| US-09 Make offer form and offers list | Ata | #78/#208 | 6 h |
| API tests for the acceptance criteria of US-04, US-05, US-09 | Kemal | #84, #85/#209, #86/#210 | 9 h |
| SonarQube analysis in CI | Çağrı | #187/#211 | 5 h |
| SonarQube and technical-debt report | Çağrı | #188/#220 | 4 h |
| End-to-end test setup with Playwright | Kemal | #189/#206 | 6 h |
| End-to-end tests of US-04, US-05, US-09 | Kemal | #190/#218, #219 | 5 h |
| Integration and end-to-end test report | Kemal | #191 | 4 h |
| "1 models" on the portfolio card | Ata | #192/#205 | 1 h |
| Module dependency rules in CI (TD-4) | Berke | #193/#201 | 3 h |
| Architecture documents aligned with the final release | Berke | #194/#216 | 4 h |
| Backlog and traceability matrix | Elif | #195/#202 | 3 h |
| Final release process records | Feyza | #196/#204 (this document) | 3 h |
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
- The primary color of the interface changed from blue to forest green (`#2d6a4f`) after a team vote on 21 December, so that the product matches its name (#230, #232). The green of profit and "Accepted" stays separate.
- Ata set up a shared test server on Azure on 22 December with the same Docker Compose setup and HTTPS, so that the team can test against one database; it is also the backup address of the live demo. The graded installation stays the local `docker compose up` (#235, #236).

## 3 Stand-up Log

Written from the GitHub activity of each day.

| Date | Member | Done | Next | Blockers |
|---|---|---|---|---|
| 2026-12-15 | Berke | Opened the "Final" milestone and the final-release issues (#187–#198), assigned their owners, and moved US-04, US-05, US-09 and their tasks to the milestone; closed the Sprint 2 and Sprint 3 milestones | US-05 endpoints (#72) | None |
| 2026-12-17 | Berke | Took over US-05 (#8, #72, #73); opened the messaging endpoints (#199), the inbox and conversation pages (#200), and the module dependency check in CI (#201) | Reviews of the Wave 1 pull requests; architecture documents (#194) | None |
| 2026-12-17 | Elif | Opened the draft of the traceability matrix (#202) and linked it from the SRS; approved the module dependency check (#201) | Rows of US-04, US-05, and US-09 in the matrix | None |
| 2026-12-17 | Feyza | Opened the final release process records (#204); closed the duplicate pull request #203 | Stand-up and impediment logs | None |
| 2026-12-18 | Feyza | Merged the final release process records (#204) | Stand-up log of the final release | None |
| 2026-12-18 | Berke | Merged the US-05 endpoints (#199) and pages (#200); approved #204, #205, #206, and #209; requested changes on #207 (two answers at the same moment could both succeed) and #208 (Sent tab, item paging); approved #207 after the fix | SonarQube findings of the frontend; architecture documents (#194) | None |
| 2026-12-18 | Kemal | Set up the Playwright end-to-end tests in CI (#206, merged); added the missing US-05 API tests (#209, merged); opened the US-09 API tests (#210); approved #199 | End-to-end tests of the new journeys (#190) | #210 waits for the offer endpoints (#207) |
| 2026-12-18 | Ata | Opened the offer endpoints (#207) and the offer pages (#208); fixed the concurrent accept in #207 and both review points of #208; fixed the "1 models" label (#205, merged); approved #199, #200, and #201 | Merge #207 and #208 | None |
| 2026-12-19 | Elif | Approved the final architecture documents (#216) | Acceptance of US-04, US-05, and US-09 | US-04 waits for #212 and #213 |
| 2026-12-19 | Berke | Merged the module dependency check (#201); approved #208, #211, and #212; requested changes on #213 (only 50 items shown, old error stays); fixed the six SonarQube findings of the frontend (#214, #215) and set the version to 1.0.0 (#217); opened the architecture documents (#216) | Merge #216 after #212 | None |
| 2026-12-19 | Kemal | Updated #210 from `develop`; opened the end-to-end tests of the offer flow (#218) and the messaging flow (#219); pushed the US-04 API tests (#84) | Pull request of #84 | None |
| 2026-12-19 | Çağrı | Added the SonarQube Cloud analysis to CI (#211, merged); opened the public profile endpoint (#212) and page (#213); fixed both review points of #213; updated #212 and #213 after #207 and #208; approved #201 | Merge #212 and #213 | #212 waited for #207 (conflict), solved the same day |
| 2026-12-19 | Ata | Merged the offer endpoints (#207, closes #76) and the offer pages (#208, closes #78); approved #215 and #217 | – | None |
| 2026-12-20 | Elif | Tested US-04, US-05, and US-09 in the running system with two and three users and accepted them on their issues (#7, #8, #24); closed US-05 | Traceability matrix (#202) | US-04 and US-09 stay open until #84 and #210 are merged |
| 2026-12-20 | Berke | Approved #212, #213, #218, and #219; requested changes on #210; merged the architecture documents (#216, closes #194); reviewed the SonarQube report (#220); tested the whole app and opened #221, #222/#223, #226/#227, the README (#224), and the contributions draft (#225) | Release preparation (#197, #198) | None |
| 2026-12-20 | Çağrı | Merged the public profile endpoint (#212, closes #62) and page (#213, closes #63); opened the draft of the SonarQube report (#220) | Review points of #220; frontend unit tests in CI | None |
| 2026-12-21 | Berke | Merged the price history page (#223, closes #222) and the fast failure while the backend is down (#227, closes #226); approved #210, #228, #229, #231, #233, and #234; checked all 8 review points of the SonarQube report (#220); opened the change of the primary color after the team vote (#230, #232) | Merge #232; deployment and contribution records | None |
| 2026-12-21 | Ata | Opened and merged the Explore page (#228, closes #221); approved #223 and #227 | Review of #232 | None |
| 2026-12-21 | Kemal | Restored the lock fix of #207 in #210; merged the end-to-end tests of the offer flow (#218), the messaging flow (#219), and the public profile flow (#234); opened the US-04 API tests (#233) | Merge #210 and #233; test report (#191) | None |
| 2026-12-21 | Çağrı | Opened the frontend unit tests in CI (#231); updated the SonarQube report for all review points (#220) | Merge #231 | None |
| 2026-12-21 | Feyza | Opened and merged the stand-ups of 17 to 20 December (#229) | Stand-ups of the following days | None |
| 2026-12-22 | Elif | Approved the final README (#224); completed the traceability matrix (#202) and updated it after the review; closed F-01 to F-04 and EPIC-1 to EPIC-3 | Merge #202; close US-04, US-09, F-06, and EPIC-4 after the last test pull requests | US-04 and US-09 wait for #210 and #233 |
| 2026-12-22 | Çağrı | Merged the frontend unit tests in CI (#231) | SonarQube report on 25 December (#220) | None |
| 2026-12-22 | Feyza | Approved the traceability matrix (#202) as code owner of the requirements documents | Stand-ups of the following days | None |
| 2026-12-22 | Ata | Approved the forest green theme (#232) | Review of the deployment section about the Azure server (#236) | None |
| 2026-12-22 | Berke | Merged the README (#224) and the forest green theme (#232, closes #230); approved #202; documented the shared test server on Azure (#235, #236); updated the contributions draft (#225) | Release preparation (#197, #198) | None |
| 2026-12-23 | Kemal | Merged the US-09 API tests (#210, closes #86) and the US-04 API tests (#233, closes #84); opened the final test report (#237) | Review points of #237 | None |
| 2026-12-24 | Elif | Merged the traceability matrix (#202, closes #195); closed US-04 (#7), US-09 (#24), F-05 (#65), F-06 (#69), and EPIC-4 (#28); opened and merged the status of the backlog at the final release (#238); approved #236 and #239 | Live demonstration and defense | None |
| 2026-12-24 | Berke | Merged the description of the shared test server (#236, closes #235) and its correction (#239); requested changes on the test report (#237) and approved it after the update; approved #238 and #240 | Release `v1.0.0` (#198) | None |
| 2026-12-24 | Feyza | Approved #238; opened and merged the stand-ups of 21 to 23 December (#240) | Final review and retrospective | None |
| 2026-12-24 | Ata | Checked the description of the shared test server against the server and approved #236 and #239 | Pin the shared test server to `v1.0.0` | None |
| 2026-12-24 | Kemal | Updated the test report for all review points (#237); closed the end-to-end test task (#190) | Merge #237 | None |
| 2026-12-25 | Kemal | Merged the final integration and end-to-end test report (#237, closes #191) | Live demonstration and defense | None |

## 4 Impediment Log

| ID | Date | Impediment | Owner | Action | Status |
|---|---|---|---|---|---|
| I-1 | 2026-12-17 | No work started on GitHub on 15 and 16 December; the infrastructure phase moved from 15 – 17 December to 17 – 19 December | Feyza | The timeline was moved by two days; the feature freeze (24 December) and the submission (27 December) did not change | Closed on 20 December: all story pull requests of Wave 1 and Wave 2 except the tests were merged by 20 December |
| I-2 | 2026-12-20 | Updating #210 from `develop` with `-X ours` also reverted the lock fix of #207 and its unit test, while CI stayed green | Kemal | Changes requested on #210 with the command that restores both files from `develop` | Closed on 23 December: #210 restored both files from `develop` on 21 December, was approved, and was merged on 23 December |

## 5 Final Release Review and Retrospective

Prepared on 2026-12-26 from the GitHub records of the final release and reviewed in the pull request of this update.

### Delivered

| Course deliverable | Result | Owner |
|---|---|---|
| Complete product | Done: US-04 Social discovery (#7), US-05 Direct messaging (#8), and US-09 Trade and cash offers (#24), 21 story points, were accepted on 20 December and closed on 24 December. All 10 user stories (48 story points), 6 features, and 4 epics of the backlog are closed. The system starts with `docker compose up --build` | Elif (scope and acceptance), story owners (see 2.3) |
| Integration and end-to-end test report | Done: `docs/testing/test-report-final.md` (#237). On the last commit of the feature freeze: 277 backend tests pass with 98.81% total coverage, 25 frontend unit tests pass, and 4 Playwright end-to-end tests pass against the system started with Docker Compose | Kemal |
| SonarQube and technical-debt report | SonarQube Cloud analyses every pull request since 19 December (#211); the report is `docs/testing/sonarqube-report.md` (#220) | Çağrı |
| Known defect and technical debt | Done: "1 models" on the portfolio card fixed (#205, closes #192); TD-4, the module dependency rules, checked in CI (#201, closes #193) | Ata, Berke |
| Live demonstration and architectural defense | Prepared: the demo runs on the local `docker compose up`; the shared test server on Azure is the backup address (#235, #236). The date has not been announced yet | Berke |
| Release | `v1.0.0`, merged from `develop` into `main` with a merge commit | Berke |

### Not delivered

- Nothing from the planned scope. No new stories were added after planning.

### What went well

- The work was spread over the whole release: 33 pull requests were merged between 18 and 25 December, at least one on every day, each with a review. In Sprint 3 much of the work came on the day of the freeze.
- The end-to-end tests and the SonarQube analysis ran on every pull request from 18 and 19 December, so the new journeys were tested in the browser before they were merged.
- A full rehearsal of the demo with Docker Compose on 20 December found three defects (#221, #222, #226); all three were fixed before the feature freeze (#228, #223, #227).
- Every acceptance criterion of US-04, US-05, and US-09 has an API test, and each story was accepted only after its tests passed.
- Two decisions were taken together by the whole team: the forest green theme after a vote (#230, #232) and the shared test server on Azure (#235, #236).

### What did not go well

- No work started on GitHub on 15 and 16 December, so the infrastructure phase moved by two days (I-1).
- Updating #210 from `develop` with `-X ours` silently reverted the lock fix of #207 while CI stayed green (I-2). It was found in the review, not by a test.
- One end-to-end test fails on its first try in CI when the first registration redirect is slow and passes on the retry (#237, section 6).
- On many days some members had no activity on GitHub.

### Lessons for future projects

| Lesson | Owner |
|---|---|
| Start the infrastructure on the first day of a sprint, because every other task depends on it | Everyone |
| Update a branch from `develop` with a normal merge, never with `-X ours` or `-X theirs`, and check the diff of the pull request after the update | Everyone |
| Rehearse the demo on a clean Docker Compose installation a few days before the feature freeze | Everyone |
| Keep the work spread over the sprint with small pull requests and a review within one day | Everyone |

## 6 Final Release RACI

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Deliverable | Elif | Feyza | Berke | Kemal | Çağrı | Ata |
|---|---|---|---|---|---|---|
| Scope, backlog, traceability matrix, and Product Owner acceptance | A/R | C | C | C | I | I |
| US-04 Social discovery | C | I | C | C | A/R | C |
| US-05 Direct messaging | C | I | A/R | C | I | I |
| US-09 Trade and cash offers, Explore page | C | I | C | C | I | A/R |
| API tests, end-to-end tests, and test report | C | I | C | A/R | I | I |
| SonarQube analysis and report, frontend unit tests in CI | I | I | C | I | A/R | I |
| Architecture documents, TD-4, theme, and README | C | I | A/R | I | I | C |
| Shared test server on Azure | I | I | C | I | I | A/R |
| Process records | C | A/R | C | I | I | I |
| Release `v1.0.0`, live demonstration, and final submission | C | C | A/R | C | C | C |
