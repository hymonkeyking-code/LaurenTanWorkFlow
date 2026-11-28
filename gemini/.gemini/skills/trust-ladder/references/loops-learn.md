## Loops (scale only after the Environment through Ship stages are boringly reliable)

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

## Learn (make every correction the last of its kind)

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
- Judge on another vendor's model (Fable and Opus count as one vendor), seeing outputs by sanitized label only.
- Grade chain-following from the **transcript** (files actually opened) and the shape of the output, never from self-report.
- Read every candidate output yourself; disagreement with the judge means bias or an ambiguous rubric.
- Revise and rerun until it passes every case; rerun whenever the skill changes; eval on the models you actually use.
