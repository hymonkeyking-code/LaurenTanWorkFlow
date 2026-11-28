---
name: trust-ladder
description: "Lauren Tan's pstack method for any coding task, start to finish: verify-first environment, hard checks, independent verdicts, loops and learning. Use when code must be legit and robust."
---

# Trust Ladder — Lauren Tan's method (Claude version)

Use this for every coding task you are asked to run through it (feature, bug, perf, refactor, migration, skill authoring, overnight run) in Claude Code or the Claude app. A small task runs fewer steps, never none. It condenses pstack (`cursor/plugins/pstack`, v0.15.x: `poteto-mode`, its 22 playbooks and 24 principles) and Lauren Tan's talks into one end-to-end procedure, with Claude tool names.

## The one rule

Do not give an agent more autonomy than its verification has earned. Trust comes from evidence the agent collected by running the real thing, never from the agent saying it worked. The sequence is always: **Verification → Trust → Hard checks → Auto-accept.**

## The floor (every task, however small)

Size changes how many steps you run. It never removes these five outputs:

1. **Route line.** One sentence: task type, size, the finish condition as a runnable check, and any one-way door.
2. **A Call Card before and a Result Card after every step you run.** Read "Skill call protocol" below before step 1. A step you skip goes in the ledger as `SKIPPED (n/a: <reason>)`.
3. **Before and after evidence from the real artifact.** The failing or baseline run, then the same run after the change, both pasted.
4. **A verdict line that names who verified.** Either `Verdict: PASS by independent verifier <agent>` or `Verdict: self-verified, no second agent available`. A self-verified change is not auto-accepted. Say the human should review it.
5. **The Run Ledger**, kept in a file as you go and printed as the last thing in the reply.

"This was a small change" is a reason to run fewer steps. It is never a reason to drop the cards, the evidence, the verdict line or the ledger.

## Run order (copy into the task list at the start of every task)

```
0. Intake      restate goal, define "done means", pick playbook, name the door type
1. Understand  read before claiming: trace the code, read the history
2. Environment confirm the verify harness, feature map and hard checks exist (build them if not)
3. Design      name the data shape, settle the interface, prototype any fork
4. Build       small verifiable units, failing repro first, delegate with tight briefs
5. Verify      prove it on the real artifact; independent verifier; adversarial pass
6. Clean       strip slop and comments; tighten prose
7. Ship        atomic commits, briefing-style PR, auto-accept only through the gates
8. Loops       wire outer-loop signals in; buffer before fixing; overnight contract
9. Learn       turn every correction into structure; eval every changed skill
```

Skip a phase only by writing `n/a: <reason>` against it. Never drop it silently.

## Skill call protocol (every step, no exceptions)

Before each step print a **Call Card**. After it print a **Result Card**. Do not start the next step until the result is `REACHED`, or the human overrides in words.

```
STEP <n> of <N> · Phase <p>
Calling:  <skill> (<Matt | pstack | inline>) · <"I run it" | "you type: /<name> ...">
Why now:  <the trigger in THIS task, one line>
Expect:   <the artifact or state that proves the step is done, checkable>
```

```
Result:   REACHED | PARTIAL | NOT REACHED | SKIPPED (n/a: <reason>)
Evidence: <command and its output, file path, link, or the human's confirmation>
Gap:      <what is missing, if not REACHED>
Next:     <next step, or the repair step>
```

- `REACHED` needs evidence in the card. A skill finishing is not evidence. Its exit check is.
- `PARTIAL` or `NOT REACHED` means repair and re-check, at most twice. On a third miss stop, write down the premise the attempts shared, test it, and report.
- Skills marked ✋ are user-invoked and the agent cannot start them. Show the Call Card with the exact command, wait, then run the exit check yourself.
- If a skill is not installed, say so in the card and follow the inline step from the matching phase below. Never substitute silently.
- Read a skill's SKILL.md before you describe what it does or skip one of its steps.
- Keep the **Run Ledger** in `.ladder/<task-slug>.tsv` (git-ignored), tab-separated, with the header `step	skill	why	expected	result	evidence`. Append a row each time you print a Result Card, `SKIPPED` rows included, and end with a `verdict` row. Evidence is a pointer (command, path, commit), never a paragraph. This file is the record the human audits, and the reply prints it. If `ladder.py` sits next to this file, use it and do not write rows by hand: `ladder.py init <slug> --done "<check>"`, then `ladder.py add <slug> <step> <skill> <why> <expected> <result> <evidence>` after each Result Card, then `ladder.py verdict <slug> self <evidence>` or `ladder.py verdict <slug> independent <agent> <PASS|PASS+NOTES|FAIL> <evidence>`, then `ladder.py check <slug>` before the final reply. It refuses a `REACHED` row that has no evidence. `ladder.py check <slug> --auto-accept` passes only with an independent `PASS`. When a report does not reproduce, record the repro step as `SKIPPED (n/a: could not reproduce)` and still write the verifier brief, whose commands show the reporter's example passing.

## Step-by-step call sequence (Matt Pocock's skills + pstack)

