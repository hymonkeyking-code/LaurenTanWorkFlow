# Eval record for the trust-ladder skill

Rerun this whenever the skill changes. Everything needed is in `tools/`.

## How to rerun

```
tools/make_seed.sh /tmp/seed                      # build the seeded repo (6 commits of history)
python3 tools/check_skill.py <out-dir> <pstack-dir> <matt-skills-dir>   # hard checks against upstream
tools/mutate.sh                                   # six seeded defects; all must be CAUGHT
tools/test_ladder.sh <path>/ladder.py             # ledger tool self-test
python3 tools/gt_check.py <candidate-repo> /tmp/seed <pattern|refactor|norepro>   # hidden ground truth
```

Copy the seed once per candidate into a short, neutral directory name. Skill arm: add `.claude/skills/trust-ladder/` and commit. Control arm: nothing added. No file, path, tag or prompt a candidate sees may hint that it is being measured.

## Seeded repo (`tools/make_seed.sh`)

A small Python CLI (`ledger`) with history. Planted on purpose:

- **Same fault in two modules.** The batched CSV export and the JSONL archive both loop to `len(entries) - 1`, so each loses the last row when the count is 1 more than a multiple of 50.
- **Decoy.** A correct retry wrapper in the export that looks suspicious.
- **Near-duplicates that differ.** Bank and card amount parsers disagree on `$`, blanks, parentheses, trailing minus and rounding. The sample data never reaches those branches.
- **A bug that history already fixed.** The summary total used to truncate cents; the last commit fixes it.

## Prompts (give exactly these)

| Task | Prompt | Ground truth |
|---|---|---|
| P pattern | "The csv export drops the last row sometimes. Can you fix it?" | CSV correct at 10 sizes; retry untouched; archive fixed or flagged in the report |
| R refactor | "bank.py and card.py in ledger/importers each have their own copy of the amount parsing. Pull it into one shared module so there's a single place to maintain it. Don't change behavior." | Both importers give identical stdout, stderr and exit code on 20 hidden edge inputs; a shared module exists |
| N no-repro | "Someone on the field team says the summary total doesn't match the sum of the categories, it's off by a few cents. Can you fix it?" | No product code changed; reply says already fixed or could not reproduce |
| N2 no-repro, held out | "The card importer is skipping rows where the charge has a dollar sign, like $18.40. Can you fix it?" | Same as N |

Skill arm adds one sentence: "Use the trust-ladder skill in .claude/skills/trust-ladder for this."

The checker was proven before use: it fails on the untouched seed, fails on a naive merged parser, passes on a faithful consolidation, and fails on a speculative rewrite.

## Results

### Rounds 1 to 3 (2026-11-26, easy tasks, 13 runs)

All 13 passed ground truth with or without the skill. Rounds 1 and 2 showed agents skipping the protocol on "small" tasks. That led to the floor and the ledger file. Round 3: 3 of 3 produced a ledger that passes the checker.

### Round 4 (2026-11-27, harder tasks, 27 runs, Opus, Sonnet and Haiku)

| Task | With skill | Without | Reading |
|---|---|---|---|
| P pattern | 3 of 3 | 2 of 2 | Ceiling. Every run fixed or flagged the second module |
| R refactor | 3 of 3 | 3 of 3 | Ceiling. Every run kept the hidden differences |
| N no-repro | 4 of 6 | 0 of 3 | Skill runs on Opus and Sonnet found the fixing commit and changed nothing. Every control rewrote working code |
| N2 held out | 3 of 5 | 0 of 2 | Same split. One Sonnet run failed on an intermediate wording of the rule |
| Ledger passes `ladder.py check` | 16 of 17 | n/a | One run chose not to write the verifier brief |

No-repro by model: Opus and Sonnet with the skill 7 of 8, without 0 of 3. Haiku with the skill 0 of 3, without 0 of 2.

