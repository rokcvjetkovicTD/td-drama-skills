#!/bin/bash
# Save drama-lessons to GitHub: commit only that folder, merge main in (lessons.json merged by id), push.
#   scripts/save_lessons.sh "<AD_CODE>: <what was learned>"
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
L=.claude/skills/drama-lessons
msg="${1:?usage: scripts/save_lessons.sh \"<AD_CODE>: <what was learned>\"}"
PY=python3; python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null || PY=~/.claude/oglasi-venv/bin/python3
after=""   # a last line for the session: set when the merge displaced main's wording of a rule
# Pointers that no longer point anywhere (a rule, lesson, script or section that is named but gone). Never stops the save.
[ -f scripts/lint_skill.py ] && { $PY scripts/lint_skill.py 2>/dev/null | grep '^WARN' || true; }

git add -A -- "$L"
if ! git diff --cached --quiet -- "$L"; then
  # The repo is public (2026-12-29): a key, a token, a signed link or a company e-mail is never committed.
  if ! $PY scripts/secret_check.py --staged -- "$L"; then
    echo "FAIL: this would publish what is listed above (hidden). Nothing was committed or pushed: take it out (lesson.py edit), then run this again."; exit 1
  fi
  git commit -q -m "lessons: $msg" -- "$L" || { echo "FAIL commit"; exit 1; }
fi

git fetch -q origin main || { echo "FAIL: GitHub not reachable. The commit is kept here; run this again before the session ends."; exit 1; }
# lessons.json is merged by lesson id whenever BOTH sides changed it, also when git's line merge reports no conflict:
# a clean line merge of two sessions that each added lessons glues the rule of one lesson to the why of another and
# leaves the same id twice (L368, L410, L427, L441-L444 in December 2026). So git never commits lessons.json itself.
base=$(git merge-base HEAD origin/main)
both=0
if ! git diff --quiet "$base" HEAD -- "$L/lessons.json" && ! git diff --quiet "$base" origin/main -- "$L/lessons.json"; then both=1; fi
ours_rev=$(git rev-parse HEAD)
if ! git merge -q --no-edit --no-commit origin/main >/dev/null 2>&1; then
  conflicts=$(git diff --name-only --diff-filter=U)
  rest=$(echo "$conflicts" | grep -v -e "^$L/lessons.json$" -e "^$L/lessons.md$" | grep -v '^$')
  if [ -n "$rest" ]; then
    git merge --abort
    echo "FAIL: main changed the same lines in: $rest"; echo "Tell the editor; nothing was pushed (your commit is kept)."; exit 1
  fi
fi
if [ "$both" = 1 ]; then
  t=$(mktemp -d)
  git show "$base:$L/lessons.json" > "$t/base.json" && git show "$ours_rev:$L/lessons.json" > "$t/ours.json" \
    && git show "origin/main:$L/lessons.json" > "$t/theirs.json" \
    && $PY scripts/merge_lessons.py "$t/base.json" "$t/ours.json" "$t/theirs.json" "$L/lessons.json" > "$t/merge.log" \
    || { cat "$t/merge.log" 2>/dev/null; git merge --abort 2>/dev/null; echo "FAIL: lessons merge"; exit 1; }
  cat "$t/merge.log"
  $PY "$L/scripts/lesson.py" render >/dev/null
  git add "$L/lessons.json" "$L/lessons.md"
  echo "Merged with lessons another session saved meanwhile (renumbered ids are listed above: use the new ones)."
  # A rule both sessions reworded keeps ours; main's wording is then only in the history (merge_lessons.py prints it).
  ids=$(grep -o '^WARN L[0-9]*' "$t/merge.log" | sed 's/^WARN //' | tr '\n' ' ' | sed 's/ *$//')
  [ -n "$ids" ] && after="WARN: reworded by both sessions: $ids. Main's wording is only in the history now: combine the two with lesson.py edit (main's is printed above), then run this script again."
elif git diff --name-only --diff-filter=U | grep -q "^$L/lessons.md$"; then
  $PY "$L/scripts/lesson.py" render >/dev/null; git add "$L/lessons.md"
fi
if git rev-parse -q --verify MERGE_HEAD >/dev/null; then
  git commit -q --no-edit || { echo "FAIL merge commit"; exit 1; }
fi
$PY scripts/lint_skill.py 2>/dev/null | grep -E '^WARN (lessons|store)' | grep -E 'twice|next_id|store' && echo "FAIL: the lesson store is damaged (see above); tell the editor before pushing anything else."

# Every commit this push would publish, not only the last state: a secret taken out later is still in the history.
if ! $PY scripts/secret_check.py --range origin/main..HEAD; then
  echo "FAIL: a commit this push would publish holds what is listed above (hidden). Nothing was pushed. Take it out (lesson.py edit), drop the old commits from the push with git reset --soft origin/main (every change stays staged), then run this again. If such a commit is already on a GitHub branch, tell the editor."
  exit 1
fi
url=$(git remote get-url origin | sed -E 's#^git@github.com:#https://github.com/#; s#\.git$##; s#https://[^@]*@#https://#')
if git push -q origin HEAD:main 2>/dev/null; then
  echo "SAVED to main ($(git log -1 --format=%h))"; [ -n "$after" ] && echo "$after"; exit 0
fi
cur=$(git rev-parse --abbrev-ref HEAD)
ad=$(echo "${msg%%:*}" | tr -c 'A-Za-z0-9_.-' '_' | sed 's/_*$//')
for b in $([ "$cur" != main ] && [ "$cur" != HEAD ] && echo "$cur") "lessons/$ad"; do
  if git push -q origin "HEAD:refs/heads/$b" 2>/dev/null; then
    echo "SAVED to branch $b (main refused the push). Tell the editor to merge it: $url/compare/main...$b"
    [ -n "$after" ] && echo "$after"; exit 0
  fi
done
[ -n "$after" ] && echo "$after"
echo "FAIL: GitHub refused every push. The commit is kept here; tell the editor before the session ends."; exit 1
