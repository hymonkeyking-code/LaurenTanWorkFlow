#!/usr/bin/env python3
"""Hard checks for the lean trust-ladder skill.
Usage: check_lean.py <out-dir> <v3-out-dir> <pstack-dir> <matt-skills-dir>   (exit 1 on any failure)"""
import re, sys, pathlib, yaml
out, v3dir, pstack, matt = map(pathlib.Path, sys.argv[1:5])
REL = {"claude": "claude/trust-ladder", "gemini": "gemini/.gemini/skills/trust-ladder", "cursor": "cursor/.cursor/skills/trust-ladder"}
fails, passes = [], 0
def check(name, ok, detail=""):
    global passes
    if ok: passes += 1
    else: fails.append(f"{name}{': ' + detail if detail else ''}")
matt_fm = {}
for p in matt.rglob("SKILL.md"):
    fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---", p.read_text(), re.S).group(1)); matt_fm[fm["name"]] = bool(fm.get("disable-model-invocation"))
ps = {p.name for p in (pstack / "skills").iterdir() if p.is_dir()}
poteto = (pstack / "skills/poteto-mode/SKILL.md").read_text()
ps_user = {p.parent.name for p in (pstack / "skills").glob("*/SKILL.md") if re.search(r"(?m)^disable-model-invocation: true", p.read_text())}
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import refs as R
n_pb = len(list((pstack / "skills/poteto-mode/playbooks").glob("*.md"))); n_pr = len([s for s in ps if s.startswith("principle-")])
cores = {}
for tool, rel in REL.items():
    d = out / rel; t = (d / "SKILL.md").read_text(); v3 = (v3dir / rel / "SKILL.md").read_text()
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S); check(f"{tool}: frontmatter", bool(m))
    fm = yaml.safe_load(m.group(1)) if m else {}
    check(f"{tool}: name", fm.get("name") == "trust-ladder"); desc = fm.get("description", "")
    check(f"{tool}: description ok", 0 < len(desc) <= 1024 and "<" not in desc)
    check(f"{tool}: SKILL.md at most 10000 chars", len(t) <= 10000, str(len(t)))
    check(f"{tool}: SKILL.md at most a quarter of v3", len(t) * 4 <= len(v3), f"{len(t)} vs {len(v3)}")
    cores[tool] = t[t.index("## The one rule"):t.index("\n## In ")]
    # references: slices of the reviewed long text, differing only by the patches recorded in refs.py
    refs = sorted(p.name for p in (d / "references").glob("*.md"))
    raw = R.raw_refs(v3); want = R.build_refs(v3)
    check(f"{tool}: reference file set matches refs.py", refs == sorted(want), str(refs))
    for name, text in raw.items():
        for block in re.split(r"(?m)^(?=## )", text):
            block = block.strip()
            if block.startswith("## Install and scope"): block = block.split("\n", 1)[1].strip()
            if block: check(f"{tool}: {name} source slice '{block.splitlines()[0][:40]}' is verbatim long version", block in v3)
    for name in refs:
        if name in want: check(f"{tool}: {name} equals its slice plus recorded patches", (d / "references" / name).read_text() == want[name][0])
    pointed = sorted(set(re.findall(r"`references/([a-z0-9-]+\.md)`", t)))
    check(f"{tool}: every pointer has a file", set(pointed) <= set(refs), str(set(pointed) - set(refs)))
    check(f"{tool}: every reference file is pointed to", set(refs) <= set(pointed), str(set(refs) - set(pointed)))
    for stage in R.STAGES:
        row = next((l for l in t.splitlines() if l.startswith("| `references/") and re.search(rf"\b{stage}\b", l)), "")
        f = re.search(r"`references/([a-z0-9-]+\.md)`", row)
        check(f"{tool}: stage {stage} is named in the References table and is a heading in that file",
              bool(f) and (d / "references" / f.group(1)).exists() and re.search(rf"(?m)^## {stage}\b", (d / "references" / f.group(1)).read_text()) is not None)
    lad = (d / "ladder.py").read_text() if (d / "ladder.py").exists() else ""
    check(f"{tool}: ladder.py ships next to SKILL.md", "def cmd_show" in lad)
    check(f"{tool}: ladder.py records the route as step 1 and ignores its own folder", '["1", "route"' in lad and "def dirty(" in lad and 'fh.write("*\\n")' in lad)
    check(f"{tool}: every ladder.py command form in SKILL.md exists in the script", all(f"def cmd_{c}" in lad for c in set(re.findall(r"(?m)^ladder\.py (\w+)", t))))
    for needle in ["## Every task, however small", "self-verified, no second agent available", "no change made", "ladder.py init <slug>", "ladder.py show <slug>",
                   "Could not reproduce", "## Token budget", "(+) marks this skill's own rules", "did not write the code", "commit each verified unit",
                   "by independent verifier <agent>", "test it before another fix", "the References table matches your need", "it prints the check result"]:
        check(f"{tool}: has '{needle}'", needle in t)
    everything = {str(f.relative_to(out)): f.read_text() for f in list(d.rglob("*.md")) + [out / "gemini/GEMINI.md", out / "cursor/.cursor/rules/trust-ladder.mdc"] if f.exists()}
    for stale in ["Phase ", "run order", "Call Card", "Result Card", "Route Card", "floor above", "Run Ledger", "same-vendor", "non-trivial", "--model", "the step you are on names it"]:
        hits = [k for k, v in everything.items() if stale in v]
        check(f"{tool}: no stale term '{stale.strip()}'", not hits, str(hits))
    for door in ["force-push to shared branches", "deploys", "data deletion", "customer messages"]:
        check(f"{tool}: one-way door '{door}' is in the skill and in pstack", door in t and door in poteto)
    check(f"{tool}: verification model claim matches pstack", "verification run on a cheaper model (pstack's `swarm workers` role)" in t and "Verification always runs on the `swarm workers` model" in poteto)
    if tool == "cursor":
        setup = (pstack / "skills/setup-pstack/SKILL.md").read_text()
        sec = t[t.index("## In Cursor"):]
        for role in ["swarm workers", "arena cross-judge pool"]:
            check(f"cursor: role '{role}' is named and exists in pstack setup", f"`{role}`" in sec and f"\n{role}:" in setup)
        check("cursor: 'auto never judges' is said of the cross-judge pool only, as in pstack setup", "`arena cross-judge pool`, where `auto` never judges" in sec and "`auto` value never judges" in setup and "interrogate reviewers" not in sec)
        check("cursor: no claim that poteto-mode runs numbered steps", not re.search(r"runs steps|steps \d", sec))
    m2 = re.search(r"among the (\d+) task-type playbooks", t); m3 = re.search(r"the (\d+) principles", t)
    check(f"{tool}: playbook and principle counts match source", bool(m2 and m3) and int(m2.group(1)) == n_pb and int(m3.group(1)) == n_pr)