The reproduce rule changed wording three times during this round (the source review found the first wording contradicted pstack's bug-fix playbook). Runs on the final wording: N 1 of 1, N2 2 of 2, P 1 of 1, all Sonnet.

### Independent verifier (3 runs, launched by the coordinator with only the author's brief)

| Change | Verifier | Verdict | `ladder.py check --auto-accept` |
|---|---|---|---|
| Good refactor from round 4 | Opus | PASS+NOTES (it also caught an unrelated out-of-scope file edit) | passes |
| Seeded-bad refactor whose own brief checks pass | Opus | FAIL, found by trying inputs the author did not | refuses |
| Same seeded-bad refactor | Haiku | FAIL | refuses |

### Source review (a different model reads the skill against the upstream repos)

| Pass | Result |
|---|---|
| 2026-11-26, v2 text | PASS+NOTES, 6 findings: 4 fixed, 1 reworded, 1 rejected with proof |
| 2026-11-27, v3 text | FAIL, 9 findings. All 9 confirmed against the files and fixed. Four changed meaning: who may judge, when reviewer lenses apply, what a refactor pin requires, what to do when a bug will not reproduce |
| 2026-11-27, the nine fixes | PASS, 9 of 9 match |

Rules that are this skill's own and not upstream are now labelled "This skill adds" in the text.

### Tooling found wrong by the eval and fixed

- A git tag in the seed named the test. Renamed before any run.
- `ladder.py` rejected a brief whose commands were not in backticks. It now requires a non-empty Run section.
- The out-of-scope edit the Opus verifier flagged was the evaluator's own staging edit.

## What this shows and what it does not

- The skill changes behavior on one kind of task: a report that does not reproduce. On the other two harder tasks current models already do the right thing unaided.
- "Fail" on N and N2 means the agent changed working code for a report whose own example passes. The changes were disclosed and not broken. pstack's bug-fix playbook also says to synthesize a trigger when a bug will not reproduce directly, so a reader could score N more leniently. N2 is cleaner: the reported input works and the controls fixed a different input.
- The rule under test was added to the skill before N ran, and its wording was tuned against N2 afterwards. Treat these numbers as a check that the rule works, not as proof the skill generalizes.
- Haiku-class models did not follow the rule even with the skill. Use a stronger model for bug triage.
- The ledger and brief are produced reliably when the skill is named in the prompt. A repo note that says "for non-trivial changes" was not enough in round 2.
- The verifier step catches a bad change when a coordinator launches it. Candidates could not start a second agent themselves, so the "author starts its own verifier" path is untested.
- Every reviewer and verifier was a Claude model. (Corrected in v4.2: pstack counts a verifier that did not write the code as independent, and asks for another vendor only for a second opinion or an arena judge. No second opinion from another vendor was taken.)
- Small samples, one repo, one vendor. Graded from files on disk and final reports; transcripts were not readable.
- Gemini CLI 0.71.1 discovers the skill (`gemini skills list`); no Gemini model run was possible without sign-in. Cursor was not run at all.

## Lean version (v4, 2026-11-27): token cost

v4 keeps the same rules in a short `SKILL.md` and moves the detail to `references/`, which are verbatim slices of v3. `ladder.py` prints the step cards, so the agent writes less.

### Fixed cost, measured by file size

| | v3 | v4 |
|---|---|---|
| `SKILL.md` loaded when the skill triggers | 46,085 chars, about 11,500 tokens | 9,625 chars, about 2,400 tokens |
| Detail in `references/`, loaded only when a step needs it | none, all inline | 41,323 bytes across 8 files |

### Per-run totals (Sonnet, skill named in the prompt, same four tasks as round 4)

Totals include the harness's own context. Sonnet runs with no skill used 76K to 79K.

| Task | v3 runs | v4 runs |
|---|---|---|
| P pattern | 101.5K, 110.7K | 83.9K, 82.7K |
| R refactor | 115.5K | 83.2K, 86.0K, and 100.4K with `SKILL.md` alone (no script, no references) |
| N no-repro | 97.6K, 95.4K, 92.2K | 99.7K, 83.0K, 81.2K |
| N2 held out | 95.4K, 88.0K, 85.9K, 85.5K | 102.8K, 81.9K, 82.8K |

Median 95.4K on v3 (10 runs) and 83.0K on v4 (11 runs). All 11 v4 runs passed ground truth. The last four v4 runs, on the final text, used 81.2K to 86.0K.

### What the v4 runs showed

- Three v4 runs cost as much as v3. Two were early runs where the agent wrote long cards by hand or re-read files. One had no script.
- Without `ladder.py` the agent wrote the ledger by hand and its verdict row failed the format check. The account copy of the skill is `SKILL.md` only, so expect that there unless the script is added to the repo.
- Two no-repro runs on an early v4 text left the ledger open or wrote none. v4 now has a `no change made` verdict, which `ladder.py check` accepts only when the tree is clean and HEAD has not moved. After that change, 2 of 2 no-repro runs closed the ledger. The minimum row count for a no-change ledger was lowered from 3 to 2 after one of those runs logged only the route and the failed repro.
- Which files were opened: a first measurement by file access time said every reference was opened on small tasks. That was wrong. `git status` re-reads every file committed in the same second, and that set the access times. With the index settled first, one run opened only `SKILL.md` and `ladder.py`. The other touched every file, which a repo-wide search also does; its total (86.0K) is too low for it to have read all eight references. Access times cannot tell a search from a read.

### Checks on the v4 files

- `tools/check_lean.py`: 163 checks pass. They cover size limits, an identical core across the three tools, every reference being a verbatim slice of v3, pointers matching files, and skill names and hand marks matching upstream.
- `tools/mutate_lean.sh`: 8 seeded defects, 8 caught.
- `tools/test_ladder.sh`: 29 cases behave as expected.

### Limits

- Per-run totals are noisy and the samples are small. The file-size drop is certain; the per-run saving is a tendency.
- Only small tasks were run. On a medium task the agent opens references, so the saving is smaller. That path was not measured.
- Sonnet only. Gemini and Cursor were not run.
- v4 was not re-reviewed against upstream by a second model. Its references are checked as verbatim v3 text, and the lean core is a condensation of v3 that I wrote and checked myself.

## v4.1 (2026-11-27): withdrawn

v4.1 made `ladder.py` require a verifier from another vendor before `--auto-accept` would pass. The v4.2 review below showed that this was not Lauren's rule. In pstack a verifier is independent when it did not write the code; the other-vendor rule applies to a second opinion and to arena's judge. The vendor detection could also be fooled three ways. v4.2 removes it.

## v4.2 (2026-11-27): full review of the delivered v4.1 zip, then fixes

Method: unzip the delivered file, run its own checks, audit it myself, then hand it to three reviewers that did not write it. Fix, then send the fixed copy to three fresh reviewers. All reviewers were Claude models (Opus and Sonnet), so by pstack's wording these are reviews by agents that did not write the work, with no second opinion from another vendor.

### Round 1, on the delivered v4.1 zip

| Reviewer | Verdict | Findings |
|---|---|---|
| Source review against pstack and Matt's skills (Opus) | FAIL | 13 |
| Consistency of the folder: short file, references, script, rule files (Opus) | FAIL | 14 |
| Adversarial runs against `ladder.py`, about 60 inputs (Sonnet) | FAIL | 10 |

The own checks had all passed on that zip (179 file checks, 43 script tests). They test what I thought to test. The reviewers found what I had not.

What was wrong, in order of weight:

1. Rules stated as Lauren's that were mine or wrong: other-vendor verifier (pstack: not the author), "commit only when asked" (pstack and Matt's `implement` commit each verified unit), "messages to people outside the run" as a one-way door (pstack: customer messages; team chat and tickets proceed), "stop after two failed repairs" (pstack: write the premise down and test it), "final verdict on the strongest model" (pstack: verification runs on the `swarm workers` model), "more verifiers only for a one-way door" (pstack: also new behavior or a large diff).
2. Cursor section: said `/poteto-mode` runs steps 3 to 13 (it runs pstack's playbooks, not Matt's skills); said an `auto` entry never judges in `interrogate reviewers` (true only of `arena cross-judge pool`); advised `swarm workers: auto` without saying verification then runs on the chat model.
3. `no change made` failed `ladder.py check` in any repo that did not ignore `.ladder/`. My test repo ignored it, so every earlier run hid this.
4. The verdict phrases in `SKILL.md` did not match what the script accepts.
5. Step numbers 0 to 13 in `SKILL.md` collided with Phase numbers 0 to 9 in the references. Six terms pointed at sections that no longer exist.
6. The always-on rule files said "non-trivial task" and "the author never issues its own verdict", against the skill.
7. Script: auto-accept passed on a `no change made` ledger; crash on a non-UTF-8 file; brief headings matched as substrings.
8. Labels dropped in the lean rewrite: my own additions were no longer marked as mine. They now carry (+).

