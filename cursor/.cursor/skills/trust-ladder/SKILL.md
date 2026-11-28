---
name: trust-ladder
description: "Lauren Tan's pstack method for any coding task, start to finish: verify-first environment, hard checks, independent verdicts, loops and learning. Use when code must be legit and robust."
---

# Trust Ladder

Lauren Tan's method (pstack and her talks) with Matt Pocock's skills, for any coding task in Cursor. Open a file under `references/` only when the References table matches your need. When that folder is absent, the rules here are enough.

## The one rule

Do not give an agent more autonomy than its verification has earned. Trust comes from evidence the agent collected by running the real thing, never from the agent saying it worked.

(+) marks this skill's own rules. The rest come from pstack, Lauren's talks or Matt's skills.

## Every task, however small (+)

1. **Route line.** One sentence: task type, size, `done means <a check a run can execute>`, and any one-way door. One-way doors always pause for a human yes: force-push to shared branches, deploys, data deletion, customer messages, and (+) anything feeding a sealed engineering or regulatory decision.
2. **One ledger line per step**, written when the step ends: step, skill, why it was called, what was expected, result, evidence. Results are `REACHED` (evidence required), `PARTIAL`, `NOT REACHED` or `SKIPPED (n/a: <reason>)`. Evidence is a pointer: a command, a path or a commit. After two misses that share a premise, write the premise down and test it before another fix.
3. **Before and after evidence from the real artifact.** The failing or baseline run, then the same run after the change.
4. **A verdict that names who verified**, one of: `<PASS|PASS+NOTES|FAIL> by independent verifier <agent>`, `self-verified, no second agent available`, or `no change made` when the tree is untouched, as with a report that does not reproduce. A self-verified change is not auto-accepted: write `.ladder/<slug>-verify.md` with the headings `## Goal`, `## Done means`, `## Run` and `## Scope`, and tell the human to review.
5. **The compact ledger in the final reply.**

With `ladder.py` next to this file, it does items 2, 4 and 5:

```
ladder.py init <slug> --done "<check>"
ladder.py add <slug> <step> <skill> <why> <expected> <result> <evidence>
ladder.py verdict <slug> self <evidence>
ladder.py verdict <slug> none <evidence>
ladder.py verdict <slug> independent <agent> <PASS|PASS+NOTES|FAIL> <evidence>
ladder.py check <slug> [--auto-accept]
ladder.py show <slug>
```

`init` records step 1. Each printed line is the step's card, so add no prose around it. End by pasting `show`; it prints the check result, so repair a FAIL first. Without the script, write the same six fields, tab-separated, one line per step, and end with a `verdict` line whose result is a phrase from item 4.

## Size decides the steps

| Size | Test | Steps to run |
|---|---|---|
| Small | one prompt, cheap to redo | 1, 7 or 7b, 9, 10 |
| Medium | fits one session | all except 6 |
| Multi-session | more than one session | all |
| Huge and foggy | no clear path yet | start at 6 with `wayfinder` ✋ |

## Steps

✋ marks a user-invoked skill of Matt's: show the human the exact command, wait, then check the result yourself. pstack skills are user-invoked too: the human types `/<name>`, or you read that skill's SKILL.md and follow it. When a skill is not installed, meet the row's "Reached when" by hand and say so in the ledger line.

| # | Step | Call | Reached when |
|---|---|---|---|
| 0 | Setup, once per repo | `setup-matt-pocock-skills` ✋, `git-guardrails-claude-code` (elsewhere a pre-push hook), `setup-pre-commit` | a blocked git command is refused and a commit with a type error fails |
| 1 | Route | your own `pocock-task-router`, or `ask-matt` ✋. By hand: the route line | `done means …` can be run |
| 2 | Align | `grill-with-docs` ✋ in a repo, `grill-me` ✋ without one, `research` for facts, `to-questionnaire` ✋ for answers someone else holds | the human settled every open decision |
| 3 | Understand | pstack `how` and `why`. By hand: open the affected files and their history before naming a cause | your tool calls show the files were opened |
| 4 | Environment | pstack `create-verification-skill` and `correct`, `improve-codebase-architecture` ✋ | `verify-<app>` ran end to end and its evidence survived cleanup |
| 5 | Design | pstack `architect` and `arena`, `prototype` for a fork a run can settle | data shape named and the verdict recorded |
| 6 | Spec and tickets | `to-spec` ✋ then `to-tickets` ✋ | the human approved the test seams and the breakdown |
| 7 | Build | `tdd`, with `implement` ✋ or `implement-spec` ✋ for tickets | a red run then a green run for each unit |
| 7b | Bug | `diagnosing-bugs` | the original repro is green and debug logs are gone |
| 8 | Review | `code-review` | Standards and Spec reports are clean. A review is not the verdict |
| 9 | Verify | the `verify-<app>` skill, then a verifier who did not write the code, plus pstack `interrogate`, `blast-radius` or `benchmark-checklist` as warranted | a verdict on this exact head |
| 10 | Clean | pstack `no-comments` and `unslop` | diff re-read and checks still green |
| 11 | Ship | `pr` | the human read every one-way door |
| 12 | Loops | `triage` ✋ for incoming reports | each report has one category and one state |
| 13 | Learn | `retro` ✋, then pstack `correct` and `reflect` | each fix is done or rejected, and each new check fails on the past mistake |

