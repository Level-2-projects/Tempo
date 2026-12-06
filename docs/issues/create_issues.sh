#!/usr/bin/env bash
# Run from docs/issues/ after:  gh auth login
set -e
REPO="Level-2-projects/FlowGuard"   # change to Level-2-projects/Tempo if you renamed the repo

# 1) labels
gh label create "chore" --repo "$REPO" --force >/dev/null
gh label create "design" --repo "$REPO" --force >/dev/null
gh label create "docs" --repo "$REPO" --force >/dev/null
gh label create "epic" --repo "$REPO" --force >/dev/null
gh label create "feature" --repo "$REPO" --force >/dev/null
gh label create "security" --repo "$REPO" --force >/dev/null
gh label create "testing" --repo "$REPO" --force >/dev/null
gh label create "ui" --repo "$REPO" --force >/dev/null

# 2) close the existing issues #1 to #16 with a comment
gh issue close 2 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/auth.py. Tests: TC-01, TC-02 (see docs/TESTING.md). Closing as completed."
gh issue close 3 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/views.py (projects). Tests: TC-03, TC-04 (see docs/TESTING.md). Closing as completed."
gh issue close 4 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/views.py (tasks/add). Tests: TC-05, TC-06 (see docs/TESTING.md). Closing as completed."
gh issue close 5 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/views.py (tasks/edit). Tests: TC-07, TC-08 (see docs/TESTING.md). Closing as completed."
gh issue close 6 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/views.py (tasks/delete). Tests: TC-09 (see docs/TESTING.md). Closing as completed."
gh issue close 8 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/views.py + app/services/cpm.py (cycle check). Tests: TC-10, TC-11 (see docs/TESTING.md). Closing as completed."
gh issue close 9 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/static/charts.js, schedule.html. Tests: TC-12 (see docs/TESTING.md). Closing as completed."
gh issue close 11 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/services/cpm.py. Tests: TC-13, TC-14 (see docs/TESTING.md). Closing as completed."
gh issue close 12 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/services/bottleneck.py. Tests: TC-15, TC-16 (see docs/TESTING.md). Closing as completed."
gh issue close 13 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/services/simulation.py. Tests: TC-17, TC-18 (see docs/TESTING.md). Closing as completed."
gh issue close 15 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: app/services/reassign.py. Tests: TC-19 (see docs/TESTING.md). Closing as completed."
gh issue close 16 --repo "$REPO" --reason completed --comment "Implemented and tested. Code: report.html, /report.csv. Tests: TC-20 (see docs/TESTING.md). Closing as completed."
gh issue close 1 --repo "$REPO" --reason completed --comment "All stories in this epic (US-01 to US-05) are implemented and tested. Closing as completed."
gh issue close 7 --repo "$REPO" --reason completed --comment "All stories in this epic (US-06 and US-07) are implemented and tested. Closing as completed."
gh issue close 10 --repo "$REPO" --reason completed --comment "All stories in this epic (US-08 to US-10) are implemented and tested. Closing as completed."
gh issue close 14 --repo "$REPO" --reason completed --comment "All stories in this epic (US-11 and US-12) are implemented and tested. Closing as completed."

# 3) create new issues (closed ones are closed right after creation)
u=$(gh issue create --repo "$REPO" --title "EPIC-05 — Early Warning & Forecasting" --label "should,epic" --body-file new/EPIC-05.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-13 — Gantt Timeline" --label "should" --body-file new/US-13.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-14 — Real Calendar Dates" --label "should" --body-file new/US-14.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-15 — Near-Critical Tasks" --label "should" --body-file new/US-15.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-16 — Actual vs Planned" --label "should" --body-file new/US-16.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-17 — Success Chance Simulation" --label "should" --body-file new/US-17.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-18 — Risk Score, CSV and Printable Report" --label "should" --body-file new/US-18.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-19 — Kanban Board" --label "could" --body-file new/US-19.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-20 — My Tasks" --label "could" --body-file new/US-20.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-21 — Arabic / English Interface" --label "could" --body-file new/US-21.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "US-22 — Team Page and Per-Project Workload Limit" --label "should" --body-file new/US-22.md)
gh issue close "$u" --repo "$REPO" --reason completed
u=$(gh issue create --repo "$REPO" --title "EPIC-06 — Security and Quality" --label "must,epic" --body-file new/EPIC-06.md)
u=$(gh issue create --repo "$REPO" --title "US-23 — CSRF Protection on All Forms" --label "must,security" --body-file new/US-23.md)
u=$(gh issue create --repo "$REPO" --title "US-24 — Require a Real SECRET_KEY" --label "must,security" --body-file new/US-24.md)
u=$(gh issue create --repo "$REPO" --title "US-25 — Disable debug Mode in Production" --label "must,security" --body-file new/US-25.md)
u=$(gh issue create --repo "$REPO" --title "US-26 — Rate-Limit Login Attempts" --label "should,security" --body-file new/US-26.md)
u=$(gh issue create --repo "$REPO" --title "US-27 — Rename FlowGuard Leftovers" --label "could,chore" --body-file new/US-27.md)
u=$(gh issue create --repo "$REPO" --title "US-28 — Tests for the Extra Features" --label "should,testing" --body-file new/US-28.md)
u=$(gh issue create --repo "$REPO" --title "EPIC-07 — Team Collaboration" --label "should,epic" --body-file new/EPIC-07.md)
u=$(gh issue create --repo "$REPO" --title "US-29 — Task Comments" --label "should,feature" --body-file new/US-29.md)
u=$(gh issue create --repo "$REPO" --title "US-30 — Join a Project by Code or Link" --label "should,feature" --body-file new/US-30.md)
u=$(gh issue create --repo "$REPO" --title "US-31 — Notifications for Late and Near-Critical Tasks" --label "should,feature" --body-file new/US-31.md)
u=$(gh issue create --repo "$REPO" --title "US-32 — Activity Log" --label "could,feature" --body-file new/US-32.md)
u=$(gh issue create --repo "$REPO" --title "EPIC-08 — Smarter Planning" --label "could,epic" --body-file new/EPIC-08.md)
u=$(gh issue create --repo "$REPO" --title "US-33 — Skill Tags for Reassignment" --label "could,feature" --body-file new/US-33.md)
u=$(gh issue create --repo "$REPO" --title "US-34 — More Dependency Types" --label "could,feature" --body-file new/US-34.md)
u=$(gh issue create --repo "$REPO" --title "US-35 — Learn Estimation Bias" --label "could,feature" --body-file new/US-35.md)
u=$(gh issue create --repo "$REPO" --title "US-36 — Copy Project / Templates" --label "could,feature" --body-file new/US-36.md)
u=$(gh issue create --repo "$REPO" --title "EPIC-09 — UX and Delivery" --label "should,epic" --body-file new/EPIC-09.md)
u=$(gh issue create --repo "$REPO" --title "US-37 — Mobile Layout and RTL Polish" --label "should,ui" --body-file new/US-37.md)
u=$(gh issue create --repo "$REPO" --title "US-38 — Accessibility Pass" --label "should,ui" --body-file new/US-38.md)
u=$(gh issue create --repo "$REPO" --title "US-39 — Finish the Figma Prototype" --label "must,design" --body-file new/US-39.md)
u=$(gh issue create --repo "$REPO" --title "US-40 — Deployment Guide" --label "should,docs" --body-file new/US-40.md)
u=$(gh issue create --repo "$REPO" --title "US-41 — Database Backup and Migrations" --label "could,chore" --body-file new/US-41.md)
