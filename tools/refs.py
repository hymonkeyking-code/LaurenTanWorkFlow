"""Build the reference files of the lean trust-ladder skill from the long (v3) SKILL.md.

Each reference is a slice of the reviewed v3 text with the recorded patches below applied.
build_v4.py writes them with build_refs(); check_lean.py recomputes them and compares, so a
reference can differ from v3 only by a patch listed here.
"""
import re

STAGES = ["Intake", "Understand", "Environment", "Design", "Build", "Verify", "Clean", "Ship", "Loops", "Learn"]

FILES = {
    "call-sequence.md": ["Step-by-step call sequence"],
    "playbooks.md": ["Phase 0"],
    "env-design.md": ["Phase 1", "Phase 2", "Phase 3"],
    "build-ship.md": ["Phase 4", "Phase 5", "Phase 6", "Phase 7"],
    "loops-learn.md": ["Phase 8", "Phase 9"],
    "principles.md": ["Principles", "Autonomy and candor", "Final reply shape", "Anti-patterns"],
    "engineering-models.md": ["Domain note"],
}

# (old, new, why). Literal replacements, applied in order to every reference of every tool.
PATCHES = [
    ("each with its cards, then the ledger", "each with its ledger line", "the short file has ledger lines, not cards"),
    ("No size skips the floor above.", "No size skips \"Every task, however small\" in SKILL.md.", "the floor section was renamed"),
    ("A Route Card (type,", "A route line (type,", "the short file calls it the route line"),
    (" If the human did not ask for commits, leave the tree uncommitted and say the commit order you would use.", "",
     "pstack and Matt's implement commit each verified unit on the working branch"),
    ("In unattended runs a verdict is `VERIFIED`, `NOT VERIFIED` or `INCONCLUSIVE`, and inconclusive is never a pass.",
     "In a run designed with pstack's `figure-it-out`, each check is `VERIFIED`, `NOT VERIFIED` or `INCONCLUSIVE`, and inconclusive is never a pass. The ledger's verdict row keeps its own wording.",
     "those words are figure-it-out's per-check verdicts, not the ledger's verdict row"),
    ("Judge on a **different model family**, seeing", "Judge on another vendor's model (Fable and Opus count as one vendor), seeing",
     "arena Phase C: the judge is never from the parent's vendor"),
    ("must include a **different model family** (Claude via Claude Code headless, or another vendor) — a Gemini",
     "must include another vendor's model (Claude via Claude Code headless, for example): a Gemini", "same vendor rule, Gemini wording"),
    ("use **Figure it out** (design", "use pstack's `figure-it-out` skill (design", "name the real skill"),
    ("(Phase 0 list)", "(the list in SKILL.md)", "the list lives in the short file"),
    ("Close with the Run Ledger.", "Close with the compact ledger.", "the short file calls it the compact ledger"),
    ("holding the run order", "holding the steps", "the run-order block is gone"),
    ("Keep the run order as a checklist", "Keep the steps as a checklist", "the run-order block is gone"),
    ("Use the run order below to audit", "Use the steps in SKILL.md to audit", "the run-order block is gone"),
    ("(the call sequence above uses them)", "(the call sequence in `call-sequence.md` uses them)", "it now lives in another file"),
    ("A judge or second opinion runs on another vendor's model (for example Gemini CLI run headless). Fable and Opus count as one vendor. With only Claude models available, use a different Claude model and write `same-vendor review` in the verdict, because pstack does not count that as independent.",
     "A second opinion, or a judge between candidates, runs on another vendor's model (for example Gemini CLI run headless). Fable and Opus count as one vendor. With only Claude models available, skip the judge or second opinion and say so. A verifier only has to be an agent that did not write the code.",
     "pstack: a verifier is independent when it did not write the code; the vendor rule is for second opinions and arena judges"),
    ("Run Phases 0, 1, 3, 9 fully. For 2, 4–7, produce", "Run Intake, Understand, Design and Learn fully. For Environment and Build through Ship, produce", "stage names, not phase numbers"),
    ("review panels mix Fable 5.2, Opus 5.5 and Gemini 4 Neon so the judge is never the author's family.",
     "review panels mix Fable 5.2, Opus 5.5 and Gemini 4 Neon. An arena judge comes from a vendor other than the parent's, and Fable counts as Claude for that check.",
     "arena Phase C wording"),
    ("type `/poteto-mode <goal> + <how to check it>` — it picks the playbook and runs the other skills.",
     "type `/poteto-mode` with the goal and how to check it. It picks the playbook and runs pstack's other skills.", "the plus sign is not upstream; it runs pstack skills only"),
    ("With both libraries installed, use Matt's skills for steps 1, 2, 5 and 6 and `/poteto-mode` for steps 3, 4 and 7–13, where its playbooks already sequence the pstack skills.",
     "With both libraries installed, `/poteto-mode` runs pstack's playbook for the task (understand, design, build, verify, clean and its own PR), and the rows that name Matt's skills still need their own commands.",
     "poteto-mode runs pstack playbooks, not Matt's skills"),
    ("For ✋ skills show the Call Card and wait", "For ✋ skills show the exact request and wait", "cards are gone"),
    ("(scale only after Phases 2–7 are boringly reliable)", "(scale only after the Environment through Ship stages are boringly reliable)", "stage names"),
    ("(inline Phase ", "(inline: Phase ", "reads better once the phase becomes a stage name"),
    ("| Phase |", "| Stage |", "stage names"),
    ("Merge findings that share a root cause. Give each reviewer one lens (Skeptic for correctness, Architect for structure, Minimalist for what can be deleted), scale to the diff (one reviewer under 50 lines, two up to 200, three above), and run reviewers on another vendor's model.",
     "Merge findings that share a root cause. Reviewers come from pstack's `interrogate reviewers` list, which mixes vendors by default. Lauren's earlier `adversarial-review` skill (noodle repo) adds lenses: give each reviewer one lens (Skeptic for correctness, Architect for structure, Minimalist for what can be deleted), scale to the diff (one reviewer under 50 lines, two up to 200, three above), and review with the other vendor's model.",
     "the lens and size rules are from noodle's adversarial-review, not pstack's interrogate"),
    ("an extra Phase 5 lane", "an extra Verify lane", "stage names"),
    ("prefer its skills for each phase and use this file", "prefer its skills for each stage and use this file", "stage names"),
    ("and update it each phase;", "and update it each stage;", "stage names"),
    ("runtime (2a)", "runtime (Environment a)", "2a is also a step number in call-sequence.md"),
]

