# Trust Ladder v4.2 (lean)

`SKILL.md` is about 2,500 tokens. The long version was about 11,500. The detail sits in `references/` and loads only when the References table in `SKILL.md` matches a need. `ladder.py` writes the ledger, prints each step card and checks the result.

| Tool | Copy this | To |
|---|---|---|
| Claude Code | `claude/trust-ladder/` | `<repo>/.claude/skills/` or `~/.claude/skills/` |
| Gemini CLI | `gemini/.gemini/skills/trust-ladder/`, and the lines in `gemini/GEMINI.md` | `<repo>/.gemini/skills/` or `~/.gemini/skills/`; your `GEMINI.md` |
| Cursor | `cursor/.cursor/skills/trust-ladder/` and `cursor/.cursor/rules/trust-ladder.mdc` | `<repo>/.cursor/` |

Keep `SKILL.md`, `ladder.py` and `references/` together. The `.ladder/` folder that `ladder.py` creates ignores itself in git, so you add nothing to `.gitignore`.

**Cursor on Auto.** Cursor's Auto Balance suits the chat model. Run `/setup-pstack`, set the build roles to `auto`, and keep a real model slug in `swarm workers`, where verification runs, and in `arena cross-judge pool`, where an `auto` entry never judges.

- `EVALS.md`: what was tested, what reviewers found, what was fixed and what is untested.
- `tools/`: the checks used on these files. `check_lean.py` and `mutate_lean.sh` need local clones of `cursor/plugins` and `mattpocock/skills`. `test_ladder.sh` and `mutate_ladder.sh` need only Python and git. `refs.py` lists every change made to the reference text.
- `long-version/`: the earlier single-file skill for each tool, about 11,500 tokens each, in the same folder layout. The reference files are built from it, and `tools/check_lean.py` takes it as its second argument: `python3 tools/check_lean.py . long-version <pstack clone>/pstack <mattpocock/skills clone>/skills`. It still contains rules the v4.2 review corrected, so install the lean folders, not these files.