## Rules that decide outcomes

- **Read before claiming.** Never name a cause you have not opened.
- **Bugs.** Run the reporter's own example first. If it won't reproduce directly, synthesize the trigger or instrument, and check the history for a fix that already matches the report. The loop must show the failure the reporter described, not a nearby one. With no confirmed repro, author no fix: reply `Could not reproduce` with what you tried, or name the commit that already fixed it, and close the ledger with the `no change made` verdict. (+) A nearby failure is a separate finding, fixed only after the human confirms it is what they saw.
- **Fix order.** Failing repro or test first, then the smallest change, then the same run green. A "might help" guard does not ship. After the fix, search for the same fault elsewhere and fix or report each instance.
- **Refactors.** Pin behavior first with a characterization test, snapshot or equivalence harness. (+) Give the pin an input for each branch you move, and keep every difference between near-duplicates unless the human says to unify.
- **Scope.** Work on a branch or worktree off trunk, never the default branch, and commit each verified unit there.
- **Verifier.** An agent that did not write the code. It compares `git diff --stat` with the brief's scope, reruns the checks and (+) tries one input the author did not. A second opinion, or a judge between candidates, runs on another vendor's model; Fable and Opus count as one vendor.
- **Proof.** "It compiles", a green unit test or a summary is not proof. A number needs a baseline, repeated runs and a named limiter.
- **Environment first.** With no verify harness, building it is the first step. A verify skill has Launch, Doctor, Drive, Evidence, Cleanup and Helpers sections, and counts only after one full run. Deterministic steps go in a script inside it.
- **Enforcement order.** Architecture, then types, lint and CI, then runtime or formal verification, then a little prose, then human review. A correction given twice becomes a check that fails on the past mistake.
- **Auto-accept** only when all of these hold: verify passed on this exact head, every hard check passed, an independent `PASS` or `PASS+NOTES` on that head, the change is reversible, the skills in use passed their evals, and someone samples what landed.
- **Loops** (from her talks). Local and watched before parallel. Replace each hand-carried message with a tool the agent uses to fetch it. A gardening routine logs findings to one document and fixes nothing. Add one automated trigger at a time. Automate only a loop whose output you would merge by hand.

## Token budget (+)

- Long output goes to a file and the ledger cites the path.
- Send wide reads to a subagent that returns a summary with file:line citations.
- Mechanical edits and verification run on a cheaper model (pstack's `swarm workers` role).
- One verifier by default. Add more for new behavior, a large diff or a one-way door.
- Fresh context per ticket. Pass file paths, not pasted text.

## References

A small task opens none of these.

| Open | When |
|---|---|
| `references/call-sequence.md` | a medium or larger task: why, expected result and reached check per step |
| `references/playbooks.md` | Intake: choosing among the 22 task-type playbooks |
| `references/env-design.md` | Understand, Environment, Design: the verify skill, feature map, hard checks, settling a design |
| `references/build-ship.md` | Build, Verify, Clean, Ship: delegating work, vetting numbers, formatting a PR, landing a stack |
| `references/loops-learn.md` | Loops, Learn: automation, overnight runs, turning corrections into checks, evals for a skill |
| `references/principles.md` | a judgment call, the 24 principles, or the final reply shape |
| `references/engineering-models.md` | HEC-RAS, InfoWorks ICM, GIS or data-pipeline work |
| `references/harness.md` | tool names, models, hooks and install commands for this tool |

## In Cursor

`/poteto-mode` with the goal and how to check it routes the task to a pstack playbook, which runs understand, design, build, verify, clean and the PR. Rows that name Matt's skills still need their own commands.

Models: in `/setup-pstack`, a role set to `auto` runs on the chat model. Auto users set the build roles to `auto` and keep real slugs for `swarm workers`, where verification runs, and `arena cross-judge pool`, where `auto` never judges. Cursor's Auto Balance suits the chat.
