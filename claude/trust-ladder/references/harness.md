## Install and scope

Use this for every coding task you are asked to run through it (feature, bug, perf, refactor, migration, skill authoring, overnight run) in Claude Code or the Claude app. A small task runs fewer steps, never none. It condenses pstack (`cursor/plugins/pstack`, v0.15.x: `poteto-mode`, its 22 playbooks and 24 principles) and Lauren Tan's talks into one end-to-end procedure, with Claude tool names.

## Claude harness mapping

**If pstack is installed** (`/plugin marketplace add cursor/plugins` then `/plugin install pstack@cursor-plugins`), prefer its skills for each stage and use this file as the router and checklist. Most pstack skills set `disable-model-invocation`, so the Skill tool refuses them: `Read` `<pstack>/skills/<name>/SKILL.md` and follow it. Plugin commands are prefixed: `/pstack:poteto-mode`, `/pstack:setup-pstack`, `/pstack:create-verification-skill`, etc. Read `<pstack>/docs/harness/claude-code.md` once per session for name mappings. Cursor-only steps (Automations, cloud agents' own machines, starting, waiting for or configuring Bugbot) get one line, `Skipped in Claude Code: <step>. <reason>.`, then continue. Bugbot comments already on a GitHub PR are ordinary review threads, so triage them.

| Stage | pstack skill (if installed) | Do it in Claude with |
|---|---|---|
| Intake | `/pstack:poteto-mode`, `/pstack:in-your-own-words`, `/pstack:sharpen` | Task list tool (TodoWrite / TaskCreate) holding the steps; restate goal first line |
| Understand | `how`, `why`, `recall` | `Agent` with `subagent_type: "Explore"` for wide reads; `git log -p`, `git blame`, `gh pr view` for why; past-chat search for recall |
| Environment | `create-verification-skill`, `maintain-verification-skill`, `correct` | Write `.claude/skills/verify-<app>/SKILL.md` + `features/`; Playwright/CDP for web, tmux/PTY for CLI, plain HTTP for services |
| Design | `architect`, `arena`, `interrogate`, prototype playbook | Plan mode for the interface sketch; parallel `Agent` calls for arena |
| Build | feature / bug-fix / refactoring playbooks, `tdd` | `Agent` (general-purpose) per unit with `isolation: "worktree"` for parallel work |
| Verify | `principle-prove-it-works`, `blast-radius`, `benchmark-checklist`, `interrogate`, `swarm` | A fresh `Agent` that never saw the build brief runs the verify skill and posts the verdict |
| Clean | `no-comments`, `unslop`, `technical-writing` (`deslop` lives in `cursor-team-kit`) | A cleanup pass on the diff before commit |
| Ship | opening-a-pr, babysit, shipping playbooks | `gh pr create`, `gh pr checks --watch`, `gh pr view --json` |
| Loops | autonomous-run, autopilot playbooks, `show-me-your-work` | Scheduled tasks / headless `claude -p` runs for routines; a decision log TSV in the repo |
| Learn | `correct`, `reflect`, `automate-me`, eval playbook | Transcripts at `~/.claude/projects/<slug>/<session>.jsonl` (this workspace only) |

**Hard guardrails in Claude Code.** Put structure where it fails, not in `CLAUDE.md` prose:

- Hooks in `.claude/settings.json`: a `PreToolUse` hook that blocks destructive git commands (push to main, `reset --hard`, `clean -f`), and a `PostToolUse`/`Stop` hook that runs the repo's type check and lint so a red result returns to the agent.
- Pre-commit hooks (lint-staged, type check, tests) and CI that run the same command.
- `CLAUDE.md` holds the **rule table** (rule → what enforces it) and only judgment calls.

**Subagents.** Background by default; one standalone brief per agent; file paths not pasted context; `isolation: "worktree"` for anything that writes in parallel; `subagent_type: "Explore"` plus "do not edit files" for read-only work, then check `git status`. Retries go to a fresh agent with the prior report pasted in.

**Models.** Role defaults: build and judgment on `opus` at high/xhigh effort; mechanical edits and verification lanes on a cheaper setting. A second opinion, or a judge between candidates, runs on another vendor's model (for example Gemini CLI run headless). Fable and Opus count as one vendor. With only Claude models available, skip the judge or second opinion and say so. A verifier only has to be an agent that did not write the code.

**Matt Pocock's skills (the call sequence in `call-sequence.md` uses them).** Install with `claude plugin install mattpocock-skills@claude-plugins-official`, then have the human type `/setup-matt-pocock-skills` once per repo. Plugin names carry the `mattpocock-skills:` prefix. For ✋ skills give the human the exact command, and call the others with the Skill tool. Use `pocock-task-router` for step 1 when it is installed. Also available: `git-guardrails-claude-code` (hooks that block destructive git), `setup-pre-commit` (Husky + lint-staged + type check + tests), `tdd` (failing test first), `diagnosing-bugs` (the Build stage bug loop), `codebase-design` / `improve-codebase-architecture` (Environment d layer 1), `grill-me` (stress-test the Intake stage goal and finish condition), `code-review` (an extra Verify lane, never the verdict).

**In the Claude app (no shell into a repo).** Run Intake, Understand, Design and Learn fully. For Environment and Build through Ship, produce the scripts, checks and verify skill as files, state exactly which commands the human must run, and mark every unrun check `unverified` — never report it as passing.