def _stages(text):
    """Phase numbers collide with the step numbers in SKILL.md, so name the stages instead."""
    text = re.sub(r"(?m)^## Phase (\d) — ", "## ", text)
    text = re.sub(r"(?m)^\| (\d) (" + "|".join(STAGES) + r") \|", r"| \2 |", text)
    text = re.sub(r"Phase 2([a-d])(?:–2([a-d]))?", lambda m: f"Environment {m.group(1)}" + (f"–{m.group(2)}" if m.group(2) else ""), text)
    text = re.sub(r"(?m)^\*\*2([a-d])\. ", r"**Environment \1. ", text)
    return re.sub(r"(?:the )?Phase (\d)", lambda m: f"the {STAGES[int(m.group(1))]} stage", text)

def transform(text):
    used = []
    for i, (old, new, _why) in enumerate(PATCHES):
        if old in text:
            used.append(i); text = text.replace(old, new)
    return _stages(text), used

def sections(v3):
    parts = re.split(r"(?m)^(?=## )", v3)
    return {p.splitlines()[0][3:].strip(): p for p in parts if p.startswith("## ")}

def _strip_rule(block):
    return re.sub(r"\n---\n*$", "\n", block.rstrip() + "\n")

def raw_refs(v3):
    """reference name -> untouched v3 slice"""
    sec = sections(v3)
    key = lambda start: next(k for k in sec if k.startswith(start))
    out = {name: "".join(_strip_rule(sec[key(s)]) + "\n" for s in starts).rstrip() + "\n" for name, starts in FILES.items()}
    preamble = v3[v3.index("\n# ") + 1 : v3.index("## The one rule")].split("\n", 1)[1].strip()
    harness = "".join(_strip_rule(sec[k]) + "\n" for k in sec if "harness mapping" in k).rstrip() + "\n"
    out["harness.md"] = "## Install and scope\n\n" + preamble + "\n\n" + harness
    return out

def build_refs(v3):
    """reference name -> (text, indexes of patches used)"""
    return {name: transform(text) for name, text in raw_refs(v3).items()}
