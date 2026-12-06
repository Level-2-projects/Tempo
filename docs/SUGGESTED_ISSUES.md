# Tempo - Suggested GitHub Issues

Copy each title into a new GitHub Issue. Labels in brackets. Ordered by priority.

## EPIC-06: Security and Quality (do first)
> Done in code: items 1, 2, 3 and 5 (CSRF, secret key, debug off, rename). Close US-23, US-24, US-25 and US-27 on GitHub.
1. **Add CSRF protection to all POST forms** [security, high] - every form posts without a token today. Use Flask-WTF `CSRFProtect` or a session token checked in a `before_request`.
2. **Require a real SECRET_KEY** [security, high] - the app falls back to `dev-change-me`. Fail to start in production when `TEMPO_SECRET` is not set.
3. **Turn off `debug=True` in `run.py` for production** [security, high] - use an environment variable.
4. **Rate-limit login attempts** [security, medium] - block repeated failures per email/IP for a few minutes.
5. **Rename leftovers from FlowGuard** [chore, low] - env var `FLOWGUARD_SECRET`, file `flowguard.sqlite`, demo email `demo@flowguard.dev`. Keep a fallback so old databases still open.
6. **Add tests for the extra features** [testing, medium] - CSV content, Arabic RTL rendering, workload-limit edit, simulator edge cases, cycle detection through the UI. Add a coverage report.

## EPIC-07: Team Collaboration
7. **Task comments** [feature, medium] - short thread per task, shown on the edit page and card.
8. **Invite by link or code** [feature, medium] - today the manager adds a registered user by email; let people join with a project code.
9. **Notifications for late and near-critical tasks** [feature, medium] - in-app badge first, e-mail later.
10. **Activity log** [feature, low] - who changed what status/duration and when (also feeds actual-vs-planned).

## EPIC-08: Smarter Planning
11. **Skill tags for reassignment** [feature, medium] - suggest people who can do the task, not just who is free.
12. **More dependency types** [feature, low] - Start-to-Start and Finish-to-Finish.
13. **Learn estimation bias** [feature, low] - compare each member's planned vs actual days and adjust the success-chance simulation.
14. **Task templates / copy project** [feature, low] - start a new project from an old one.

## EPIC-09: UX and Delivery
15. **Mobile layout (390 px) and RTL polish** [ui, medium] - test every screen in Arabic and on phone width.
16. **Accessibility pass** [ui, medium] - keyboard drag alternative on the Board, contrast check, aria labels on charts.
17. **Finish the Figma prototype** [design, high] - build frames from `docs/ui-ux/screens/`, wire click-through, set sharing to "Anyone with the link", paste the URL in `FIGMA_LINK.md`.
18. **Deployment guide** [docs, medium] - run with gunicorn, a persistent database folder, and a free host (Render / PythonAnywhere).
19. **Database backup and migrations** [chore, low] - export script and a simple schema-version table.