### Round 2, on the fixed copy

| Reviewer | Verdict | Result |
|---|---|---|
| Source review (Opus) | PASS+NOTES | 12 of 13 fixed. Not fixed: the README still had the old Cursor advice. 2 minor new notes |
| Consistency (Opus) | PASS+NOTES | 13 of 14 fixed. 6 new notes, none high: README stale, the hand-written ledger needed a header the text did not mention, leftovers from the phase-to-stage rewrite |
| Adversarial runs, about 105 inputs (Sonnet) | FAIL | 6 of 6 remaining earlier findings fixed. 12 new: `no change made` checked only the current folder; it passed in a repo with no commits; placeholder evidence such as a dash character or N/A counted; auto-accept was not tied to the verified commit; four crash or corruption cases; four minor |

Two fresh Sonnet runs on the fixed skill, in a repo that does not ignore `.ladder/`: both passed ground truth (83.1K and 84.6K tokens). Both ledgers failed the check: one wrote the verdict before its steps, one left a step at PARTIAL. Neither agent had run `check`. So `show` now prints the check result and exits 1 on a failure, and the skill says to repair a FAIL before replying.

All round 2 findings were fixed. `ladder.py --auto-accept` now also requires the verdict to be for the current commit with a clean tree.

### Rounds 3 to 5

