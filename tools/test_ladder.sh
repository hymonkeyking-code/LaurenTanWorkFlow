#!/usr/bin/env bash
# Proves ladder.py passes a good ledger and fails each kind of bad one. Usage: test_ladder.sh <path/to/ladder.py>
L="$(realpath "$1")"; T=$(mktemp -d); cd "$T"; ok=0; bad=0
says(){ name=$1; want=$2; shift 2; out=$("$@" 2>&1); rc=$?; if [ $rc -eq 1 ] && echo "$out" | grep -q -- "$want"; then ok=$((ok+1)); else bad=$((bad+1)); echo "UNEXPECTED rc=$rc for: $name :: $out"; fi; }
expect(){ want=$1; name=$2; shift 2; out=$("$@" 2>&1); rc=$?; if [ $rc -eq $want ]; then ok=$((ok+1)); else bad=$((bad+1)); echo "UNEXPECTED rc=$rc for: $name :: $out"; fi; }
expect 0 "init" python3 $L init t --done "pytest -q passes"
expect 1 "init twice" python3 $L init t --done "x"
expect 0 "add reached" python3 $L add t 7b diagnosing-bugs "repro" "red run" REACHED "/tmp/r.py"
expect 1 "reached without evidence" python3 $L add t 9 inline "prove" "green run" REACHED "-"
expect 1 "invented result value" python3 $L add t 9 inline "prove" "green run" DONE "x"
expect 1 "skip without reason" python3 $L add t 8 code-review "review" "report" SKIPPED "x"
expect 0 "skip with reason" python3 $L add t 8 code-review "review" "report" "SKIPPED (n/a: one-line diff)" "-"
expect 0 "partial" python3 $L add t 9 inline "prove" "green run" PARTIAL "run 1"
expect 1 "check with no verdict" python3 $L check t
expect 0 "self verdict" python3 $L verdict t self "git diff"
expect 1 "check: open PARTIAL step" python3 $L check t
cp .ladder/t.tsv keep.tsv
sed -i '/PARTIAL/d' .ladder/t.tsv
expect 1 "check: self-verified without brief" python3 $L check t
printf '## Goal\nfix x\n## Done means\nall rows\n## Run\n`python3 r.py` prints OK\n## Scope\nledger/export.py\n' > .ladder/t-verify.md
expect 0 "check: self-verified with brief" python3 $L check t
says "auto-accept refuses self-verified" "by an independent verifier as the last verdict" python3 $L check t --auto-accept
printf '## Goal\nfix x\n## Done means\nall rows\n## Run\n\n## Scope\nx\n' > .ladder/t-verify.md
expect 1 "brief with an empty Run section" python3 $L check t
expect 0 "independent PASS" python3 $L verdict t independent verifier-2 PASS "/tmp/v.log"
says "auto-accept outside git is refused" "no git commit to tie the verdict to" python3 $L check t --auto-accept
mk(){ python3 $L init $1 --done "x" >/dev/null; python3 $L add $1 7 tdd "build" "green" REACHED "pytest" >/dev/null; python3 $L add $1 9 verify "prove" "green" REACHED "run.log" >/dev/null; }
mk p; python3 $L verdict p independent v1 PASS a.log >/dev/null; python3 $L verdict p independent v2 FAIL b.log >/dev/null; python3 $L verdict p independent v3 PASS c.log >/dev/null
expect 1 "one FAIL among the final verifiers fails the ledger" python3 $L check p
mk w; python3 $L verdict w independent v1 PASS a.log >/dev/null
python3 $L add w 10 inline "clean" "diff re-read" REACHED "git diff" | grep -q "note: this row follows a verdict" && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: no warning for a step after the verdict"; }
expect 1 "a step row after the verdict fails the check" python3 $L check w
python3 $L verdict w independent v1 PASS a.log >/dev/null
expect 0 "recording the verdict again after the late step passes" python3 $L check w
head -2 .ladder/p.tsv | tail -1 | grep -q "^1	route	" && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: init did not record step 1 route"; }
expect 1 "evidence of spaced hyphens is not evidence" python3 $L add p 9 inline "prove" "green" REACHED "- -"
mk q; python3 $L verdict q self ev >/dev/null
printf '## Goals\nx\n## Done means\ny\n## Runtime\nfoo\n## Scope\nz\n' > .ladder/q-verify.md
python3 $L check q 2>&1 | grep -q "verifier brief lacks ## Goal, ## Run" && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: Goals/Runtime accepted as Goal/Run"; }
printf '## Goal x ## Done means y ## Run ## Scope z' > .ladder/q-verify.md
expect 1 "brief headings must start a line" python3 $L check q
printf '## Goal\nx\n## Done means\ny\n## Run (commands)\nrun 5\xb0 check\n## Scope\nz\n' > .ladder/q-verify.md
expect 0 "brief with a heading suffix and a non-UTF-8 byte is read, not crashed on" python3 $L check q
cp .ladder/q.tsv bad.tsv; printf 'x\xb0\n' >> bad.tsv
python3 $L check bad.tsv 2>&1 | grep -q Traceback && { bad=$((bad+1)); echo "UNEXPECTED: traceback on a non-UTF-8 ledger"; } || ok=$((ok+1))
python3 $L show bad.tsv 2>&1 | grep -q Traceback && { bad=$((bad+1)); echo "UNEXPECTED: show traceback on a non-UTF-8 ledger"; } || ok=$((ok+1))
[ "$(python3 $L verdict q independent "$(printf 'ag\tent')" PASS ev | grep -c 'verifier ag ent |')" -eq 1 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: verdict card not cleaned"; }
[ "$(cat .ladder/.gitignore)" = "*" ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: .ladder does not ignore itself"; }
expect 0 "independent FAIL recorded" python3 $L verdict t independent verifier-2 FAIL "/tmp/v.log"
expect 1 "check refuses FAIL verdict" python3 $L check t
cp keep.tsv .ladder/u.tsv; python3 $L add u 9 inline "prove" "green run" REACHED "run 2" >/dev/null; python3 $L verdict u independent v PASS log >/dev/null
expect 0 "later REACHED supersedes PARTIAL" python3 $L check u
expect 0 "show prints a table" python3 $L show u
python3 $L show u | grep -q "^Ledger check: PASS" && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: show did not end with the check result"; }
expect 1 "show exits 1 and says FAIL on a ledger that fails the check" python3 $L show t
python3 $L show t | grep -q "^Ledger check: FAIL: " && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: show did not print the FAIL reasons"; }
[ "$(python3 $L show u | grep -c '^| ')" -ge 5 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: show table too short"; }
[ "$(python3 $L add u 10 inline "clean" "diff re-read" REACHED "git diff" | grep -c '^\[10\] inline | why: clean')" -eq 1 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: add did not print the card"; }
git init -q . && git config user.email t@example.com && git config user.name T && echo a > f.txt && git add -A && git commit -q -m base
python3 $L init n --done "reporter's example fails" >/dev/null; python3 $L add n 3 inline "read code" "cause located" REACHED "f.txt" >/dev/null; python3 $L add n 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null
expect 0 "no-change verdict recorded" python3 $L verdict n none "git status clean"
expect 0 "no-change verdict passes on a clean tree with no .gitignore entry, no brief needed" python3 $L check n
expect 1 "auto-accept refuses a no-change ledger: nothing was verified" python3 $L check n --auto-accept
rm .ladder/.gitignore
expect 0 "no-change verdict ignores an un-ignored .ladder folder" python3 $L check n
echo "*" > .ladder/.gitignore
[ -z "$(git status --porcelain)" ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: the ledger folder shows in git status"; }
python3 $L init m --done "reporter's example fails" >/dev/null; python3 $L add m 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null; python3 $L verdict m none "git status clean" >/dev/null
expect 0 "no-change ledger may be two rows: route and the failed repro" python3 $L check m
python3 $L init z --done "x" >/dev/null; python3 $L verdict z none "git status clean" >/dev/null
expect 1 "a no-change ledger with no repro attempt is refused" python3 $L check z
python3 $L init k --done "x" >/dev/null; python3 $L add k 7 tdd "build" "green" REACHED "pytest" >/dev/null; python3 $L verdict k self "pytest" >/dev/null
expect 1 "a changed tree still needs three step rows" python3 $L check k
echo b >> f.txt
expect 1 "no-change verdict refused when the tree has changes" python3 $L check n
git commit -qam sneaky
expect 1 "no-change verdict refused when HEAD moved" python3 $L check n
# second-round review cases
for e in "—" "–" "…" "." "N/A" "none"; do expect 1 "placeholder evidence '$e' is not evidence" python3 $L add n 9 inline "prove" "green" REACHED "$e"; done
expect 1 "an empty verifier name is refused" python3 $L verdict n independent "" PASS ev
expect 1 "an empty step is refused" python3 $L add n " " inline "w" "e" REACHED "f.txt"
R=$(mktemp -d); cd "$R"; git init -q . && git config user.email t@example.com && git config user.name T && mkdir sub && echo a > f.txt && echo b > sub/g.txt && git add -A && git commit -q -m base
mk a; python3 $L verdict a independent v1 PASS v.log >/dev/null
expect 0 "auto-accept: independent PASS on this commit, clean tree" python3 $L check a --auto-accept
python3 $L verdict a independent v2 PASS+NOTES v.log >/dev/null
expect 0 "auto-accept: independent PASS+NOTES" python3 $L check a --auto-accept
echo x >> f.txt
says "auto-accept refused: the tree changed after the verdict" "the tree changed after the verdict" python3 $L check a --auto-accept
python3 $L verdict a independent v3 PASS v.log >/dev/null
says "auto-accept refused: verdict on uncommitted changes" "given on uncommitted changes" python3 $L check a --auto-accept
git commit -qam change
python3 $L verdict a independent v4 PASS v.log >/dev/null
expect 0 "auto-accept passes again with a verdict on the new head" python3 $L check a --auto-accept
echo z >> f.txt; git commit -qam more
says "auto-accept refused: the head moved after the verdict" "the current head is" python3 $L check a --auto-accept
cd sub; python3 $L init s --done "x" >/dev/null; python3 $L add s 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null; python3 $L verdict s none "clean" >/dev/null
expect 0 "no-change ledger kept in a subfolder passes on a clean repo" python3 $L check s
echo y >> ../f.txt
expect 1 "no-change verdict from a subfolder sees a change elsewhere in the repo" python3 $L check s
cd "$R"; git checkout -q f.txt
N=$(mktemp -d); cd "$N"; git init -q . && git config user.email t@example.com && git config user.name T
python3 $L init e --done "x" >/dev/null; python3 $L add e 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null
echo a > f.txt && git add f.txt && git commit -q -m change; python3 $L verdict e none "clean" >/dev/null
says "no-change verdict refused when the first commit came after init" "HEAD moved from none" python3 $L check e
printf '1\troute\tw\te\tREACHED\tbase unknown\n7\ttdd\tw\te\tREACHED\tpytest\n9\tverify\tw\te\tREACHED\trun.log\nverdict\tbob\tw\te\tPASS by independent verifier bob\tv.log\n' > hand.tsv
expect 0 "a hand-written ledger with no header line passes" python3 $L check hand.tsv
[ "$(python3 $L show hand.tsv | grep -c '^| 1 | route')" -eq 1 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: show dropped the first row of a headerless ledger"; }
printf '\xef\xbb\xbfstep\tskill\twhy\texpected\tresult\tevidence\n' > bom.tsv; tail -n +1 hand.tsv >> bom.tsv
expect 0 "a ledger saved with a byte-order mark passes" python3 $L check bom.tsv
printf 'step\tskill\twhy\texpected\tresult\tevidence\n1\troute\tw\te\tREACHED\tbase unknown' > .ladder/nl.tsv; python3 $L add nl 7 tdd "w" "e" REACHED "pytest" >/dev/null
[ "$(wc -l < .ladder/nl.tsv)" -eq 3 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: rows merged when the file had no final newline"; }
python3 $L init u8 --done "$(printf 'x\xb0')" 2>&1 | grep -q Traceback && { bad=$((bad+1)); echo "UNEXPECTED: traceback on a non-UTF-8 argument"; } || ok=$((ok+1))
python3 $L add u8 7 tdd "w" "e" REACHED "pytest | tee x.log" >/dev/null; python3 $L add u8 9 verify "w" "e" REACHED "run.log" >/dev/null; python3 $L verdict u8 self ev >/dev/null
python3 $L show u8 | grep -q 'pytest \\| tee x.log' && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: a pipe in evidence breaks the show table"; }
printf '## Goal\nx\n## Done means\ny\n## Run-book\nfoo\n## Scope\nz\n' > .ladder/u8-verify.md
python3 $L check u8 2>&1 | grep -q "verifier brief lacks ## Run" && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: Run-book accepted as Run"; }
# third-round review cases
Q=$(mktemp -d); cd "$Q"; git init -q . && git config user.email t@example.com && git config user.name T && mkdir sub && echo a > f.txt && git add -A && git commit -q -m base
python3 $L init q --done "x" >/dev/null; python3 $L add q 7 tdd '"quoted" why' "e" REACHED "pytest" >/dev/null; python3 $L add q 9 verify "w" "e" REACHED '"unbalanced start' >/dev/null; python3 $L add q 10 inline "w" "e" REACHED "git diff" >/dev/null; python3 $L verdict q independent v PASS ok.log >/dev/null
expect 0 "a quote at the start of a field does not swallow later rows" python3 $L check q
[ "$(python3 $L show q | grep -c '^| ')" -eq 6 ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: show lost rows after a leading quote"; }
(cd sub && python3 $L add q 11 inline "w" "e" REACHED "from sub" >/dev/null); [ ! -e sub/.ladder ] && grep -q "from sub" .ladder/q.tsv && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: a command run in a subfolder started a second ledger"; }
says "add to a slug with no ledger is refused" "run init first" python3 $L add nosuch 7 tdd "w" "e" REACHED "pytest"
says "verdict on a slug with no ledger is refused" "run init first" python3 $L verdict nosuch self ev
python3 $L init fix/login --done "x" >/dev/null; [ -z "$(git status --porcelain)" ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: a slug with a slash leaves the ledger visible to git"; }
expect 0 "evidence in a non-Latin script is evidence" python3 $L add q 12 inline "w" "e" REACHED "报告"
for e in "n/a." "None." "unknown" "pending" "$(printf '\xe2\x80\x8b')"; do expect 1 "placeholder evidence '$e' is not evidence" python3 $L add q 12 inline "w" "e" REACHED "$e"; done
expect 1 "a verdict with no evidence is refused" python3 $L verdict q self ""
expect 1 "a verifier name of only a zero-width space is refused" python3 $L verdict q independent "$(printf '\xe2\x80\x8b')" PASS ev
python3 $L add q 'a|b' inline "w" "e" REACHED "z" >/dev/null; python3 $L show q | grep -q '^| a\\|b | ' && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: a pipe in the step column is not escaped"; }
PYTHONIOENCODING=utf-8:strict python3 $L add q 13 inline "w" "e" "$(printf 'BAD\xb0')" ev 2>&1 | grep -q Traceback && { bad=$((bad+1)); echo "UNEXPECTED: traceback printing a non-UTF-8 argument"; } || ok=$((ok+1))
# fourth-round review cases
W=$(mktemp -d); cd "$W"; git init -q . && git config user.email t@example.com && git config user.name T && echo a > f.txt && echo b > g.txt && git add -A && git commit -q -m base
echo "user work in progress" >> g.txt
python3 $L init d --done "x" >/dev/null; python3 $L add d 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null; python3 $L verdict d none "nothing touched" >/dev/null
expect 0 "no-change verdict passes when the tree was already dirty before the task" python3 $L check d
echo scratch > repro.tmp
says "no-change verdict refused when the task left a new file behind" "differs from when the task started" python3 $L check d
rm repro.tmp; echo edit >> f.txt
says "a ledger checked by path from another folder still looks at its own repository" "differs from when the task started" sh -c "cd / && python3 $L check $W/.ladder/d.tsv"
git checkout -q f.txt
echo "task wrote over the user's edit" > g.txt
says "no-change verdict refused when the task changed a file that was already dirty" "differs from when the task started" python3 $L check d
git checkout -q g.txt; echo u > note.txt; python3 $L init u --done "x" >/dev/null; python3 $L add u 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null; python3 $L verdict u none "nothing touched" >/dev/null
expect 0 "no-change verdict passes with an untracked file that was there before the task" python3 $L check u
echo changed > note.txt
says "no-change verdict refused when the task rewrote a file that was untracked before it" "differs from when the task started" python3 $L check u
rm note.txt
says "check on a missing ledger says what to do" "Run init first" python3 $L check nosuchledger
expect 1 "a slug ending in a slash is refused" python3 $L init "tail/" --done x
mk b; python3 $L verdict b independent v1 PASS v.log >/dev/null; mkdir -p src/.ladder; echo x > src/.ladder/x.py
says "auto-accept sees an untracked file in a nested .ladder folder" "the tree changed after the verdict" python3 $L check b --auto-accept
X=$(mktemp -d); (cd "$X" && git init -q . && git config user.email t@example.com && git config user.name T && echo a > f.txt && git add -A && git commit -q -m base && python3 $L init c --done "x" >/dev/null && python3 $L add c 7b diagnosing-bugs "repro" "red run" "NOT REACHED" "example passes" >/dev/null && python3 $L verdict c none "nothing touched" >/dev/null && echo edit >> f.txt)
says "a clean-start ledger checked by path from outside its repository sees the later edit" "differs from when the task started" sh -c "cd / && python3 $L check $X/.ladder/c.tsv"
for s in "x.tsv" "../esc" "" "$(printf 's%.0s' $(seq 1 300))"; do out=$(python3 $L init "$s" --done x 2>&1); rc=$?; { [ $rc -eq 1 ] && ! echo "$out" | grep -q Traceback; } && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: slug '${s:0:20}' rc=$rc"; }; done
[ ! -e x.tsv ] && [ ! -e ../esc.tsv ] && ok=$((ok+1)) || { bad=$((bad+1)); echo "UNEXPECTED: a bad slug wrote a ledger outside .ladder"; }
for e in "(none)" "N.A." "not applicable" "none yet" "tbc" "ＮＯＮＥ"; do expect 1 "placeholder evidence '$e' is not evidence" python3 $L add b 9 inline "prove" "green" REACHED "$e"; done
echo "ladder.py self-test: $ok as expected, $bad unexpected"; [ $bad -eq 0 ]
