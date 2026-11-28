## Intake

1. **Restate the goal** in one sentence and name the **smallest change** that meets it. Open every subagent brief, PR "Why" and final report with that goal.
2. **Write the finish condition** as checks a run can execute: `done means <observable state 1>, <state 2>, <old thing deleted>`. If it cannot be checked by running something, it is not a finish condition yet.
3. **Pick the playbook** from the router below. If none fits, or the work is large, cross-cutting or unattended, use pstack's `figure-it-out` skill (design the phases and decision log before any code).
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
