#!/bin/bash
# Bring in a new version of the team skills (drama-ad, comfy-router) in one commit. Nobody edits them by hand here.
#   scripts/sync_team_skills.sh <folder that holds drama-ad/ and/or comfy-router/>   (e.g. ~/.claude/skills or an unzipped team kit)
set -eu
SRC="${1:?usage: scripts/sync_team_skills.sh <folder with drama-ad/ and comfy-router/>}"
cd "$(git rev-parse --show-toplevel)"
done_any=""
for s in drama-ad comfy-router; do
  [ -f "$SRC/$s/SKILL.md" ] || { echo "skip $s (no $SRC/$s/SKILL.md)"; continue; }
  rsync -a --delete --exclude .DS_Store --exclude __pycache__ --exclude 'scripts/tmp' "$SRC/$s/" ".claude/skills/$s/"
  done_any="$done_any $s"
done
[ -n "$done_any" ] || { echo "nothing found in $SRC"; exit 1; }
python3 scripts/build_index.py >/dev/null
git add -A .claude/skills/drama-ad .claude/skills/comfy-router docs/INDEX.md
if git diff --cached --quiet; then echo "team skills already up to date"; exit 0; fi
git diff --cached --stat | tail -15
git commit -q -m "team: sync$done_any ($(date +%F))"
echo "Committed. Check that drama-lessons still points at files that exist:"
grep -rhoE "drama-ad/[A-Za-z0-9_./-]+\.(py|md|sh|json)" .claude/skills/drama-lessons --include=*.md --include=*.py | sort -u \
  | while read -r p; do [ -e ".claude/skills/$p" ] || echo "  MISSING: $p"; done
echo "Team lines our overrides quote (drama-lessons/reference/overrides.md) that changed: review each entry."
python3 scripts/lint_skill.py | grep -E "^WARN override|^LINT" || true
echo "Push with: git push origin HEAD:main"
