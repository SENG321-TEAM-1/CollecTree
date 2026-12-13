# Sprint 3 Process Records

| Field | Value |
|---|---|
| Sprint | 3 — MVP, CI pipeline, and unit tests |
| Dates | 2026-11-30 to 2026-12-14 |
| Owner (Accountable) | Feyza Sayar — Scrum Master and Agile Process Coach |

## 1 Sprint 2 Retrospective Actions

The actions agreed in the Sprint 2 retrospective ([sprint-2.md](sprint-2.md), section 5) and their status in Sprint 3.

| Action | Owner | Status |
|---|---|---|
| Post the stand-up in the team chat before 21:00; Feyza reminds the members who have not posted by 20:00 | Feyza, everyone | Not met: most stand-ups were not posted in the chat, so the log was completed from the GitHub activity of each day |
| Review the pull requests that need your code owner approval within one day; tell the team when you cannot | Elif, Berke | Partly met: the architecture and implementation reviews came within a day, but the test reviews of #149, #153, #154, and #167 waited up to five days (I-2) |
| Check a pull request against its issue and the review checklist before asking for a review | Everyone | Met: every merged pull request links its issue, and all but one (#171) fill in the pull request template |
| Split the implementation into small pull requests per user story, so that reviews stay short | Ata, Berke | Met: every story has separate backend and frontend pull requests; 31 pull requests were merged into `develop` |

## 2 Sprint 3 Planning

**Sprint goal:** Deliver a working MVP of the main collector journey (register → log in → add a model → see the collection with market prices → see the portfolio value), started with one `docker compose up` command, with a GitHub Actions CI pipeline and at least 50% unit-test coverage.

### 2.1 Scope

Approved by the Product Owner (Elif) on 2026-12-01.

| Scope | User stories | Story points |
|---|---|---|
| MVP (must) | US-01 Registration (#4), US-06 Login (#21), US-02 Add item (#5), US-07 Remove item (#22), US-10 Edit item (#107), US-08 Market price tracking (#23), US-03 Portfolio (#6) | 27 |
| If time allows | US-04 Social discovery (#7) | 5 |
| Final release | US-05 Direct messaging (#8), US-09 Offers (#24) | 16 |

### 2.2 Timeline

| Phase | Dates | Work |
|---|---|---|
| Phase 0: shared skeleton | 30 Nov – 2 Dec | Backend and frontend skeletons, database schema, Docker Compose, CI pipeline, test infrastructure |
| Wave 1 | 3 – 6 Dec | Registration, login, add item, price provider |
| Wave 2 | 6 – 10 Dec | Remove item, edit item, daily price job, portfolio |
| Feature freeze | 12 Dec 23:59 | After this, only bug fixes |
| Release | 13 Dec | `v0.3.0-sprint3`, merged into `main` with a merge commit |
| Submission | 14 Dec | Submission document and upload |

### 2.3 Tasks

| Task | Owner | Issue / PR |
|---|---|---|
| Backend skeleton and the `core` module | Berke | #141/#148 |
| Database schema migration and catalogue seed | Berke | #142/#149 |
| Frontend skeleton | Ata | #143 |
| Docker Compose and Dockerfiles | Çağrı | #144 |
| CI pipeline (tests, coverage, frontend build, Docker smoke test) | Çağrı | #145 |
| Backend test infrastructure | Kemal | #146 |
| Sprint 3 process records | Feyza | #147 (this document) |
| US-01 Registration: endpoint, page | Berke | #52, #53 |
| US-06 Login: endpoints, page | Çağrı | #57, #59 |
| US-02 Add item: endpoints, form | Ata | #74, #75 |
| US-07 Remove item: endpoint, remove action | Feyza | #60, #67 |
| US-10 Edit item: endpoint, edit screen | Berke | #150, #151 |
| US-08 Market prices: price provider, daily price job and price history | Berke | #54, #55 |
| US-03 Portfolio: endpoints, dashboard | Elif | #70, #71 |
| API tests for the acceptance criteria of US-01, US-06, US-02, US-07, US-08, US-03, US-10 | Kemal | #77, #79, #80, #81, #82, #83, #152 |
| MVP scope and Product Owner acceptance | Elif | – |
| Individual contributions and Sprint 3 submission | Berke | – |

### 2.4 Decisions taken during planning

- The MVP covers the stories of priority 1 to 3; US-04 is added only if Wave 2 finishes on time, and US-05 and US-09 move to the final release.
- The rules that need pending offers (BR-05, BR-18) are still checked in the code and tested; until offers exist, the check always finds no pending offer.
- The CI pipeline fails when the test coverage of the backend is below 50%, from the first day of the sprint.
- The release pull request (`develop` → `main`) is merged only with **Create a merge commit**; the ruleset of `main` allows only merge commits.
- Feature work stops on 12 December at 23:59, so that the last two days are only for bug fixes, the release, and the submission.
- The implementation of US-10 moved from Elif to Berke; Elif keeps the portfolio and the Product Owner acceptance.

## 3 Stand-up Log

Every member posts a written stand-up in the team chat by 21:00. The Scrum Master copies them here. When a member did not post one, the row is completed from that member's GitHub activity on that day (issues, pull requests, reviews, and commits).

| Date | Member | Done | Next | Blockers |
|---|---|---|---|---|
| 2026-11-30 | Berke | Created the Sprint 3 milestone and the Phase 0 issues #141–#147; opened the backend skeleton pull request #148 and the database schema pull request #149 | Start the registration endpoint (#52) after the review of #148 | Waiting for the code owner review of #148 and #149 |
| 2026-12-01 | Berke | Added the 24 MVP issues to the Sprint 3 milestone and moved them to To Do on the board | Rebase #149 onto `develop` after #148 is merged; start the registration endpoint (#52) | Waiting for the code owner review of #148 and #149 |
| 2026-12-01 | Elif | Approved the Sprint 3 MVP scope; opened the US-10 tasks #150, #151, and #152 | Check the story pull requests against the acceptance criteria; start the portfolio endpoints (#70) | None |
| 2026-12-01 | Feyza | Created the Sprint 3 process records | Add the stand-ups every evening | None |
| 2026-12-01 | Ata | Opened and merged the frontend skeleton (#156); reviewed #148, #149, #153, #154, #155, #158, and #159; opened the add item form pull request (#160) | Implement the add item endpoints (#74) after the backend skeleton is merged | Waiting for the backend skeleton (#148) |
| 2026-12-01 | Kemal | Approved the backend skeleton (#148); opened the test infrastructure branch | Set up the test infrastructure (#146) | None |
| 2026-12-01 | Berke | Opened the registration endpoint (#153), the price provider (#154), and the daily price job (#155); opened and merged the registration page (#158) and the edit item screen (#159); reviewed the frontend skeleton (#156) and the process records (#157) | Merge the backend skeleton (#148) and rebase the stacked pull requests onto `develop` | Waiting for the code owner review of #148 |
| 2026-12-01 | Çağrı | No stand-up posted and no activity on GitHub | – | – |
| 2026-12-02 | Çağrı | No stand-up posted and no activity on GitHub | – | – |
| 2026-12-03 | Berke | Merged the backend skeleton (#148); rebased the database schema (#149) and the stacked pull requests onto `develop`; opened the portfolio history chart (#161); approved the add item form (#160) | Merge #149 after the code owner review; move #153, #154, and #155 onto `develop` | Waiting for the review of #149 |
| 2026-12-03 | Ata | Merged the add item form (#160); approved #149 again after the rebase and approved #161; opened the catalogue search and add item endpoints (#162) | Apply the review of #162 | #162 waits for #149 |
| 2026-12-03 | Feyza | Opened the stand-ups of 1 and 2 December (#163) | Add the stand-ups every evening | None |
| 2026-12-03 | Elif | No activity on GitHub | Build the portfolio dashboard (#71); check #162 against the acceptance criteria of US-02 | None |
| 2026-12-03 | Kemal | No activity on GitHub | Review the database tests of #149; add the test fixtures (#146) | None |
| 2026-12-03 | Çağrı | No activity on GitHub | Push the CI pipeline (#145) and the Docker Compose setup (#144) | – |
| 2026-12-04 | Berke | Rebased the portfolio history chart (#161) onto `develop`; reviewed and approved the Docker Compose setup (#164), the CI pipeline (#165), the login page (#166), and the stand-ups (#163); asked for one fix in #162 | Merge #149 after the code owner review | Waiting for the review of #149 |
| 2026-12-04 | Ata | Approved #161 again after the rebase | Fix the purchase date check of #162 | None |
| 2026-12-04 | Elif | Checked the add item endpoints (#162) against the acceptance criteria of US-02 and corrected the price rule of #5 | Build the portfolio dashboard (#71) | Waiting for #161 |
| 2026-12-04 | Feyza | Merged the stand-ups of 1 and 2 December (#163) | Add the stand-ups every evening | None |
| 2026-12-04 | Kemal | No activity on GitHub | Review the database tests of #149 | None |
| 2026-12-04 | Çağrı | Opened and merged the Docker Compose setup (#164) and the CI pipeline (#165); made the CI checks required on `develop` and `main`; opened the login page (#166) | Implement the login endpoints (#57) after #149, #153, and #162 are merged | None |
| 2026-12-05 | Kemal | Approved the database tests and the seed tests (#149) | Review the tests of #153, #154, and #167; add the test fixtures (#146) | None |
| 2026-12-05 | Berke | No activity on GitHub | Merge #149 and #161; move #153, #154, #155, and #162 onto `develop` | None |
| 2026-12-05 | Elif | No activity on GitHub | Build the portfolio dashboard (#71) | None |
| 2026-12-05 | Feyza | No activity on GitHub | Add the stand-ups of 3 to 5 December | None |
| 2026-12-05 | Ata | No activity on GitHub | Fix the purchase date check of #162 | None |
| 2026-12-05 | Çağrı | No activity on GitHub | Merge the login page (#166) | None |
| 2026-12-06 | Berke | Merged the database schema (#149) and the portfolio history chart (#161); moved #153, #154, and #155 onto `develop`; opened the pending-offer checks (#167); approved #162, #168, and #170 | Merge #153, #154, and #167 after the test reviews; open the update item endpoint (#150) | Waiting for the test reviews of #153, #154, and #167 |
| 2026-12-06 | Ata | Fixed the purchase date check of #162 and merged it; approved #153 and #167; opened the collection list task (#169) | Implement the collection list endpoint (#169) after #153 is merged | #169 waits for #153 |
| 2026-12-06 | Elif | Opened and merged the portfolio dashboard (#168); approved #153; moved the collection list out of #62 into #169 | Implement the portfolio endpoints (#70) after #155 is merged | Waiting for #155 |
| 2026-12-06 | Feyza | Opened and merged the stand-ups of 3 to 5 December (#170) | Implement the delete item endpoint (#60) | Waiting for #167 |
| 2026-12-06 | Kemal | No activity on GitHub | Review the tests of #153, #154, and #167; add the test fixtures (#146) | None |
| 2026-12-06 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-07 | Berke | No activity on GitHub | Merge #153, #154, and #167 after the test reviews | Waiting for the test reviews of #153, #154, and #167 |
| 2026-12-07 | Ata | No activity on GitHub | Implement the collection list endpoint (#169) | Waiting for #153 |
| 2026-12-07 | Elif | No activity on GitHub | Implement the portfolio endpoints (#70) | Waiting for #155 |
| 2026-12-07 | Feyza | No activity on GitHub | Implement the delete item endpoint (#60) | Waiting for #167 |
| 2026-12-07 | Kemal | No activity on GitHub | Review the tests of #153, #154, and #167 | None |
| 2026-12-07 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-08 | Kemal | Approved the tests of #153, #154, and #167; opened the backend test infrastructure (#171) | Apply the review of #171 | None |
| 2026-12-08 | Berke | No activity on GitHub | Merge #153 and #167; resolve the conflict of #154; open the update item endpoint (#150) | None |
| 2026-12-08 | Ata | No activity on GitHub | Implement the collection list endpoint (#169) | Waiting for #153 |
| 2026-12-08 | Elif | No activity on GitHub | Implement the portfolio endpoints (#70) | Waiting for #155 |
| 2026-12-08 | Feyza | No activity on GitHub | Implement the delete item endpoint (#60) | Waiting for #167 |
| 2026-12-08 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-09 | Berke | No activity on GitHub | Merge #153 and #167; resolve the conflict of #154; open the update item endpoint (#150) | None |
| 2026-12-09 | Ata | No activity on GitHub | Implement the collection list endpoint (#169) | Waiting for #153 |
| 2026-12-09 | Elif | No activity on GitHub | Implement the portfolio endpoints (#70) | Waiting for #155 |
| 2026-12-09 | Feyza | No activity on GitHub | Implement the delete item endpoint (#60) | Waiting for #167 |
| 2026-12-09 | Kemal | No activity on GitHub | Apply the review of #171 | None |
| 2026-12-09 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-10 | Berke | Merged the registration endpoint (#153) and the pending-offer checks (#167); resolved the conflict of #154 with `develop`; opened the update item endpoint (#172); asked for changes in #171 | Merge #154 and #172; move #155 onto `develop` | Waiting for the reviews of #154 and #172 |
| 2026-12-10 | Ata | Approved #154 and #172; opened the collection list endpoint (#173) | Apply the review of #173 | None |
| 2026-12-10 | Kemal | Merged `develop` into #171 and restored the addItem tests with the Istanbul date; approved the tests of #154 and #172 | Finish the test fixtures (#171) | None |
| 2026-12-10 | Elif | No activity on GitHub | Implement the portfolio endpoints (#70) | Waiting for #155 |
| 2026-12-10 | Feyza | No activity on GitHub | Implement the delete item endpoint (#60) | None |
| 2026-12-10 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-11 | Berke | Merged the price provider adapter (#154) and the update item endpoint (#172); approved the portfolio endpoints (#174) and the collection list endpoint (#173); moved #155 onto `develop` after #174; asked for changes in #171; closed #151 because the edit screen already works with the real backend | Merge #155 after the test review; review the pull requests before the feature freeze | Waiting for the test review of #155 |
| 2026-12-11 | Ata | Applied the review of the collection list endpoint (#173) and merged it; approved #155 | Review the pull requests before the feature freeze | None |
| 2026-12-11 | Elif | Opened and merged the portfolio endpoints (#174) | Check the portfolio page against the real backend | None |
| 2026-12-11 | Feyza | Prepared the stand-ups of 6 to 10 December on a new branch | Implement the delete item endpoint (#60) and the remove action of the collection page (#67) | None |
| 2026-12-11 | Kemal | No activity on GitHub | Restore the backend README in #171 and add the price provider fixture | None |
| 2026-12-11 | Çağrı | No activity on GitHub | Merge the login page (#166); implement the login endpoints (#57) | None |
| 2026-12-12 | Berke | Approved the login endpoints (#176), the Docker run guide (#178), the stand-ups of 6 to 10 December (#175), the delete item endpoint (#179), the remove action (#180), the test infrastructure (#171), and the acceptance tests (#181); merged the daily price job and the price history endpoint (#155); closed US-01 (#4) and US-08 (#23) after their acceptance tests passed | Open the Sprint 3 release pull request; record the demo video on the release commit | None |
| 2026-12-12 | Çağrı | Merged the login page (#166); opened and merged the login and current user endpoints (#176); opened #177 and merged the guide for running CollecTree with Docker (#178) | Close US-06 (#21) | None |
| 2026-12-12 | Feyza | Opened and merged the stand-ups of 6 to 10 December (#175); opened and merged the delete item endpoint (#179) and the remove action of the collection page (#180); closed US-07 (#22); opened the stand-ups of 11 December (#182) | Merge the stand-ups of 11 December (#182); add the stand-ups of 12 December | None |
| 2026-12-12 | Kemal | Approved the tests of #155; merged the backend test infrastructure (#171); opened and merged the acceptance tests of the Sprint 3 stories (#181), which closed the test tasks #77, #79, #80, #81, #82, #83, and #152 | Report the test coverage of the release commit | None |
| 2026-12-12 | Elif | Approved #155; closed US-03 (#6) and US-10 (#107) after their acceptance tests passed | Review the Sprint 3 release | None |
| 2026-12-12 | Ata | Approved the login endpoints (#176); closed US-02 (#5) after its acceptance tests passed | Review the Sprint 3 release | None |
| 2026-12-13 | Berke | Approved the stand-ups of 11 and 12 December (#182, #183); opened the Sprint 3 review, retrospective, RACI, and contributions (#184) and merged it after the review | Open the release pull request and publish `v0.3.0-sprint3`; record the demo video on the release commit; prepare the submission | None |
| 2026-12-13 | Feyza | Merged the stand-ups of 11 December (#182); opened and merged the stand-ups of 12 December (#183) | Close the process records task (#147) with the stand-ups of 13 December | None |
| 2026-12-13 | Elif | Approved the Sprint 3 review and retrospective (#184) | Plan US-04, US-05, and US-09 for the final release | None |
| 2026-12-13 | Çağrı | Closed US-06 (#21) after its acceptance tests passed | Plan the SonarQube analysis for the final release | None |
| 2026-12-13 | Kemal | No activity on GitHub | Plan the integration and end-to-end test report for the final release | None |
| 2026-12-13 | Ata | No activity on GitHub | Review the Sprint 3 release | None |

## 4 Impediment Log

| ID | Date | Impediment | Owner | Action | Status |
|---|---|---|---|---|---|
| I-1 | 2026-12-03 | The Docker Compose setup (#144) and the CI pipeline (#145), planned for 2 December, have not started on GitHub; every pull request depends on the CI pipeline | Çağrı | Berke asked Çağrı to push both branches on 3 December; both were merged on 4 December (#164, #165) and the CI checks became required on `develop` and `main` | Closed |
| I-2 | 2026-12-04 | The database schema (#149) waited for the review of the backend tests from 3 December; #153, #154, #155, and #162 depended on it | Kemal | Berke asked Kemal to review #149 on 4 December; Kemal approved it on 5 December and #149 was merged on 6 December | Closed |
| I-3 | 2026-12-06 | The collection list endpoint (`listUserItems`) was planned in #62 (US-04), which is outside the Sprint 3 MVP, but the collection page, the edit screen, and the portfolio table of the MVP need it | Ata | Elif moved it out of #62 into the new task #169 on 6 December; Ata opened the endpoint (#173) on 10 December and merged it on 11 December | Closed |
| I-4 | 2026-12-10 | The login page (#166) has been approved since 4 December but is not merged, and the login endpoints (#57) have not started; the MVP journey needs login | Çağrı | Berke asked Çağrı to merge #166 and start #57 and prepared the tested code of #57; Çağrı merged #166 and the login endpoints (#176) on 12 December | Closed |

## 5 Sprint 3 Review and Retrospective

Prepared by Berke on 2026-12-13 from the GitHub records of the sprint and reviewed in the pull request of this update. As in Sprint 2, there is no presentation at the end of the sprint; the sprint work is submitted.

### Delivered

| Course deliverable | Result | Owner |
|---|---|---|
| (1) First working version of the MVP | Done: all 7 MVP stories (27 story points) work end to end: registration, login, add item, remove item, edit item, market prices with price history, and the portfolio with its daily chart. The system starts with `docker compose up --build`. Each story was closed after its acceptance tests passed (#181) | Elif (scope and acceptance), story owners (see 2.3) |
| (3) GitHub Actions CI pipeline with at least 50% unit-test coverage | Done: five required checks on `develop` and `main` since 4 December (`backend-tests`, `frontend-build`, `docker-smoke`, `validate-openapi`, `render-mermaid`). On 13 December: 221 backend tests pass, total coverage 99%, coverage of the unit tests alone 81%; the job fails below 50% | Çağrı (pipeline), Kemal (tests) |
| Release | `v0.3.0-sprint3`, merged from `develop` into `main` with a merge commit | Berke |

### Not delivered

- US-04 Social discovery (#7) was planned "if time allows"; Wave 2 finished on 12 December instead of 10 December, so US-04 moves to the final release, as agreed in planning (2.4). US-05 and US-09 stay in the final release.
- The eBay run of 1 December updated the price of 18 of the 40 catalogue models; the other 22 keep their seed price. Better search keywords move to the final release.

### What went well

- The CI pipeline with the 50% coverage gate was required from 4 December, so every later pull request was tested, built, and started with Docker before it was merged.
- Every acceptance criterion of the 7 stories has an API test (#181), and each story was closed only after its tests passed.
- The work was split into small pull requests: 31 pull requests were merged, each with a review, and no change reached `develop` without one.
- The feature freeze on 12 December left one day for the release and the submission.

### What did not go well

- Phase 0 was late: the Docker Compose setup and the CI pipeline, planned for 2 December, were merged on 4 December (I-1), and the database schema waited for its test review until 6 December (I-2). The stacked pull requests had to be rebased several times.
- Test reviews were the bottleneck: #153, #154, and #167 waited from 6 to 8 December for the test review.
- Much of the work came at the end: the login endpoints, the remove item story, and the acceptance tests were merged on the day of the feature freeze (I-4).
- On many days members had no activity on GitHub and posted no stand-up.

### Actions for the final release

| Action | Owner |
|---|---|
| Open a draft pull request on the first day of each task, so that blocked work is visible early | Everyone |
| When the QA review of a pull request is not done within one day, the second code owner reviews it | Kemal, Berke |
| Complete the stand-up log every evening from the GitHub activity of the day | Feyza |
| Plan the final deliverables in the first two days: integration and end-to-end test report, SonarQube report, US-04, US-05, and US-09 | Elif, Kemal, Çağrı |
| Keep a feature freeze two days before the final submission | Elif, Berke |

## 6 Sprint 3 RACI

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Deliverable | Elif | Feyza | Berke | Kemal | Çağrı | Ata |
|---|---|---|---|---|---|---|
| MVP scope and Product Owner acceptance | A/R | I | C | C | I | C |
| Backend skeleton, database schema, registration, market prices, edit item | C | I | A/R | C | I | C |
| Frontend skeleton, add item, collection list | C | I | C | C | I | A/R |
| Login | C | I | C | C | A/R | C |
| Remove item | C | A/R | C | C | I | C |
| Portfolio | A/R | I | C | C | I | C |
| Docker Compose and CI pipeline | I | I | C | C | A/R | I |
| Test infrastructure and acceptance tests | C | I | C | A/R | C | I |
| Process records | C | A/R | C | I | I | I |
| Release and Sprint 3 submission | C | C | A/R | C | C | C |
