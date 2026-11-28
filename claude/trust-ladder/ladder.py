#!/usr/bin/env python3
"""Run Ledger tool for the trust-ladder skill.

  ladder.py init <slug> --done "<runnable finish check>"
  ladder.py add <slug> <step> <skill> <why> <expected> <result> <evidence>
  ladder.py verdict <slug> self <evidence>
  ladder.py verdict <slug> none <evidence>          (no product change, e.g. could not reproduce)
  ladder.py verdict <slug> independent <agent> <PASS|PASS+NOTES|FAIL> <evidence>
  ladder.py check <slug | path.tsv> [--auto-accept]
  ladder.py show <slug | path.tsv>

`add` and `verdict` print the step's one-line card, so the agent writes no prose around it.
`show` prints the compact ledger for the final reply and ends with the check result (exit 1 on FAIL).

`init` records step 1, the route. Ledgers live in .ladder/<slug>.tsv at the top of the repository, wherever the command is run; the folder ignores itself in git.
`check --auto-accept` passes only when the last verdict is PASS or PASS+NOTES by an independent verifier.
`check --auto-accept` also needs that verdict to be for the current commit with a clean tree.
Exit 1 on any invalid row or failed check."""
import csv, hashlib, os, re, subprocess, sys, unicodedata

HEADER = ["step", "skill", "why", "expected", "result", "evidence"]
STEP_OK = re.compile(r"^(REACHED|PARTIAL|NOT REACHED|SKIPPED \(n/a: .+\))$")
VERDICT_OK = re.compile(r"^((PASS|PASS\+NOTES|FAIL) by independent verifier .+|self-verified, no second agent available|no change made)$")
BRIEF_HEADINGS = ["## Goal", "## Done means", "## Run", "## Scope"]

