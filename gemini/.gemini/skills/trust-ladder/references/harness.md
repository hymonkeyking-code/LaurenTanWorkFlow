## Install and scope

Use this for every coding task you are asked to run through it in Gemini CLI. A small task runs fewer steps, never none. It condenses pstack (`cursor/plugins/pstack`, v0.15.x: `poteto-mode`, its 22 playbooks and 24 principles) and Lauren Tan's talks into one end-to-end procedure, with Gemini CLI equivalents. pstack itself is a Cursor plugin; Gemini runs its method through this skill.

Install: put this folder at `.gemini/skills/trust-ladder/` (workspace) or `~/.gemini/skills/trust-ladder/` (user). You can also run `gemini skills install <path-to-this-folder>`. Workspace skills load only in a trusted folder. Confirm with `gemini skills list` in a terminal or `/skills list` in a session (discovery checked on Gemini CLI 0.71.1). Gemini asks permission before activating a skill; approve it.

## Gemini CLI harness mapping

| Stage | Do it in Gemini CLI with |
|---|---|
| Intake | Keep the steps as a checklist in your reply (or the todo tool if your version has one) and update it each stage; restate the goal first |
| Understand | `read_file` / `read_many_files`, `search_file_content` (grep), `glob`; `run_shell_command` for `git log -p`, `git blame`, `gh pr view`. Read before claiming a cause |
| Environment | Write `.gemini/skills/verify-<app>/SKILL.md` + `features/`; helpers under its `scripts/`; Playwright/CDP for web, tmux/PTY for CLI, `curl` for services |
| Design | Write the interface sketch to a file first; prototypes in throwaway branches/dirs |
| Build | One unit per commit; `git worktree add` for parallel lanes; `/restore` checkpoints are a safety net, not a verification step |
| Verify | A **separate session** (`gemini -p "<standalone brief>"` in a clean worktree) that never saw the build runs the verify skill and posts `PASS` / `PASS+NOTES` / `FAIL` |
| Clean | Cleanup pass on `git diff`: deslop, strip comments, unslop PR text |
| Ship | `gh pr create`, `gh pr checks --watch`, `gh pr view --json state,mergedAt,baseRefName` |
| Loops | Headless `gemini -p` from cron/CI or a scheduler for routines (Benny triage, gardening log); decision log TSV in the repo |
| Learn | Mine saved chats/checkpoints and `git log` of review comments; write the rule table into `GEMINI.md` |

**Subagents.** If your Gemini CLI version exposes subagents (e.g. an `invoke_agent`-style tool or `.gemini/agents/`), use them with standalone briefs. If not, emulate: each lane is its own `gemini -p` process in its own worktree, writing a report file the coordinator reads. Never let the author lane write its own verdict.

**Hard guardrails.** Structure first, prose last:

- Pre-commit hooks and CI that run the identical lint/type/test command.
- Run with `--sandbox` for untrusted or long unattended runs; keep `--yolo` / auto-approve off for anything that can reach a one-way door.
- `GEMINI.md` (project root) holds the rule table (rule → what enforces it) and judgment calls only. Use `.gemini/commands/*.toml` custom commands to wrap the deterministic verify CLI so every session calls it the same way.

**Models.** Build on your strongest Gemini model; verification lanes can use a faster one. The eval judge and interrogate adversaries must include another vendor's model (Claude via Claude Code headless, for example): a Gemini judge grading Gemini work is not a blind check.

**Matt Pocock's skills (the call sequence in `call-sequence.md` uses them).** Install with `gemini skills install https://github.com/mattpocock/skills.git --path skills/engineering`, the same command with `--path skills/productivity`, and `--path skills/misc` for `setup-pre-commit`. Re-run to update, then `/skills reload`. Have the human run `setup-matt-pocock-skills` once per repo. Gemini activates a skill from its description and asks consent, so call one by naming it ("use the grill-with-docs skill"). For ✋ skills show the exact request and wait for the human to ask for it. `git-guardrails-claude-code` is Claude Code only: here use a pre-push hook plus branch protection for the same block.
