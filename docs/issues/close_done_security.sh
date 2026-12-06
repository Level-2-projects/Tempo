#!/usr/bin/env bash
# Closes the four security/rename issues that are now done. Run from docs/issues/
REPO="Level-2-projects/FlowGuard"
gh issue close 29 --repo "$REPO" --reason completed --comment "Done: every POST form gets a hidden csrf_token and the Board fetch sends X-CSRF-Token. Tests: TC-31."
gh issue close 30 --repo "$REPO" --reason completed --comment "Done: TEMPO_ENV=production refuses to start without TEMPO_SECRET. Tests: TC-32."
gh issue close 31 --repo "$REPO" --reason completed --comment "Done: debug is off by default; TEMPO_DEBUG=1 turns it on (see run.py and README)."
gh issue close 33 --repo "$REPO" --reason completed --comment "Done: database is tempo.sqlite (old flowguard.sqlite still opens), demo email is demo@tempo.dev, CSV file is tempo-project-N.csv."