csv.field_size_limit(sys.maxsize)
WHERE = None  # folder of the ledger being checked, so git looks at that repository and not the current folder
def git(*args):
    try: return subprocess.run(["git", *(["-C", WHERE] if WHERE and os.path.isdir(WHERE) else []), *args], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception: return None
def look_at(ledger):
    global WHERE
    WHERE = os.path.dirname(os.path.abspath(ledger))
def head():
    return (git("rev-parse", "--verify", "-q", "HEAD") or "")[:12] or "none"
def tree_mark(ledger):
    """short fingerprint of the uncommitted state, so a tree that was already dirty at init is not blamed on the task"""
    lines = dirty(ledger); top = git("rev-parse", "--show-toplevel") or ""
    parts = lines + [git("diff", "HEAD") or git("diff") or ""]
    for line in lines:
        if line.startswith("??"): parts.append(git("hash-object", "--", os.path.join(top, line[3:].strip().strip('"'))) or "")
    return hashlib.sha1("\n".join(parts).encode("utf-8", "replace")).hexdigest()[:8]
def same_commit(a, b):
    return a not in ("", "none", "unknown") and b not in ("", "none", "unknown") and (a.startswith(b) or b.startswith(a))
def dirty(ledger):
    """changed paths in the whole repo, ignoring ledger folders and this ledger file"""
    top = git("rev-parse", "--show-toplevel"); out = git("status", "--porcelain", "--untracked-files=all", "--", ":/") if top else ""
    own = os.path.relpath(os.path.abspath(ledger), top) if top else ""
    keep = []
    for line in (out or "").splitlines():
        path = line[3:].strip().strip('"').split(" -> ")[-1]
        if path == own or path.startswith(".ladder/"): continue
        keep.append(line)
    return keep
def die(msg):
    print(f"LEDGER FAIL\n  {msg}"); sys.exit(1)
def root():
    """one ledger folder per repository, wherever the command is run from"""
    top = git("rev-parse", "--show-toplevel")
    return os.path.join(top, ".ladder") if top else ".ladder"
def path_of(arg):
    return arg if arg.endswith(".tsv") else os.path.join(root(), f"{arg}.tsv")
def need_ledger(slug):
    if not os.path.exists(path_of(slug)): die(f"no ledger for '{slug}' at {path_of(slug)}; run init first, or pass the path of a ledger kept in another checkout")
def visible(text):
    return "".join(ch for ch in clean(text) if unicodedata.category(ch) != "Cf").strip()
def clean(cell):
    return " ".join(str(cell).encode("utf-8", "replace").decode("utf-8").split())
def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh: return fh.read()
def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh: return list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
def no_evidence(cell):
    c = "".join(ch for ch in unicodedata.normalize("NFKC", visible(cell)).lower() if ch.isalnum())
    return not c or c in ("na", "none", "noneyet", "notapplicable", "tbd", "tbc", "todo", "unknown", "pending", "nil", "null")
def append(path, row):
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    top = os.path.abspath(root()); ignore = os.path.join(top, ".gitignore")
    if os.path.abspath(path).startswith(top + os.sep) and not os.path.exists(ignore):
        with open(ignore, "w", encoding="utf-8") as fh: fh.write("*\n")
    old = read_text(path) if os.path.exists(path) else ""
    text = ("" if old.strip() else "\t".join(HEADER) + "\n") + ("" if not old or old.endswith("\n") else "\n") + "\t".join(clean(c) for c in row) + "\n"
    with open(path, "a", newline="", encoding="utf-8") as fh: fh.write(text)

def cmd_init(a):
    if len(a) != 3 or a[1] != "--done" or not a[2].strip(): die('usage: init <slug> --done "<runnable finish check>"')
    if a[0].endswith(".tsv") or ".." in a[0] or not re.fullmatch(r"\w(?:[\w ./-]{0,118}\w)?", a[0]): die("the slug is a short name such as fix-login: letters, digits, dot, dash, slash; no '..' and no .tsv ending")
    p = path_of(a[0])
    if os.path.exists(p) and os.path.getsize(p): die(f"{p} already exists; ledgers are append-only")
    append(p, ["1", "route", "route and finish condition", a[2], "REACHED", f"base {head()}; tree {tree_mark(p)}"]); print(f"started {p}")
def cmd_add(a):
    if len(a) != 7: die("usage: add <slug> <step> <skill> <why> <expected> <result> <evidence>")
    slug, step, skill, why, expected, result, evidence = a
    if clean(step).lower() == "verdict": die("use the verdict command for the verdict row")
    if not visible(step) or not visible(skill): die("step and skill cannot be empty")
    need_ledger(slug)
    if not STEP_OK.match(clean(result)): die(f"result '{result}' must be REACHED, PARTIAL, NOT REACHED or SKIPPED (n/a: <reason>)")
    if clean(result) == "REACHED" and no_evidence(evidence): die("a REACHED row needs an evidence pointer (command, path or commit)")
    if not clean(why) or not clean(expected): die("why and expected cannot be empty")
    late = any(len(r) == 6 and r[0].strip().lower() == "verdict" for r in (read_rows(path_of(slug)) if os.path.exists(path_of(slug)) else []))
    append(path_of(slug), [step, skill, why, expected, result, evidence])
    if late: print("note: this row follows a verdict. Record the verdict again once the steps are done; it must be the last row.")
    print(f"[{clean(step)}] {clean(skill)} | why: {clean(why)} | expected: {clean(expected)} | {clean(result)} | {clean(evidence)}")
def cmd_verdict(a):
    if a: need_ledger(a[0])
    if len(a) >= 3 and no_evidence(a[-1]): die("a verdict needs an evidence pointer (command, path or commit)")
    if len(a) == 3 and a[1] == "self":
        row = ["verdict", "inline", "the author cannot grade its own work", "a named verifier", "self-verified, no second agent available", a[2]]
    elif len(a) == 5 and a[1] == "independent" and a[3] in ("PASS", "PASS+NOTES", "FAIL"):
        if not visible(a[2]): die("the verifier needs a name")
        state = head() + ("+dirty" if dirty(path_of(a[0])) else "")
        row = ["verdict", a[2], "the author cannot grade its own work", "a named verifier", f"{a[3]} by independent verifier {clean(a[2])}", f"{a[4]}; head {state}"]
    elif len(a) == 3 and a[1] == "none":
        row = ["verdict", "inline", "nothing changed, so there is nothing to verify", "an untouched tree", "no change made", a[2]]
    else: die("usage: verdict <slug> self <evidence> | verdict <slug> none <evidence> | verdict <slug> independent <agent> <PASS|PASS+NOTES|FAIL> <evidence>")
    append(path_of(a[0]), row); print(f"[verdict] {clean(row[4])} | {clean(row[5])}")
def failures(p, auto=False):
    fails = []; look_at(p)
    if not os.path.exists(p): return [f"no ledger at {p}. Run init first, or pass the path of a ledger kept in another checkout"]
    try: rows = read_rows(p)
    except (OSError, ValueError, csv.Error) as e: return [f"cannot read ledger: {e}"]
    if not rows: fails.append("the ledger is empty")
    body = [r for r in (rows[1:] if rows and [c.strip() for c in rows[0]] == HEADER else rows) if any(c.strip() for c in r)]
    steps = [r for r in body if len(r) == 6 and r[0].strip().lower() != "verdict"]
    verdicts = [r for r in body if len(r) == 6 and r[0].strip().lower() == "verdict"]
    need = 2 if (verdicts and verdicts[-1][4].strip() == "no change made") else 3
    if len(steps) < need: fails.append(f"need at least {need} step rows, found {len(steps)}")
    for i, r in enumerate(body, 2):
        if len(r) != 6: fails.append(f"line {i}: {len(r)} cells, expected 6"); continue
        step, skill, why, expected, result, evidence = (c.strip() for c in r)
        ok = VERDICT_OK if step.lower() == "verdict" else STEP_OK
        if not ok.match(result): fails.append(f"line {i}: result '{result[:40]}' is not an allowed value")
        if result == "REACHED" and no_evidence(evidence): fails.append(f"line {i}: REACHED with no evidence pointer")
        if not why or not expected: fails.append(f"line {i}: missing why or expected")
    # a later row for the same step supersedes an earlier one (append-only log)
    last = {r[0].strip(): r[4].strip() for r in steps}
    open_steps = [s for s, res in last.items() if res in ("PARTIAL", "NOT REACHED")]
    no_change = bool(verdicts) and verdicts[-1][4].strip() == "no change made"
    if open_steps and not no_change: fails.append(f"steps still PARTIAL or NOT REACHED: {', '.join(open_steps)}")
    if no_change:
        changed = dirty(p); base = re.match(r"base (\w+)", steps[0][5].strip()) if steps else None; now = head()
        mark = re.search(r"; tree (\w+)", steps[0][5]) if steps else None
        if (tree_mark(p) != mark.group(1)) if mark else changed:
            fails.append("verdict says no change made, but the working tree differs from when the task started" + (": " + changed[0] if changed else ""))
        if base and now != "none" and not same_commit(base.group(1), now): fails.append(f"verdict says no change made, but HEAD moved from {base.group(1)} to {now}")
    if not verdicts: fails.append("no verdict row")
    else:
        v = verdicts[-1][4].strip()
        if body[-1] is not verdicts[-1]: fails.append("the verdict row must be the last row")
        block = []
        for r in reversed(body):
            if r in verdicts: block.append(r)
            else: break
        if any(r[4].strip().startswith("FAIL") for r in block): fails.append("a verifier's verdict is FAIL with no step after it: record the repair as a step row, then the new verdict")
        if auto and not re.match(r"PASS(\+NOTES)? by independent verifier ", v): fails.append(f"auto-accept needs PASS or PASS+NOTES by an independent verifier as the last verdict; it is '{v[:50]}'")
        elif auto:
            at = re.search(r"; head (\S+)$", verdicts[-1][5].strip()); at = at.group(1) if at else "unknown"
            if at.endswith("+dirty"): fails.append("auto-accept refused: the verdict was given on uncommitted changes")
            elif head() == "none": fails.append("auto-accept refused: there is no git commit to tie the verdict to")
            elif not same_commit(at, head()): fails.append(f"auto-accept refused: the verdict is for head {at}, the current head is {head()}")
            elif dirty(p): fails.append("auto-accept refused: the tree changed after the verdict: " + dirty(p)[0])
        if v.startswith("self-verified"):
            brief = p[:-4] + "-verify.md"
            text = read_text(brief) if os.path.exists(brief) else ""
            missing = [h for h in BRIEF_HEADINGS if not re.search(rf"(?m)^{re.escape(h)}(?![\w-])", text)]
            if not text: fails.append(f"self-verified needs a verifier brief at {brief}")
            elif missing: fails.append(f"verifier brief lacks {', '.join(missing)}")
            elif not re.split(r"(?m)^## Run(?![\w-]).*$", text, maxsplit=1)[1].split("\n## ", 1)[0].strip(): fails.append("verifier brief has nothing under ## Run")
    return fails
def cmd_check(a):
    auto = "--auto-accept" in a; a = [x for x in a if x != "--auto-accept"]
    if len(a) != 1: die("usage: check <slug | path.tsv> [--auto-accept]")
    fails = failures(path_of(a[0]), auto)
    if fails: print("LEDGER FAIL\n  " + "\n  ".join(fails)); sys.exit(1)
    print("LEDGER PASS" + (" (auto-accept gate: ledger side met)" if auto else ""))

def cmd_show(a):
    if len(a) != 1: die("usage: show <slug | path.tsv>")
    try: rows = read_rows(path_of(a[0]))
    except (OSError, ValueError, csv.Error) as e: die(f"cannot read ledger: {e}")
    if rows and [c.strip() for c in rows[0]] == HEADER: rows = rows[1:]
    short = lambda s, n: (s if len(s) <= n else s[: n - 1] + "…").replace("\\", "\\\\").replace("|", "\\|")
    print("| step | skill | result | evidence |\n|---|---|---|---|")
    for r in rows:
        if len(r) == 6: print(f"| {short(r[0], 12)} | {short(r[1], 28)} | {short(r[4], 60)} | {short(r[5], 70)} |")
    fails = failures(path_of(a[0]))
    print("\nLedger check: " + ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
    if fails: sys.exit(1)

if __name__ == "__main__":
    cmds = {"init": cmd_init, "add": cmd_add, "verdict": cmd_verdict, "check": cmd_check, "show": cmd_show}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds: print(__doc__); sys.exit(1)
    try: cmds[sys.argv[1]]([x.encode("utf-8", "replace").decode("utf-8") for x in sys.argv[2:]])
    except BrokenPipeError: sys.stderr.close(); sys.exit(1)
    except OSError as e: die(f"cannot write or read the ledger: {e.strerror or e}")
