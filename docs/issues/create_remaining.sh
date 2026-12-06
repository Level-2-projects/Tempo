#!/usr/bin/env bash
# Resume: creates only the last 8 issues, slowly. Run from docs/issues/
set -e
REPO="Level-2-projects/FlowGuard"

u=$(gh issue create --repo "$REPO" --title "US-36 — Copy Project / Templates" --label "could,feature" --body-file new/US-36.md)
echo "created US-36"
sleep 8
u=$(gh issue create --repo "$REPO" --title "EPIC-09 — UX and Delivery" --label "should,epic" --body-file new/EPIC-09.md)
echo "created EPIC-09"
sleep 8
u=$(gh issue create --repo "$REPO" --title "US-37 — Mobile Layout and RTL Polish" --label "should,ui" --body-file new/US-37.md)
echo "created US-37"
sleep 8
u=$(gh issue create --repo "$REPO" --title "US-38 — Accessibility Pass" --label "should,ui" --body-file new/US-38.md)
echo "created US-38"
sleep 8
u=$(gh issue create --repo "$REPO" --title "US-39 — Finish the Figma Prototype" --label "must,design" --body-file new/US-39.md)
echo "created US-39"
sleep 8
u=$(gh issue create --repo "$REPO" --title "US-40 — Deployment Guide" --label "should,docs" --body-file new/US-40.md)
echo "created US-40"
sleep 8
u=$(gh issue create --repo "$REPO" --title "US-41 — Database Backup and Migrations" --label "could,chore" --body-file new/US-41.md)
echo "created US-41"
sleep 8
