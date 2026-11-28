## Install and scope

Use this for every coding task you are asked to run through it in Cursor. A small task runs fewer steps, never none. It follows pstack (`cursor/plugins/pstack`, v0.15.x: `poteto-mode`, its 22 playbooks and 24 principles) and Lauren Tan's talks. Cursor is pstack's home harness, so this skill is mainly a **router onto the real pstack skills** plus the checklist that keeps the order honest.

Install once:

```
/add-plugin pstack            # poteto-mode, playbooks, principles, verification, eval
/add-plugin cursor-team-kit   # deslop, control-ui, control-cli
/setup-pstack                 # pick reasoning budget and per-role models
```

Put this folder at `.cursor/skills/trust-ladder/` and the companion rule at `.cursor/rules/trust-ladder.mdc`.

**Fast path:** type `/poteto-mode` with the goal and how to check it. It picks the playbook and runs pstack's other skills. Use the steps in SKILL.md to audit that nothing was skipped, and to run the method by hand when pstack is not installed.

## Cursor harness mapping

| Stage | pstack / Cursor skill | Notes |
|---|---|---|
| Intake | `/poteto-mode` (option/alt+enter keeps it on as a custom mode), `/in-your-own-words`, `/sharpen`, `/reframe`, `/figure-it-out` | It copies the playbook steps into the todo list verbatim |
| Understand | `/how`, `/why`, `/recall`, `/teach` | `why` answers from commits and PR threads |
| Environment | `/create-verification-skill` → `.cursor/skills/verify-<app>/` + `features/`; `/maintain-verification-skill`; `control-ui` / `control-cli` (team-kit); `/create-formal-verification-skill`, `/statechart` for high-value invariants; `/correct` for hard checks | Run maintain after structural changes |
| Design | `/architect`, `/arena`, `/interrogate`, prototype playbook | Arena cross-judges with another model |
| Build | feature, bug-fix, refactoring, perf, hillclimb playbooks; `/tdd` | Code delegates run as `poteto-agent`; each kickoff's first line is `Read <path>/worker.md before anything else.` |
| Verify | `principle-prove-it-works`, `/blast-radius`, `/benchmark-checklist`, `/interrogate`, `/swarm` | Verification lanes run on the `swarm workers` model |
| Clean | `/deslop` (team-kit), `/no-comments` (Comment Sicko), `/unslop`, `/technical-writing` | Deslop before commit, no-comments before review |
| Ship | opening-a-pr, babysit, shipping playbooks; BugBot in CI | Shipping lands only the contiguous verified run |
| Loops | autonomous-run, autopilot-full, autopilot-stack playbooks; `/loop`; Cursor Projects (coordinator); cloud agents; Automations (Benny pack in `pstack/automations/benny`); `/show-me-your-work` | Benny is Cursor-only; point Cursor at its `FOR_AGENTS.md` to set it up |
| Learn | `/correct`, `/reflect`, `/automate-me`, eval playbook (`/poteto-mode eval …`) | Transcripts live in this workspace's `agent-transcripts/`; never glob other projects |

**Hard guardrails in Cursor.** Lints and CI that fail; BugBot as a soft review layer on top, never the only one. The rule table lives in `AGENTS.md` or an always-applied `.mdc` rule. Keep `.cursor/rules/` short: anything you would write twice becomes a check.

**Models.** `/setup-pstack` writes `~/.cursor/rules/pstack-models.mdc`. Defaults: code, prose and judgment on Opus 5.5 xhigh; mechanical edits and verification on Opus 5.5 high; review panels mix Fable 5.2, Opus 5.5 and Gemini 4 Neon. An arena judge comes from a vendor other than the parent's, and Fable counts as Claude for that check. Fable runs outside a panel only when you name it or after two Opus runs of the same brief fail.

**Overnight.** `/poteto-mode I'm going to bed. <task> in a fresh worktree off <base>. Done means <checks>. Keep a decision log. Don't ask before committing. /loop until done; if stuck, stop and write up why.` Morning: read the decision log and commit history, sample, revert, `/correct`.

**Matt Pocock's skills (the call sequence in `call-sequence.md` uses them).** Install with `npx skills@latest add mattpocock/skills -a cursor` and include `setup-matt-pocock-skills`; update with `npx skills@latest update`. The human types `/setup-matt-pocock-skills` once per repo, and `/grill-with-docs`, `/to-spec`, `/to-tickets`, `/implement`, `/retro` for the ✋ steps. With both libraries installed, `/poteto-mode` runs pstack's playbook for the task (understand, design, build, verify, clean and its own PR), and the rows that name Matt's skills still need their own commands. `git-guardrails-claude-code` is Claude Code only: here use a pre-push hook plus branch protection.