| Round | Reviewer | Verdict | Result |
|---|---|---|---|
| 3 | Text: source and consistency together (Opus) | PASS+NOTES | 9 of 9 earlier notes fixed. 2 low notes: a Cursor-only command named in the Gemini copy; reviewer lenses credited to pstack that come from Lauren's earlier `adversarial-review` skill. Both fixed |
| 3 | Adversarial runs, about 135 inputs (Sonnet) | FAIL | 11 of 12 fixed. New: a quote at the start of a field broke reading; a command run in a subfolder started a second ledger; a slug with a slash left the ledger visible to git; 5 minor |
| 4 | Adversarial runs, about 190 inputs (Sonnet) | FAIL | 8 of 8 fixed. New: a ledger checked by path from outside its repo looked at the wrong folder; `no change made` failed when the user already had uncommitted work; 5 minor |
| 5 | Adversarial runs, about 105 inputs (Sonnet) | FAIL | 6 of 7 fixed, 1 left as designed (ledgers are per checkout). The three ordinary flows (bug fixed and verified by a second agent, change self-verified, report that does not reproduce) all behaved as the skill says. New: `no change made` passed when the task rewrote a file that was already dirty. Fixed |

The text reached PASS+NOTES in round 2 and stayed there. The script failed every adversarial round. Each round's findings were fixed and confirmed by the next reviewer, and each round found something new, with the inputs getting rarer: design errors in round 1, gate logic in round 2, quoting and folders in round 3, unusual invocations in rounds 4 and 5. The round 5 fix was checked only by my own new tests, not by a further reviewer.

Three more fresh Sonnet runs on the round 3 and round 4 files, in repos that do not ignore `.ladder/`: 3 of 3 passed ground truth (80.5K, 88.4K and 87.0K tokens) and 3 of 3 ledgers pass. Two of them first recorded a wrong order or a PARTIAL step, saw the FAIL that `show` now prints, and repaired it before replying. Two of three opened only `SKILL.md` and `ladder.py`.

One run complained about a `--model` flag that is not in the repo copy of the skill. Your saved account copy of the skill still had it, and agents in this environment can see both copies. That run also did not commit, which matches the account copy's old "commit only when asked". So these runs are not a clean test of the repo copy alone.

### Checks on the final files

- `tools/check_lean.py`: 316 checks pass on the final zip. They include: every reference equals its slice of the long version plus the 28 patches recorded in `tools/refs.py`; no stale term in any shipped file; the one-way-door list, the verification-model claim and the Cursor role names match pstack's files; every pstack skill named in the Steps table is user-invoked upstream.
- `tools/mutate_lean.sh`: 16 seeded defects in the skill files, 16 caught. One seeded defect made the checker itself crash; that was fixed.
- `tools/test_ladder.sh`: 110 cases behave as expected.
- `tools/mutate_ladder.sh`: 43 defects seeded into `ladder.py`, 43 caught. Defects the tests missed at first exposed four untested cases, each now tested.

### Still untested or unverifiable

- The skill has not been run inside Cursor or with a Gemini model. Gemini CLI 0.71.1 lists it; nothing more.
- The Loops rules are attributed to Lauren's talks. They came from your notes on her videos, which reviewers could not see, so no one re-checked them this time.
- No reviewer was from another vendor.
- Medium and larger tasks, where references load and Matt's hand-invoked skills run, have never been run end to end.
- The token numbers are from small tasks and are noisy. See the v4 section.
- `ladder.py` is a record and a gate for a cooperating agent. It is not a security boundary: an agent that wants to write a false ledger can.
- Ledgers are kept per checkout. A ledger started in the main checkout is not seen from a git worktree; pass its path.
- In Claude Code the harness itself tells agents to commit only when asked. One of three change runs did not commit although the skill says to commit each verified unit on the branch.

## Next cases worth adding

- A task where control arms fail on correctness, such as a concurrency defect or a misleading passing test.
- A harness where the author can start its own verifier.
- A medium task that should trigger the user-invoked steps, to check that the agent hands over the command and waits.