check("lean core identical across claude/gemini/cursor", len(set(cores.values())) == 1)
c = cores["claude"]
steps = c[c.index("## Steps"):c.index("## Rules that decide outcomes")] + c[c.index("## Size decides"):c.index("## Steps")]
own, notskill = {"pocock-task-router"}, {"verify-<app>", "done means …", "/<name>"}
for m in re.finditer(r"`([^`]+)`( ✋)?", steps):
    name, hand = m.group(1), bool(m.group(2))
    if name in notskill: continue
    check(f"steps: `{name}` exists upstream", name in matt_fm or name in ps or name in own)
    if name in ps and name not in matt_fm: check(f"steps: pstack `{name}` is user-invoked upstream, as the key says", name in ps_user)
    if name in matt_fm: check(f"steps: hand mark on `{name}` matches Matt's frontmatter", hand == matt_fm[name], f"marked {hand}, source {matt_fm[name]}")
rows = re.findall(r"(?m)^\| (\d+b?) \|", steps)
check("steps table has 0-13 and 7b", {str(i) for i in range(14)} | {"7b"} <= set(rows), str(rows))
for rel, must in {"gemini/GEMINI.md": ["For every coding task", "self-verified", "customer messages"], "cursor/.cursor/rules/trust-ladder.mdc": ["For every coding task", "self-verified", "customer messages", "alwaysApply: true"]}.items():
    text = (out / rel).read_text() if (out / rel).exists() else ""
    for m in must: check(f"{rel}: has '{m}'", m in text)
print(f"{passes} passed, {len(fails)} failed"); [print("FAIL", f) for f in fails]; sys.exit(1 if fails else 0)
