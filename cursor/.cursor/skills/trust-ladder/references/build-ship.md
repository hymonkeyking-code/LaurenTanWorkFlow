## Build

- **Sequence verifiable units.** Break the work into small units that each end in a check. Build, verify, commit each before starting the next. Order commits so the history proves itself. Work on a branch or worktree off trunk, never on the default branch.
- **Bugs: failing repro lands before the fix** in history (failing test first when a cheap local test path exists; prefer no new test over a bad one that mostly tests mocks, timing or internals). Reproduce it yourself on the real surface, and ask the human to reproduce only with a stated reason the harness cannot reach it. Every shipped line traces to runtime evidence. A "might help" guard is a hypothesis and does not ship. When evidence refutes a hypothesis, revert what it motivated. Run the reporter's own example first. If it won't reproduce directly, synthesize the trigger, tighten conditions or instrument until it fires, and check the history for a fix that already matches the report. The loop must show the failure the reporter described, not a different one nearby: wrong bug, wrong fix. With no confirmed repro, author no fix. Reply `Could not reproduce` with what you tried, or name the commit that already fixed it. This skill adds one rule: a nearby failure you find on the way is a separate finding, and you fix it only after the human confirms it is what they saw. After a fix, search for the same fault elsewhere and fix or report every instance. After two failed fixes sharing one premise, write the premise down and test it directly.
- **Throughput checkpoint** before any fan-out, four items (mark `n/a: <reason>` if not applicable): blocking first steps; independent workstreams (disjoint files parallelize, shared writes serialize); shared mutable state (split the target first, serialize only for real invariants); smallest safe decomposition (name why if one worker is best).
- **Delegation briefs** stand alone: goal, exact scope (file paths), the named data shape, success criteria, how to verify, report format (`PASS` / `ISSUES` / `BLOCKED` with evidence). Pass file pointers, not pasted context. Give retries and follow-ups to a **fresh** agent with the original brief plus the prior report. With no bar stated, a delegate's change must be no worse than its base and pass its own tests, and it adds no gate above its brief.
- **You own every subagent's output.** Read the diff yourself and write your own summary.
- **Build the lever.** For any bulk or repeated edit, write the codemod/script/generator that does it, so a reviewer can rerun it.
- **Refactors pin behavior first** with a characterization test, snapshot or equivalence harness, and rerun it after every step. This skill adds two rules: give the pin an input for each branch you will move, and when near-duplicates differ, list each difference and keep it unless the human says to unify.
- **Migrate callers, then delete the legacy API in the same wave.** No compatibility shims that outlive the migration.

## Verify (correctness, with evidence)

- **Prove it works on the real artifact** with the verify skill: run the feature, read the actual value, inspect the actual output. Proxies do not count: "it compiles", file timestamps, cached output, self-reports, unit tests that only show a branch. "Inconclusive" or wrong-surface evidence is not a pass — say so.
- **When a check fails, suspect the observation method before the system.** Do the same when something passes too easily. In a run designed with pstack's `figure-it-out`, each check is `VERIFIED`, `NOT VERIFIED` or `INCONCLUSIVE`, and inconclusive is never a pass. The ledger's verdict row keeps its own wording.
- **Script the check** so it reruns deterministically; keep its output where the human can see it.
- **Numbers get vetted** with seven questions, each answered from a run. Why not double (name the limiter from a profile)? Was every side tuned the way production runs it? Does the result break a physical limit? Did anything error or return wrong output? Does it reproduce (at least 5 alternating runs, median and range)? Does it matter end to end? Did the work even happen inside the timed region? The verdict is faster, slower, no measurable difference, or inconclusive.
- **Independent verdict.** A verifier that did not write the code re-runs the gates, drives the load-bearing behavior live, audits the diff, and posts `PASS`, `PASS+NOTES` or `FAIL`. An author's verdict on its own work never counts; green CI or an approving bot review is not a verdict. The verifier compares `git diff --stat` with the brief's scope. Trust the artifact, never the author's summary. This skill adds two rules. The verifier tries at least one input the author did not. When you cannot start a second agent, write `.ladder/<slug>-verify.md` with `## Goal`, `## Done means`, `## Run` (exact commands and expected output) and `## Scope` (files allowed to change), so a fresh session or the human can issue the verdict without your reasoning.
- **Blast radius** for small-looking changes: find the one fact the change is safe because of and say how far down this ladder you proved it: (1) you said so, (2) you pointed at the line, (3) you walked the failure and it cannot reach, (4) you ran a script against the real code, (5) you reproduced it in the running app. Look where grep stops: library source and pinned version, timing, wire formats, DB columns, feature flags.
- **Interrogate** (adversarial, multi-model): adversaries try to break the change and keep only findings proven by a command, its output and the output the intent requires. Style opinions and hypothetical future risks are dropped. "No findings" is valid. Merge findings that share a root cause. Reviewers come from pstack's `interrogate reviewers` list, which mixes vendors by default. Lauren's earlier `adversarial-review` skill (noodle repo) adds lenses: give each reviewer one lens (Skeptic for correctness, Architect for structure, Minimalist for what can be deleted), scale to the diff (one reviewer under 50 lines, two up to 200, three above), and review with the other vendor's model.
- **Dial the intensity to cost:** 10 verifiers, 1 verifier, or self-verification are all legitimate settings. Verification is the dial for autonomy.
- **Block only** for a failing run at this head, a failed gate, a bug a user would hit, or a doc line the change made wrong. Problems the base already had get one line and a follow-up.

## Clean

- **Deslop** the diff: remove AI-generated verbosity, needless abstraction, defensive noise, one-caller wrappers.
- **No comments.** Strip comments that narrate history, justify a shortcut or turn one review remark into a fake global rule. If a comment claims a constraint, encode the constraint (type, lint, assertion, test) and delete the comment. Keep only license headers, public-API doc comments, issue or RFC links that explain what code cannot express, behavior forced by an external dependency you cannot reshape, and formatter or lint suppressions whose rule is faulty, pedantic or style-only. A reviewer that did not write the comments does this pass.
- **Unslop prose** (replies, docs, PR text): short declarative sentences, lead with what changes for the reader, each claim carries evidence or a label (measured / inferred / guess). Never hand the human a check you could have run.

## Ship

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
