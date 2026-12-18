# Continuity: how the repo stays the one truth

## Lessons and our own skill
1. Session start: `git pull --rebase`.
2. During the ad: `lesson.py add|seen|confirm|edit|retire` (never by hand).
3. Right after: `scripts/save_lessons.sh "<AD_CODE>: <what was learned>"` → commit + push to `main`.
   - Push refused → the script pushes `lessons/<AD_CODE>`; the editor merges the pull request on GitHub.
4. Standing step 10 (end of the ad): every lesson of the ad is saved and pushed before the report.
5. At the end of every ad: confirmed lessons are folded into the rulebook or a reference file and retired as merged,
   and tool notes move into `reference/tools.md`; that is one commit, `fold: L.. into R..`.
6. `scripts/lint_skill.py` (run by `save_lessons.sh`, or by hand with `--info`) lists every pointer that no longer
   points anywhere after a fold, a rename or a retired test: a rule, lesson, script, section or test that is named
   but gone, and a stage the stage card cannot fill.

History of a rule: `git log -p -- .claude/skills/drama-lessons/lessons.json` or `git log --grep L176`.
What an ad taught: `git log --grep <AD_CODE>`.

### Two sessions at once
`save_lessons.sh` merges main in. When both sessions changed `lessons.json`, `scripts/merge_lessons.py` merges it by
lesson id: main stays the foundation, our new lessons get the next free ids (printed `L213 -> L215`), a lesson both
changed keeps both sessions' evidence and the stronger status. `lessons.md` is then rewritten from the JSON.
A conflict in any other file stops the script with `FAIL` and nothing is pushed: the editor decides.

## Team skills (drama-ad, comfy-router)
They are copies of the team's skills, kept here so a cloud session has them. Nobody edits them in this repo.
When the team publishes a new version:
```
scripts/sync_team_skills.sh <folder with the new skills>     # e.g. an unzipped team kit, or ~/.claude/skills
```
It replaces both folders, shows the diff summary and commits `team: sync ... (<date>)`. Then check that
drama-lessons still points at files that exist (`grep -rn "drama-ad/" .claude/skills/drama-lessons`).
