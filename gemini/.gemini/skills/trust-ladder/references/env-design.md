## Understand (stop guessing)

- **Read the code that would be affected before naming any cause.** Use subagents to search wide; keep only their summaries in the main thread. Never state a cause you have not inspected — check your own tool calls: if you did not open the file, you do not know.
- **How:** walk the subsystem from entry point to effect, with citations.
- **Why:** answer from the record (commits, PR discussion, issue threads), not from the code's shape. Mark inferences as inferences. Say what the record does not answer.
- **Recall:** at the start or resume of work, rebuild recent context from your own past chats and the shared record into a short current-state brief, instead of the human re-typing it.

## Environment (the kitchen comes before the cooking)

Check these in order. Anything missing is the task's first blocking step, not a nice-to-have.

**Environment a. Verification harness ("hands and eyes").** Can the agent launch the real app/script/model, drive it the way a user does, and capture evidence (screens, terminal transcripts, response bodies, logs, exit codes, output files, DB rows)? If not, create a project-local `verify-<app>` skill with these sections, each grounded in the repo, no placeholders:

- **Launch** — exact command, ready signal (usable, not merely "process up"), teardown.
- **Doctor** — one read-only health check run before the first drive and after anything surprising.
- **Drive** — the harness recipe with this repo's real selectors, commands, routes, prompt strings.
- **Evidence** — what to capture and where it survives cleanup. Proof standards: exercise the real user path (not internal setters or test-only endpoints); capture the action *and* the resulting state; check side effects (files written, rows inserted, messages sent); mock only at boundaries production already isolates; verify what a dry-run actually skips by observing it.
- **Cleanup** — kill only what you started; never delete the evidence.
- **Helpers** — every script executable, invocation shown in the skill body.

Then **run the generated skill end to end once** (launch → doctor → drive one feature → capture → cleanup → confirm evidence still exists). An unexecuted verify skill is a draft.

**Environment b. Feature map.** Inside the verify skill, `features/README.md` plus one file per user-facing feature with four headings: *Sub-features*, *How to get to it (user POV)*, *Driving it with <harness>*, *Gotchas*. Test it: hand the agent a vague report ("the export button does nothing", a bare screenshot) and confirm it finds the right feature without guessing. When the app changes, run a maintenance pass: one read-only source reader per feature, then one live pass driving every feature, then at most one PR of proven corrections. Product regressions found this way are reported, never papered over in docs.

**Environment c. Deterministic CLI.** Anything the verification does the same way every time (start, wait-for-ready, capture, compare, format) goes into a script inside the skill. Agents spend judgment only on judgment. No run should re-invent the tooling the last run threw away.

**Environment d. Hard checks — the enforcement pyramid.** Invest from the wide, deterministic end; prose and human attention are the scarcest layers:

1. **Codebase/architecture** — one owner per piece of state, one supported way per task, one folder per feature, internals hidden so the wrong import fails, one source of truth instead of hand-synced lists, old ways and dead code deleted (agents copy what they see: code is memory).
2. **Static analysis** — strict types/compiler, lints for observed bad patterns, CI that fails. Lint errors name the fix and point at the root cause. If a bad pattern is already common, fail only on new occurrences, then clean up the old ones.
3. **Verification** — runtime (Environment a) and, for the highest-value invariants, formal or property-based checks (model-check a protocol/state machine, prove a core algorithm, property-test UI or parsers). A check you have never seen fail proves nothing: show it failing on a deliberately broken variant, and record the code it covers and the commit it was last in sync with.
4. **Prose** — a little: rules, skills, AGENTS/CLAUDE/GEMINI.md, only for genuine judgment calls. Nothing fails when an agent skips prose.
5. **Human review** — last and least.

## Design

- **Name the data shape first.** Choose the structure that makes downstream code obvious: a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions. Make illegal states unrepresentable; parse external data at the boundary; trust internal types.
- **Architect** anything that crosses a function boundary: write the caller's usage, the types and signatures, and the module layout before implementation; stay in the loop while it fills in.
- **Prototype instead of asking.** Any fork an experiment can settle gets 2–3 throwaway prototypes compared side by side. Product and preference choices go to the human.
- **Arena** when an implementation admits several valid shapes: N parallel attempts at the same brief, pick a base, graft the strongest parts of the others, and a model from another vendor judges.
- **Interrogate** a contested design before building on it.
- **README first for shared code.** Write the tutorial a caller would read, then work back to the implementation. Write a plan only after the design settles. Never polish an abstract plan that no code has tested.
- **Subtract before you add.** Remove dead weight first; integrate a new requirement as if it had been foundational from day one, not bolted on.