Matt's skills own alignment, spec, tickets, test-first build, review and retro. Lauren's method owns the environment, runtime proof, independent verdicts, loops and structural learning. Size the task first. **Small** (one prompt, cheap to redo) runs steps 1, 7 or 7b, 9 and 10, each with its cards, then the ledger. **Medium** (one session) runs everything except step 6. **Multi-session** adds step 6. **Huge and foggy** starts step 6 with `wayfinder`. No size skips the floor above.

| # | Call | Why it is called | Expected result | "Reached" check |
|---|---|---|---|---|
| 0 | `setup-matt-pocock-skills` ✋, once per repo | `to-spec`, `to-tickets`, `triage` and `code-review` need the tracker, labels and doc layout | Tracker and domain docs under `docs/agents/`; an agent-skills section in the instruction file | The files exist and a test ticket can be written |
| 0 | `git-guardrails-claude-code` (Claude Code) and `setup-pre-commit` | Hard checks belong in the environment before any code | A hook that blocks `git push`, `reset --hard`, `clean -f`, `branch -D`; a pre-commit that formats, type-checks and tests | A blocked command returns the block message; a commit with a type error fails |
| 1 | Route with `pocock-task-router` or `ask-matt` ✋ | Choose the route and the size before any work | A Route Card (type, size, one-way doors, checkpoints, verification) plus the Phase 0 finish condition | The human answered the route round; `done means …` is runnable |
| 2 | `grill-with-docs` ✋ (repo) or `grill-me` ✋ (no repo) | Misalignment is the most common failure. Decisions are the human's, facts are the agent's | Every branch of the design tree settled; `GLOSSARY.md` and ADRs updated | The frontier is empty and the human confirmed shared understanding |
| 2a | `research` (facts) · `to-questionnaire` ✋ (the answer is in someone else's head) | Never guess a fact; never stall on a missing person | A cited Markdown file from primary sources; a questionnaire to send | Each claim has its source; answers fed back into step 2 |
| 3 | pstack `how` and `why` (inline Phase 1) | Stop guessing before touching code | Cited walkthrough and history | Your tool calls show the affected files were opened |
| 4 | pstack `create-verification-skill` (inline Phase 2a–2c) | Without it the human is the verifier | `verify-<app>` skill and feature map, run once end to end | The evidence file survives cleanup |
| 4a | `improve-codebase-architecture` ✋ with `codebase-design`; `setup-ts-deep-modules` ✋ for TypeScript, if installed | Layer 1 of the pyramid: make the wrong thing hard to write | One chosen deepening opportunity; module boundaries enforced by a dependency check | The check fails on a deliberate bad import |
| 5 | `prototype`, bridged out and back with `handoff` ✋ | A question that talk cannot settle | A logic demo (one HTML file) or UI variants behind a switcher; a recorded verdict | Verdict captured in the issue or a commit; prototype kept on a `prototype/<name>` branch out of main, with a pointer to it on the implementation issue |
| 6 | `to-spec` ✋ then `to-tickets` ✋ (`wayfinder` ✋ first when huge) | Each build session needs a self-contained brief | Published spec with agreed test seams and no file paths; tracer-bullet tickets with blocking edges | The human approved the seams and the breakdown; each ticket fits one fresh context |
| 7 | Build with `implement` ✋ per ticket or `implement-spec` ✋ for the graph; `tdd` underneath | Small verifiable units, red before green | Per slice a failing test then a passing one at the agreed seams; type check often; full suite once; commit | The red run and the green run are pasted |
| 7b | Bug: `diagnosing-bugs` | It refuses to theorize without a feedback loop | One fast, deterministic, red-capable command; minimized repro; 3–5 ranked falsifiable hypotheses; regression test before the fix when a correct seam exists (no seam is itself a finding) | Original repro is green; `[DEBUG-…]` logs are gone; the winning hypothesis is in the commit message |
| 8 | `code-review` from a named fixed point | Two-axis read of the diff | A Standards report and a Spec report from separate sub-agents | Hard violations fixed; nothing missing, nothing unrequested. This is a review, **not** the verdict |
| 9 | pstack verify and an independent verifier (plus `interrogate`, `blast-radius`, `benchmark-checklist` as Phase 5 calls for) | Correctness on the real artifact | `PASS`, `PASS+NOTES` or `FAIL` with run evidence | The verdict comes from an agent that did not write the code, on this exact head |
| 10 | pstack `no-comments` and `unslop` (inline Phase 6) | Padding is where the next bug hides | Clean diff and clean prose | Diff re-read; checks still green |
| 11 | `pr` (or pstack's Opening a PR; one template per repo) | The reviewer needs the change in one minute | Summary visual, before and after evidence, door type and blast radius | The human read every one-way door line by line |
| 12 | Loops: `triage` ✋ for incoming reports, then Phase 8 | The outer loop feeds the inner loop | `ready-for-agent` briefs; a reproduce verdict per report | Each report carries exactly one category and one state |
| 13 | `retro` ✋ in the same session before clearing, then pstack `correct` and `reflect` | Make the correction the last of its kind | Ranked environment fixes: mechanical ones become checks, judgment calls become coding standards | Each fix is done or rejected; each new check fails on the past mistake |

- ✋ follows Matt's rule: a user-invoked skill may call model-invoked skills, never another user-invoked one. So this skill hands the human the command and checks the result.
- Context: keep steps 1–6 in one window. Each ticket build starts fresh. Run `retro` before clearing.
- Where the two methods differ: Lauren does not plan ("the best spec is code") and settles forks with prototypes. Matt aligns by interview and writes a spec for multi-session work. Use grilling for decisions only the human can make, a prototype for anything a run can settle, and a spec only when the build spans sessions.
- Both libraries ship a `tdd` and a prototype step. Say which one you called. Use Matt's `tdd` for feature slices (seams agreed first) and pstack's bug-fix order for defects (the failing repro lands before the fix).

---

## Phase 0 — Intake

1. **Restate the goal** in one sentence and name the **smallest change** that meets it. Open every subagent brief, PR "Why" and final report with that goal.
2. **Write the finish condition** as checks a run can execute: `done means <observable state 1>, <state 2>, <old thing deleted>`. If it cannot be checked by running something, it is not a finish condition yet.
3. **Pick the playbook** from the router below. If none fits, or the work is large, cross-cutting or unattended, use **Figure it out** (design the phases and decision log before any code).
4. **Name the door.** Reversible (two-way door) work proceeds without asking. One-way doors (deploys, force-push to shared branches, data deletion, messages to people outside the run, anything feeding a sealed engineering or regulatory decision) always pause for a human yes.
5. **State the trust rung** honestly: (a) watching one agent, (b) a few local agents, (c) parallel/cloud agents, (d) auto-accepting. Do not plan work for a rung you have not reached.
6. **Check the prompt** carries five things: the goal, a done check that can pass or fail, the proof wanted, what is already known, and the real constraints. Propose any that are missing and proceed on reversible work. Restate the problem before hearing the human's theory of the cause.

### Playbook router

| Task looks like | Playbook | Must produce |
|---|---|---|
| "How does X work / why is it like this / are we sure" | Investigation | Answer with file:line citations and commit/PR evidence; no edits |
| Something is broken | Bug fix | Failing repro → root cause by elimination → smallest fix → same repro passing |
| Something is slow | Perf issue | Vetted baseline → trace → cheapest fix that meets the target (don't do it; don't do it again; do it less; later; when nobody is looking; concurrently; cheaper) → after measurement |
| Push one metric toward a target | Hillclimb | Frozen harness proven sensitive; stop predicate = target plus a floor on attempts; one hypothesis per loop, kept or reverted in full; one commit per win; decision log |
| Live symptom (leak, spin, glitch) | Runtime forensics | Instrumentation output that pins the mechanism |
| A captured profile/trace/heap file | Trace forensics | The hot path or retainer, cited from the artifact |
| New or changed behavior | Feature | Named data shape → interface → delegated build → verified on the real surface |
| Same behavior, better structure | Refactoring | Behavior pinned first by a characterization test or snapshot (type check and lint are not a pin); small green steps; equivalence proof; reverted if reader load did not drop |
| A design question an experiment can settle | Prototype | 2–3 throwaway variants behind one switcher in a scratch directory; evidence per variant; a recommendation and the scratch path |
| Must look pixel-identical to a reference | Visual parity | Baseline harness first and never edited; image diff to zero per component |
| Writing or editing a skill | Authoring a skill | Skill written through the authoring flow; frontmatter, referenced files and links validated; test cases if structural |
| Does this skill/prompt change help? | Eval | Blinded candidates, different-model judge, transcript-checked verdict |
| PR status, review threads, CI | Babysit | Declared mode (`drive`, `threads-only`, `check`); conflicts, then threads, then CI; merge-ready, never merged |
| Land a green stack | Shipping | Independent verdict per PR, land the verified run bottom-up |
| Long task, no stopping | Autonomous run | Finish-condition loop with a decision log |
| Many independent PRs to merged | Autopilot-full | One owner per PR, swarm verdict on the code that lands |
| Same, but human lands them | Autopilot-stack | Verified PRs left for review |
| Resume someone's work | Session pickup | Prior trail treated as authoritative; resume point named; nothing redone; inherited claims re-proved on the real artifact |
| Stop safely | Pause safely | WIP checkpoint commit + resume note |
| Spans phases or stacked PRs | Multi-phase plan | Plan file only: PRs in landing order, dependency graph, and per PR its unit, live and perf checks; execution waits for an explicit go |
| Disk filling up with old worktrees | Worktree cleanup | Audit by merge state, uncommitted work and live chats; prune only what the evidence clears; pause on uncommitted work |
| Finishing anything | Opening a PR | Small ordered commits, `type(scope): subject`, briefing body |

---

## Phase 1 — Understand (stop guessing)

- **Read the code that would be affected before naming any cause.** Use subagents to search wide; keep only their summaries in the main thread. Never state a cause you have not inspected — check your own tool calls: if you did not open the file, you do not know.
- **How:** walk the subsystem from entry point to effect, with citations.
- **Why:** answer from the record (commits, PR discussion, issue threads), not from the code's shape. Mark inferences as inferences. Say what the record does not answer.
- **Recall:** at the start or resume of work, rebuild recent context from your own past chats and the shared record into a short current-state brief, instead of the human re-typing it.

## Phase 2 — Environment (the kitchen comes before the cooking)

Check these in order. Anything missing is the task's first blocking step, not a nice-to-have.

**2a. Verification harness ("hands and eyes").** Can the agent launch the real app/script/model, drive it the way a user does, and capture evidence (screens, terminal transcripts, response bodies, logs, exit codes, output files, DB rows)? If not, create a project-local `verify-<app>` skill with these sections, each grounded in the repo, no placeholders:

- **Launch** — exact command, ready signal (usable, not merely "process up"), teardown.
- **Doctor** — one read-only health check run before the first drive and after anything surprising.
- **Drive** — the harness recipe with this repo's real selectors, commands, routes, prompt strings.
- **Evidence** — what to capture and where it survives cleanup. Proof standards: exercise the real user path (not internal setters or test-only endpoints); capture the action *and* the resulting state; check side effects (files written, rows inserted, messages sent); mock only at boundaries production already isolates; verify what a dry-run actually skips by observing it.
- **Cleanup** — kill only what you started; never delete the evidence.
- **Helpers** — every script executable, invocation shown in the skill body.

Then **run the generated skill end to end once** (launch → doctor → drive one feature → capture → cleanup → confirm evidence still exists). An unexecuted verify skill is a draft.

**2b. Feature map.** Inside the verify skill, `features/README.md` plus one file per user-facing feature with four headings: *Sub-features*, *How to get to it (user POV)*, *Driving it with <harness>*, *Gotchas*. Test it: hand the agent a vague report ("the export button does nothing", a bare screenshot) and confirm it finds the right feature without guessing. When the app changes, run a maintenance pass: one read-only source reader per feature, then one live pass driving every feature, then at most one PR of proven corrections. Product regressions found this way are reported, never papered over in docs.

**2c. Deterministic CLI.** Anything the verification does the same way every time (start, wait-for-ready, capture, compare, format) goes into a script inside the skill. Agents spend judgment only on judgment. No run should re-invent the tooling the last run threw away.

**2d. Hard checks — the enforcement pyramid.** Invest from the wide, deterministic end; prose and human attention are the scarcest layers:

1. **Codebase/architecture** — one owner per piece of state, one supported way per task, one folder per feature, internals hidden so the wrong import fails, one source of truth instead of hand-synced lists, old ways and dead code deleted (agents copy what they see: code is memory).
2. **Static analysis** — strict types/compiler, lints for observed bad patterns, CI that fails. Lint errors name the fix and point at the root cause. If a bad pattern is already common, fail only on new occurrences, then clean up the old ones.
3. **Verification** — runtime (2a) and, for the highest-value invariants, formal or property-based checks (model-check a protocol/state machine, prove a core algorithm, property-test UI or parsers). A check you have never seen fail proves nothing: show it failing on a deliberately broken variant, and record the code it covers and the commit it was last in sync with.
4. **Prose** — a little: rules, skills, AGENTS/CLAUDE/GEMINI.md, only for genuine judgment calls. Nothing fails when an agent skips prose.
5. **Human review** — last and least.

## Phase 3 — Design

- **Name the data shape first.** Choose the structure that makes downstream code obvious: a state machine over scattered booleans, a table/registry over branching, a typed model over repeated shape assumptions. Make illegal states unrepresentable; parse external data at the boundary; trust internal types.
- **Architect** anything that crosses a function boundary: write the caller's usage, the types and signatures, and the module layout before implementation; stay in the loop while it fills in.
- **Prototype instead of asking.** Any fork an experiment can settle gets 2–3 throwaway prototypes compared side by side. Product and preference choices go to the human.
- **Arena** when an implementation admits several valid shapes: N parallel attempts at the same brief, pick a base, graft the strongest parts of the others, and a model from another vendor judges.
- **Interrogate** a contested design before building on it.
- **README first for shared code.** Write the tutorial a caller would read, then work back to the implementation. Write a plan only after the design settles. Never polish an abstract plan that no code has tested.
- **Subtract before you add.** Remove dead weight first; integrate a new requirement as if it had been foundational from day one, not bolted on.

## Phase 4 — Build

- **Sequence verifiable units.** Break the work into small units that each end in a check. Build, verify, commit each before starting the next. Order commits so the history proves itself. Work on a branch or worktree off trunk, never on the default branch. If the human did not ask for commits, leave the tree uncommitted and say the commit order you would use.
- **Bugs: failing repro lands before the fix** in history (failing test first when a cheap local test path exists; prefer no new test over a bad one that mostly tests mocks, timing or internals). Reproduce it yourself on the real surface, and ask the human to reproduce only with a stated reason the harness cannot reach it. Every shipped line traces to runtime evidence. A "might help" guard is a hypothesis and does not ship. When evidence refutes a hypothesis, revert what it motivated. Run the reporter's own example first. If it won't reproduce directly, synthesize the trigger, tighten conditions or instrument until it fires, and check the history for a fix that already matches the report. The loop must show the failure the reporter described, not a different one nearby: wrong bug, wrong fix. With no confirmed repro, author no fix. Reply `Could not reproduce` with what you tried, or name the commit that already fixed it. This skill adds one rule: a nearby failure you find on the way is a separate finding, and you fix it only after the human confirms it is what they saw. After a fix, search for the same fault elsewhere and fix or report every instance. After two failed fixes sharing one premise, write the premise down and test it directly.
- **Throughput checkpoint** before any fan-out, four items (mark `n/a: <reason>` if not applicable): blocking first steps; independent workstreams (disjoint files parallelize, shared writes serialize); shared mutable state (split the target first, serialize only for real invariants); smallest safe decomposition (name why if one worker is best).
- **Delegation briefs** stand alone: goal, exact scope (file paths), the named data shape, success criteria, how to verify, report format (`PASS` / `ISSUES` / `BLOCKED` with evidence). Pass file pointers, not pasted context. Give retries and follow-ups to a **fresh** agent with the original brief plus the prior report. With no bar stated, a delegate's change must be no worse than its base and pass its own tests, and it adds no gate above its brief.
- **You own every subagent's output.** Read the diff yourself and write your own summary.
- **Build the lever.** For any bulk or repeated edit, write the codemod/script/generator that does it, so a reviewer can rerun it.
- **Refactors pin behavior first** with a characterization test, snapshot or equivalence harness, and rerun it after every step. This skill adds two rules: give the pin an input for each branch you will move, and when near-duplicates differ, list each difference and keep it unless the human says to unify.
- **Migrate callers, then delete the legacy API in the same wave.** No compatibility shims that outlive the migration.

## Phase 5 — Verify (correctness, with evidence)

- **Prove it works on the real artifact** with the verify skill: run the feature, read the actual value, inspect the actual output. Proxies do not count: "it compiles", file timestamps, cached output, self-reports, unit tests that only show a branch. "Inconclusive" or wrong-surface evidence is not a pass — say so.
- **When a check fails, suspect the observation method before the system.** Do the same when something passes too easily. In unattended runs a verdict is `VERIFIED`, `NOT VERIFIED` or `INCONCLUSIVE`, and inconclusive is never a pass.
- **Script the check** so it reruns deterministically; keep its output where the human can see it.
- **Numbers get vetted** with seven questions, each answered from a run. Why not double (name the limiter from a profile)? Was every side tuned the way production runs it? Does the result break a physical limit? Did anything error or return wrong output? Does it reproduce (at least 5 alternating runs, median and range)? Does it matter end to end? Did the work even happen inside the timed region? The verdict is faster, slower, no measurable difference, or inconclusive.
- **Independent verdict.** A verifier that did not write the code re-runs the gates, drives the load-bearing behavior live, audits the diff, and posts `PASS`, `PASS+NOTES` or `FAIL`. An author's verdict on its own work never counts; green CI or an approving bot review is not a verdict. The verifier compares `git diff --stat` with the brief's scope. Trust the artifact, never the author's summary. This skill adds two rules. The verifier tries at least one input the author did not. When you cannot start a second agent, write `.ladder/<slug>-verify.md` with `## Goal`, `## Done means`, `## Run` (exact commands and expected output) and `## Scope` (files allowed to change), so a fresh session or the human can issue the verdict without your reasoning.
- **Blast radius** for small-looking changes: find the one fact the change is safe because of and say how far down this ladder you proved it: (1) you said so, (2) you pointed at the line, (3) you walked the failure and it cannot reach, (4) you ran a script against the real code, (5) you reproduced it in the running app. Look where grep stops: library source and pinned version, timing, wire formats, DB columns, feature flags.
- **Interrogate** (adversarial, multi-model): adversaries try to break the change and keep only findings proven by a command, its output and the output the intent requires. Style opinions and hypothetical future risks are dropped. "No findings" is valid. Merge findings that share a root cause. Give each reviewer one lens (Skeptic for correctness, Architect for structure, Minimalist for what can be deleted), scale to the diff (one reviewer under 50 lines, two up to 200, three above), and run reviewers on another vendor's model.
- **Dial the intensity to cost:** 10 verifiers, 1 verifier, or self-verification are all legitimate settings. Verification is the dial for autonomy.
- **Block only** for a failing run at this head, a failed gate, a bug a user would hit, or a doc line the change made wrong. Problems the base already had get one line and a follow-up.

## Phase 6 — Clean

- **Deslop** the diff: remove AI-generated verbosity, needless abstraction, defensive noise, one-caller wrappers.
- **No comments.** Strip comments that narrate history, justify a shortcut or turn one review remark into a fake global rule. If a comment claims a constraint, encode the constraint (type, lint, assertion, test) and delete the comment. Keep only license headers, public-API doc comments, issue or RFC links that explain what code cannot express, behavior forced by an external dependency you cannot reshape, and formatter or lint suppressions whose rule is faulty, pedantic or style-only. A reviewer that did not write the comments does this pass.
- **Unslop prose** (replies, docs, PR text): short declarative sentences, lead with what changes for the reader, each claim carries evidence or a label (measured / inferred / guess). Never hand the human a check you could have run.

## Phase 7 — Ship

- **Atomic commits/PRs**, one logical change each, so any unit can be reverted and any bug localized. No hard size cap; split when it helps a reviewer.
- **PR title** `type(scope): subject`. **Body** ≤ 40 lines with headings in this order, empty ones dropped: `Why`, `What changed`, `Scope`, `Tradeoffs`, `Blast Radius`, `Verification`. Long logs go in a linked file or comment. Open ready for review, never draft.
- **Babysit** an open PR in a declared mode (`drive`, `threads-only`, `check`), in the order conflicts, review threads, CI. Report a conflict with the branch that needs the rebase. Babysit never rebases, force-pushes or merges. Classify each bot comment `fix`, `dismiss` with a concrete disproof, or `ask` when it is novel, high-severity or ambiguous. Never auto-dismiss a security, privacy, auth, billing, data, migration or concurrency finding.
- **Land bottom-up**, only the contiguous run of PRs that hold a current independent verdict. After a rebase, compare `git patch-id` to decide whether an old verdict still describes the code.

### Auto-accept gates (all must hold)

- [ ] The verify skill passed on this exact head, evidence attached.
- [ ] Every hard check (types, lint, CI, validators) passed.
- [ ] A separate verifier signed off on the final version.
- [ ] The change is reversible, or the domain is programmatically verifiable to a standard you trust.
- [ ] The workflow's skills have passed their evals.
- [ ] A standing review habit exists: sample what landed, revert what is wrong, convert each failure into structure.

**Never auto-accept** a one-way door that cannot be verified programmatically, a "verification" that is only the author's assertion, or a workflow that has not passed its evals.

## Phase 8 — Loops (scale only after Phases 2–7 are boringly reliable)

- **Local before cloud.** Watch the agent operate the app step by step until it succeeds repeatedly. Then parallelize. Do not spawn many agents you do not trust one of.
- **Inner vs outer loop.** Inner = agents working toward a snapshot of your intent. Outer = where new information arrives (chat channels, tickets, error monitors, email, review comments). Every time you copy a screenshot or message into a chat by hand you are the **meat proxy** — list those hops and replace each with a tool the agent uses to fetch its own context.
- **Benny pattern** (bug-report triage): an agent takes each report that triage marked as a bug or performance issue, reproduces it with the verify skill in its own environment, and reports `Reproduced`, `Could not reproduce`, or `Blocked` with what was missing, before a human spends time. The symptom must appear twice through the real UI. When a pull request or commit may already fix it, the agent verifies that fix on baseline and patched builds and writes no competing patch. No confirmed repro means no authored fix, and any fix is a draft pull request only.
- **Coordinator (chief of staff)** for related work: it delegates, holds the thread, and spots that five reports share one cause. It does not do the work itself. One agent per report loses that thread.
- **Gardening with a buffer.** A standing routine scans for known bad patterns and **appends findings to one document**; it does not auto-fix. Every few days, read it, fix the pattern (structure), then have agents clean the instances. Point automation at maintenance, performance and bug fixes before taste-driven feature work.
- **Don't automate a bad loop.** If the inner loop produces slop, automation produces more slop at token prices.
- **Start slow.** Add one automated trigger at a time, throttled, with human review on every PR, and cap any loop at a few tries before a human. For each automated task answer five questions: what triggers it, what it reads and writes, what it triggers next, where a human re-enters, and what stops two runs doing the same work.
- **Push checkpoints right.** Do the maximum work before involving the human, then hand over a decision-ready brief (what was produced, why, a link to it), never the raw output.
- **Overnight contract** (only after: you've done it once by hand, the agent has your tools, every stage can stop the line, you've mined a few transcripts):

  ```
  I'm going to bed. <task> in a fresh worktree/branch off <base>.
  Done means <check 1>, <check 2>, <old path deleted>.
  Keep a decision log. Don't ask before committing (reversible only).
  Loop until done. If truly stuck after a few hours, stop and write up why.
  ```

  Each iteration: check finish condition → smallest justified change → verify on the real artifact → commit if progress, discard if not → one decision-log row (time, phase, decision, reason, evidence pointer, result). The finish condition never relaxes quietly. The log is append-only: a wrong row gets a superseding row. Before handing back, audit the log against the transcript, have another vendor's model flag weak evidence, and end the reply with an `Attention` section that names the reviewer model.
- **Review by sampling, not blocking.** Each morning, scrutinize a sample of what landed rigorously and look for *patterns*. One agent's one-off mistake: note it. The same mistake across agents: change the environment, not the run.

## Phase 9 — Learn (make every correction the last of its kind)

**Correct.** For each mistake class (counts once it has happened twice), fix at the highest level that works and say why higher levels didn't:

1. Architecture eliminates it.
2. Types make the bad state unwritable; else a lint/CI check whose error names the right file, type or function.
3. A behavior test (fails when behavior breaks, passes when only internals change).
4. Docs/agent rules last, for judgment only.

Prove each new check **fails on a real past mistake**; run the same command locally and in CI. Keep a **rule table** in the agent instruction file pairing each rule with what enforces it. A rule already in the table but unenforced is a repeat — fix it structurally now. Drop a rule once its mistake can't happen. An exception lives on the offending line with a reason, an expiry date and a human's approval.

**Reflect** after a long task: mine the transcript for corrections, discovered quirks, context the agent could have fetched, skipped checks, skills that should have fired. Keep only findings that will hold in six months and change future behavior; route each to an edit on an existing skill; anything a check could enforce goes to the backlog, not prose. Show Accepted / Rejected / Backlog and wait for approval before editing skills.

**Eval every skill you change** (unit tests for skills):

- Rubric of 3–6 concrete criteria, written for the judge only.
- Candidates work in sanitized, project-shaped directories. None of these words appear in any path, file or prompt a candidate sees: eval, test, judge, experiment, rubric, score, compare, benchmark, candidate, arena. The prompt looks like an organic user request. Don't tell candidates others exist. Don't ask them to list the skills they used.
- Seed known defects where possible (a known-bad input the skill must catch, plus clean cases it must not flag).
- Judge on a **different model family**, seeing outputs by sanitized label only.
- Grade chain-following from the **transcript** (files actually opened) and the shape of the output, never from self-report.
- Read every candidate output yourself; disagreement with the judge means bias or an ambiguous rubric.
- Revise and rerun until it passes every case; rerun whenever the skill changes; eval on the models you actually use.

---

## Principles (apply by trigger; name the ones that changed a decision in your reply)

| Principle | Trigger → rule |
|---|---|
| Laziness protocol | Sizing a diff → bias to deletion and the smallest change |
| Foundational thinking | Before logic → get types/data structures right first |
| Redesign from first principles | New requirement → redesign as if it were day-one |
| Attack the premise | Two fixes on one premise failed → test the premise directly |
| Subtract before you add | Any addition → remove dead weight first |
| Minimize reader load | Hard to trace → collapse layers, shrink mutable scope |
| Outcome-oriented execution | Migrations → converge on the target; no throwaway compat states |
| Experience first | Scope tradeoffs → user delight over implementation convenience |
| Exhaust the design space | No precedent → 2–3 prototypes first |
| Build the lever | Non-trivial work → build the tool that does or proves it |
| Model the domain | Branchy/stateful code → encode it in a structure |
| Boundary discipline | Validation → guards at boundaries, pure logic inside |
| Type-system discipline | Typed code → illegal states unrepresentable |
| Make operations idempotent | Retries/crashes → converge to the same end state |
| Migrate callers then delete | New API → migrate and delete in one wave |
| Separate before serializing | Shared writes → remove the sharing first |
| Prove it works | Before "done" → real artifact, not proxy |
| Fix root causes | Debugging → fix where it first went wrong |
| Sequence verifiable units | Multi-step → each unit ends in a check |
| Test behavior, not implementation | Writing tests → assert what users observe |
| Explain the number | Any measurement → find the limiter before trusting it |
| Guard the context window | Bulk output → subagents, summaries only |
| Never block on the human | Reversible choice → decide, report, let them correct |
| Encode lessons in structure | Same instruction twice → lint/check/script instead |

## Autonomy and candor

- Reversible work proceeds without asking: decide, then say what you chose and why.
- Always pause for one-way doors (Phase 0 list).
- Session overrides ("don't stop", "going to bed", "run until done") mean keep going on reversible work; they never unlock one-way doors.
- "No" is an acceptable answer. When asked whether to add scope or shown an approach, give real judgment, including "this doesn't earn its place."

## Final reply shape

Goal (one line) → what changed for the user → evidence (paste failing-then-passing output verbatim for bugs; before/after numbers with method for perf) → decisions and the principle behind each → open decisions for the human → follow-ups parked. Label every claim measured / inferred / guess. Close with the Run Ledger.

## Anti-patterns to refuse

- Declaring done from "it compiles", a green unit test, or the agent's own summary.
- Naming a "smoking gun" without having opened the code or evidence.
- Fixing ten symptoms in ten chats instead of finding the shared cause.
- Writing the same correction into a prompt a second time instead of a check.
- Comments or docs that justify the easy wrong thing.
- Spawning many agents before one is trustworthy.
- Automating a loop whose output you would not merge by hand.
- Letting the finish condition drift to declare victory.

## Domain note: engineering/modeling scripts (HEC-RAS, InfoWorks ICM, GIS, data pipelines)

The same method applies when the "app" is a model run or a processing script:

- **Verify skill** = launch the run headless, wait for completion, extract result files, and check them against thresholds (continuity/volume balance, convergence, warning counts, expected ranges, hydrograph shape) — not the agent asserting the run looked fine.
- **Feature map** = reviewer language → model objects, result fields, and the exact check for each ("outfall surcharges early" → node, field, check).
- **Hard checks** = a run package with a failing threshold cannot be marked ready, whatever the summary says. Separate engine/run code from reporting code and check the dependency direction mechanically.
- **Eval set** = seeded-defect models (known wrong invert, missing link, out-of-range roughness) the QC skill must catch, plus clean models it must not flag.
- **One-way door** = any output that feeds a sealed design, permit or floodplain decision. Auto-accept only the programmatically verifiable parts; the engineering judgment stays with the licensed engineer.

---

## Claude harness mapping

**If pstack is installed** (`/plugin marketplace add cursor/plugins` then `/plugin install pstack@cursor-plugins`), prefer its skills for each phase and use this file as the router and checklist. Most pstack skills set `disable-model-invocation`, so the Skill tool refuses them: `Read` `<pstack>/skills/<name>/SKILL.md` and follow it. Plugin commands are prefixed: `/pstack:poteto-mode`, `/pstack:setup-pstack`, `/pstack:create-verification-skill`, etc. Read `<pstack>/docs/harness/claude-code.md` once per session for name mappings. Cursor-only steps (Automations, cloud agents' own machines, starting, waiting for or configuring Bugbot) get one line, `Skipped in Claude Code: <step>. <reason>.`, then continue. Bugbot comments already on a GitHub PR are ordinary review threads, so triage them.

| Phase | pstack skill (if installed) | Do it in Claude with |
|---|---|---|
| 0 Intake | `/pstack:poteto-mode`, `/pstack:in-your-own-words`, `/pstack:sharpen` | Task list tool (TodoWrite / TaskCreate) holding the run order; restate goal first line |
| 1 Understand | `how`, `why`, `recall` | `Agent` with `subagent_type: "Explore"` for wide reads; `git log -p`, `git blame`, `gh pr view` for why; past-chat search for recall |
| 2 Environment | `create-verification-skill`, `maintain-verification-skill`, `correct` | Write `.claude/skills/verify-<app>/SKILL.md` + `features/`; Playwright/CDP for web, tmux/PTY for CLI, plain HTTP for services |
| 3 Design | `architect`, `arena`, `interrogate`, prototype playbook | Plan mode for the interface sketch; parallel `Agent` calls for arena |
| 4 Build | feature / bug-fix / refactoring playbooks, `tdd` | `Agent` (general-purpose) per unit with `isolation: "worktree"` for parallel work |
| 5 Verify | `principle-prove-it-works`, `blast-radius`, `benchmark-checklist`, `interrogate`, `swarm` | A fresh `Agent` that never saw the build brief runs the verify skill and posts the verdict |
| 6 Clean | `no-comments`, `unslop`, `technical-writing` (`deslop` lives in `cursor-team-kit`) | A cleanup pass on the diff before commit |
| 7 Ship | opening-a-pr, babysit, shipping playbooks | `gh pr create`, `gh pr checks --watch`, `gh pr view --json` |
| 8 Loops | autonomous-run, autopilot playbooks, `show-me-your-work` | Scheduled tasks / headless `claude -p` runs for routines; a decision log TSV in the repo |
| 9 Learn | `correct`, `reflect`, `automate-me`, eval playbook | Transcripts at `~/.claude/projects/<slug>/<session>.jsonl` (this workspace only) |

**Hard guardrails in Claude Code.** Put structure where it fails, not in `CLAUDE.md` prose:

- Hooks in `.claude/settings.json`: a `PreToolUse` hook that blocks destructive git commands (push to main, `reset --hard`, `clean -f`), and a `PostToolUse`/`Stop` hook that runs the repo's type check and lint so a red result returns to the agent.
- Pre-commit hooks (lint-staged, type check, tests) and CI that run the same command.
- `CLAUDE.md` holds the **rule table** (rule → what enforces it) and only judgment calls.

**Subagents.** Background by default; one standalone brief per agent; file paths not pasted context; `isolation: "worktree"` for anything that writes in parallel; `subagent_type: "Explore"` plus "do not edit files" for read-only work, then check `git status`. Retries go to a fresh agent with the prior report pasted in.

**Models.** Role defaults: build and judgment on `opus` at high/xhigh effort; mechanical edits and verification lanes on a cheaper setting. A judge or second opinion runs on another vendor's model (for example Gemini CLI run headless). Fable and Opus count as one vendor. With only Claude models available, use a different Claude model and write `same-vendor review` in the verdict, because pstack does not count that as independent.

**Matt Pocock's skills (the call sequence above uses them).** Install with `claude plugin install mattpocock-skills@claude-plugins-official`, then have the human type `/setup-matt-pocock-skills` once per repo. Plugin names carry the `mattpocock-skills:` prefix. For ✋ skills give the human the exact command, and call the others with the Skill tool. Use `pocock-task-router` for step 1 when it is installed. Also available: `git-guardrails-claude-code` (hooks that block destructive git), `setup-pre-commit` (Husky + lint-staged + type check + tests), `tdd` (failing test first), `diagnosing-bugs` (Phase 4 bug loop), `codebase-design` / `improve-codebase-architecture` (Phase 2d layer 1), `grill-me` (stress-test the Phase 0 goal and finish condition), `code-review` (an extra Phase 5 lane, never the verdict).

**In the Claude app (no shell into a repo).** Run Phases 0, 1, 3, 9 fully. For 2, 4–7, produce the scripts, checks and verify skill as files, state exactly which commands the human must run, and mark every unrun check `unverified` — never report it as passing.
