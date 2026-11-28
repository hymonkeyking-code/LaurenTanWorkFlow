#!/usr/bin/env bash
# Seeded-defect proof for check_lean.py: each mutation must make it fail. Usage: mutate_lean.sh <out> <v3-out> <pstack> <matt-skills>
set -u; OUT=$1; V3=$2; PS=$3; MT=$4; HERE="$(cd "$(dirname "$0")" && pwd)"
C=claude/trust-ladder; G=gemini/.gemini/skills/trust-ladder; K=cursor/.cursor/skills/trust-ladder
run(){ name=$1; want=$2; shift 2; rm -rf /tmp/mutl && cp -r "$OUT" /tmp/mutl; ( cd /tmp/mutl && eval "$@" )
  o=$(python3 "$HERE/check_lean.py" /tmp/mutl "$V3" "$PS" "$MT"); rc=$?
  if [ $rc -eq 1 ] && echo "$o" | grep -q "$want"; then echo "CAUGHT   $name"; else echo "MISSED   $name (rc=$rc)"; echo "$o" | tail -2; fi; }
all(){ for f in $C $G $K; do sed -i "$1" $f/SKILL.md; done; }
export -f all; export C G K
run "dropped hand mark on to-spec"        "mark on .to-spec."          "all 's/\`to-spec\` ✋ then/\`to-spec\` then/'"
run "invented skill in the steps table"   "super-verify"               "all 's/\`code-review\` |/\`super-verify\` |/'"
run "pointer to a missing reference"      "every pointer has a file"   "rm $C/references/playbooks.md"
run "reference nobody points to"          "is pointed to"              "echo x > $G/references/extra.md"
run "one variant drifted"                 "core identical"             "sed -i 's/## Token budget (+)/## Token budget (+) /; s/One verifier by default/Two verifiers by default/' $K/SKILL.md"
run "reference edited outside refs.py"    "plus recorded patches"      "sed -i 's/Sequence verifiable units/Sequence big units/' $C/references/build-ship.md"
run "SKILL.md grew past the cap"          "at most 10000"              "head -c 1500 /dev/urandom | base64 >> $G/SKILL.md"
run "wrong playbook count"                "counts match"               "all 's/among the 22 task-type/among the 20 task-type/'"
run "Cursor names a role pstack lacks"    "exists in pstack setup"     "sed -i 's/\`arena cross-judge pool\`/\`arena judges\`/' $K/SKILL.md"
run "one-way door wider than pstack"      "customer messages"          "all 's/customer messages/messages to people outside the run/'"
run "old phase number back in a file"     "stale term 'Phase'"         "echo 'see Phase 4' >> $K/references/harness.md"
run "stage sent to the wrong file"        "stage Verify"               "all 's/| Build, Verify, Clean, Ship:/| Build, Clean, Ship:/'"
run "rule file says non-trivial again"    "For every coding task"      "sed -i 's/For every coding task/For any non-trivial task/' cursor/.cursor/rules/trust-ladder.mdc"
run "script lost its self-ignore guard"   "ignores its own folder"     "sed -i 's/def dirty(/def changed(/' $G/ladder.py"
run "poteto-mode step claim came back"    "runs numbered steps"        "sed -i 's/routes the task to a pstack playbook/runs steps 3 to 13/' $K/SKILL.md"
run "verdict phrase dropped from item 4"  "by independent verifier"    "all 's/by independent verifier <agent>/by a verifier/'"
rm -rf /tmp/mutl
