#!/usr/bin/env bash
# End-to-end test: follows the demonstration scenario from the proposal (section 8)
# and the edge cases listed there. Usage: bash tests/run_demo.sh ./minigit
set -u
BIN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
WORK="$(mktemp -d)"
cd "$WORK" || exit 1
PASS=0; FAIL=0

run() { echo "\$ minigit $*"; OUT="$("$BIN" "$@" 2>&1)"; echo "$OUT" | sed 's/^/    /'; }
expect() {  # expect <description> <pattern in last output>
    if echo "$OUT" | grep -qF -- "$2"; then PASS=$((PASS+1)); echo "  ok: $1"
    else FAIL=$((FAIL+1)); echo "  FAILED: $1 (wanted: $2)"; fi
}
expect_file() {  # expect_file <description> <file> <expected content>
    if [ "$(cat "$2")" = "$3" ]; then PASS=$((PASS+1)); echo "  ok: $1"
    else FAIL=$((FAIL+1)); echo "  FAILED: $1"; fi
}

echo "== Edge: commands before init =="
run log;  expect "log needs a repository" "not a MiniGit repository"

echo "== 1. init with two sample files =="
printf 'line one\nline two\nline three\n' > notes.txt
printf 'int main() {}\n' > main.cpp
run init;             expect "init works" "Initialized empty"
run init;             expect "double init refused" "already initialized"
run status;           expect "files untracked" "Untracked:"
run log;              expect "empty history" "No commits yet"
run commit "empty";   expect "nothing staged" "staging area is empty"

echo "== 2. stage + first commit =="
run add nope.txt;     expect "missing file rejected" "does not exist"
run add notes.txt main.cpp; expect "staged" "staged: notes.txt"
run status;           expect "status shows staged" "notes.txt (new file)"
run commit "First commit"; expect "commit 1" "[commit 1] First commit"

echo "== 3. modify, stage, second commit =="
printf 'line one\nline 2 CHANGED\nline three\nline four\n' > notes.txt
run status;           expect "modified detected" "Modified (not staged):"
run add notes.txt
run commit Second commit with spaces; expect "multi-word message" "[commit 2] Second commit with spaces"
run add notes.txt;    run commit "again"; expect "identical file => no commit" "identical to the last commit"

echo "== 4. log and find =="
run log;              expect "newest first" "commit 2"
FIRST_LINE="$(echo "$OUT" | grep -m1 '^commit')"
[ "$FIRST_LINE" = "commit 2" ] && { PASS=$((PASS+1)); echo "  ok: log order newest first"; } || { FAIL=$((FAIL+1)); echo "  FAILED: log order"; }
run log --oldest
FIRST_LINE="$(echo "$OUT" | grep -m1 '^commit')"
[ "$FIRST_LINE" = "commit 1" ] && { PASS=$((PASS+1)); echo "  ok: log --oldest"; } || { FAIL=$((FAIL+1)); echo "  FAILED: log --oldest"; }
run log --by-time;    expect "log --by-time works" "commit 1"
run find 1;           expect "find existing commit" "First commit"
run find 99;          expect "invalid id" "no commit with ID '99'"
run find abc;         expect "non-numeric id" "no commit with ID 'abc'"

echo "== 5. diff =="
run diff 1 2 notes.txt
expect "removed line"  "- line two"
expect "added line"    "+ line 2 CHANGED"
expect "added line 4"  "+ line four"
expect "LCS summary"   "2 line(s) added, 1 removed, 2 unchanged"
run diff 1 2 main.cpp;      expect "identical versions" "Files are identical"
run diff 1 2 ghost.txt;     expect "missing file in commit" "does not exist in commit 1"
run diff 1 7 notes.txt;     expect "bad commit in diff" "no commit with ID '7'"

echo "== 6. restore + rollback =="
run restore 1;        expect "restore ok" "Restored 2 file(s) from commit 1"
expect_file "original contents are back" notes.txt "$(printf 'line one\nline two\nline three')"
run debug stack;      expect "stack has one state" "1 state(s)"
run rollback;         expect "rollback ok" "Rolled back 2 file(s)"
expect_file "rollback returns to latest work" notes.txt "$(printf 'line one\nline 2 CHANGED\nline three\nline four')"
run rollback;         expect "empty stack" "rollback stack is empty"
run restore 5;        expect "restore bad id" "no commit with ID '5'"

echo "== 7. persistence: every command above is a fresh process =="
run log;              expect "history reloaded from disk" "Second commit with spaces"
run status;           expect "clean tree" "Nothing to report"

echo "== 8. DSA views =="
run debug list;       expect "linked list newest first" "[2] -> [1] -> null"
run debug hash;       expect "hash table entries" "2 entries"

echo "== Extra: deleted file + binary file + bad names =="
rm main.cpp
run status;           expect "deleted detected" "Deleted:"
printf 'a\0b' > blob.bin
run add blob.bin;     expect "binary rejected" "binary"
run add ../x;         expect "path rejected" "not a valid file name"

echo; echo "RESULT: $PASS passed, $FAIL failed"
cd /; rm -rf "$WORK"
[ "$FAIL" -eq 0 ]
