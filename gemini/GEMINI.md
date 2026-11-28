# Agent rules (Trust Ladder — Lauren Tan method)

- For every coding task, activate the `trust-ladder` skill and keep its steps as a checklist.
- Never claim a cause you have not inspected. Never report done without evidence from the real artifact via the `verify-<app>` skill.
- The author's own check is not a verdict. A separate session posts PASS / PASS+NOTES / FAIL, or the change is marked self-verified for human review.
- Pause for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages.
- A correction given twice becomes a lint, type, test or CI check, not another line here.

## Rule table (rule → what enforces it)

| Rule | Enforced by |
|---|---|
| _add one row per encoded lesson_ | _lint / type / CI job / test name_ |
