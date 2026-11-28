#!/usr/bin/env bash
# Seeded-defect proof for test_ladder.sh: each defect put into ladder.py must make the tests fail. Usage: mutate_ladder.sh <path/to/ladder.py>
HERE="$(cd "$(dirname "$0")" && pwd)"; L="$1"; n=0; total=0
while IFS= read -r m; do total=$((total+1)); cp "$L" /tmp/lm.py; sed -i "$m" /tmp/lm.py
  if cmp -s "$L" /tmp/lm.py; then echo "NOT APPLIED  $m"; elif bash "$HERE/test_ladder.sh" /tmp/lm.py >/dev/null 2>&1; then echo "MISSED       $m"; else n=$((n+1)); fi
done <<'EOF'
s/if auto and not re.match/if False and not re.match/
s/(?m)^{re.escape(h)}(?!\[\\w-\])/(?m)^{re.escape(h)}/
s/return not c or c in (/return not c or False and c in (/
s/append(p, \["1", "route"/append(p, ["0", "inline"/
s/if any(r\[4\].strip().startswith("FAIL") for r in block)/if False/
s/fh.write("\*\\n")/pass/
s/PASS(\\+NOTES)? by independent/PASS by independent/
s/if (tree_mark(p) != mark.group(1)) if mark else changed:/if False:/
s/if (tree_mark(p) != mark.group(1)) if mark else changed:/if changed:/
s/    fails = \[\]; look_at(p)/    fails = []/
s/if a\[0\].endswith(".tsv") or ".." in a\[0\] or not re.fullmatch/if False and not re.fullmatch/
s/unicodedata.normalize("NFKC", visible(cell))/visible(cell)/
s/"noneyet", "notapplicable", "tbd", "tbc", //
s/need = 2 if/need = 0 if/
s/if fails: sys.exit(1)$/pass/
s/if late: print/if False: print/
s/if body\[-1\] is not verdicts\[-1\]/if False/
s/"--untracked-files=all", "--", ":\/"/"--untracked-files=all", "--", "."/
s/if path == own or path.startswith(".ladder\/"): continue/if path == own or ".ladder\/" in path: continue/
s/if path == own or path.startswith(".ladder\/"): continue/pass/
s/if base and now != "none" and not same_commit/if base and base.group(1) != "none" and now != "none" and not same_commit/
s/if at.endswith("+dirty"): fails.append/if False: fails.append/
s/elif not same_commit(at, head()): fails.append/elif False: fails.append/
s/elif dirty(p): fails.append/elif False: fails.append/
s/elif head() == "none": fails.append/elif False: fails.append/
s/if not visible(a\[2\]): die/if False: die/
s/if not visible(step) or not visible(skill): die/if False: die/
s/else rows) if any/else rows[1:]) if any/
s/encoding="utf-8-sig", errors="replace") as fh: return list/encoding="utf-8", errors="replace") as fh: return list/
s/("" if not old or old.endswith("\\n") else "\\n") + //
s/.replace("|", "\\\\|")//
s/, quoting=csv.QUOTE_NONE//
s/return os.path.join(top, ".ladder") if top else ".ladder"/return ".ladder"/
s/    need_ledger(slug)$/    pass/
s/    if a: need_ledger(a\[0\])$/    pass/
s/if ch.isalnum())$/if ch.isascii() and ch.isalnum())/
s/, "unknown", "pending"//
s/if unicodedata.category(ch) != "Cf"/if True/
s/if len(a) >= 3 and no_evidence(a\[-1\]): die/if False: die/
s/print(f"| {short(r\[0\], 12)} |/print(f"| {r[0]} |/
s/\[x.encode("utf-8", "replace").decode("utf-8") for x in sys.argv\[2:\]\]/sys.argv[2:]/
s/    parts = lines + \[git("diff", "HEAD") or git("diff") or ""\]/    parts = lines/
s/        if line.startswith("??"): parts.append/        if False: parts.append/
EOF
echo "seeded defects caught: $n of $total"; [ $n -eq $total ]
