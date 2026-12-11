# Tasty Dose drama skills

This repo is the single source of the skills we use to make Tasty Dose drama ads. It works the same in a cloud
session (claude.ai/code, default environment) and on a Mac: open a session **in this repo** and Claude Code loads the
skills from `.claude/skills/` by itself. Nothing is read from anyone's local `~/.claude/skills`.

## 1. Start of every session (before any generation)
Read Command Center's start text and follow it:

    curl -sS https://command-center.tasty-dose.com/api/aicc/start -H "X-TD-Key: $TD_KEY"

- `$TD_KEY` comes from the environment (claude.ai/code: the environment's secret; Mac: `~/.zshenv`). Add
  `-H "X-TD-Key: $TD_KEY"` to every Command Center request, as one quoted argument. Never print or write the key.
- No 200: generate nothing and say so in one sentence (an expired key: the editor puts the new one in the
  environment and opens a new chat).
- Every Comfy call goes through `https://command-center.tasty-dose.com/api/aicc/comfy/<task>/`, never
  api.comfy.org, never a Comfy key. `router.py` runs with `TD_TASK=<task id>` in front (`TD_TASK=free` for no video).
- A generation made outside Comfy (Higgsfield) is noted right after it with `td_aicc_cost`.

Then run `git pull --rebase` so you have the newest lessons.

## 2. Map: which skill, who owns it
| Skill | Owner | You may edit | Use it for |
|---|---|---|---|
| `.claude/skills/drama-ad/` | team (Luka) | **no** | the 10 stages of a drama ad, scripts, approved standards |
| `.claude/skills/comfy-router/` | team (Matija) | **no** | every image and clip generation, money rules, cost log |
| `.claude/skills/drama-lessons/` | us | **yes, through `lesson.py` and its own files** | our rulebook R1-R42, 10 standing steps, lessons store |

Load order for a drama ad: `drama-lessons/SKILL.md` first (its standing step 1), then `drama-ad/SKILL.md`, then
`comfy-router/SKILL.md` once before the first generation. `docs/MAP.md` lists which file to open at which stage;
drama-lessons' "What to read when" table is the authority for stages, so do not read whole folders.

**What wins when files disagree** is defined once, at the top of `drama-lessons/SKILL.md`. Do not restate or
reorder it anywhere else.

## 3. Continuity: how knowledge is saved (do this, it is the point of the repo)
- Lessons are written **only** with `python3 .claude/skills/drama-lessons/scripts/lesson.py` (`add`, `seen`,
  `confirm`, `edit`, `retire`). Never edit `lessons.json` or `lessons.md` by hand.
- Right after each lesson command (or a small batch of them), save it:

      scripts/save_lessons.sh "<AD_CODE>: <one line on what was learned>"

  It pulls, commits only the drama-lessons folder and pushes. A cloud session ends without warning: an unpushed
  lesson is lost.
- Another session saved lessons meanwhile: the script merges `lessons.json` by lesson id by itself and renumbers
  your new lessons after main's (it prints `L213 -> L215`: use the new ids from then on). Never merge the JSON by hand.
- If the push to `main` is refused, the script pushes a branch instead and prints a link: give it to the editor to
  merge. Any `FAIL` line: tell the editor before the session ends.
- Changes to the rulebook, the standing steps or reference files of drama-lessons follow the same path, with a commit
  message saying which rule and why (`R12: ...`, `standing step 6: ...`).
- Team skills: never edit them here. When the team publishes a new version, the update comes in one commit with
  `scripts/sync_team_skills.sh` (see `docs/CONTINUITY.md`). If a lesson says a team file is wrong, write a lesson
  and tell the editor; the team fixes its own skill.

## 4. What does not go in the repo
- Ad projects (`~/Documents/Oglasi/...`: clips, images, audio, project.json, progress.json). Command Center keeps
  the generated files on Drive. `.gitignore` blocks media outside the skills.
- Keys, tokens, `comfy.py` files from td_task (they carry a token), anything from `~/.zshenv` or settings.json.

## 5. Environment
- Python packages: `scripts/setup.sh` (installs what is missing; `drama-ad/scripts/setup_check.sh` checks the rest).
  On a Mac without them, use `~/.claude/oglasi-venv/bin/python3`.
- Environment variables: `TD_KEY`, `ELEVENLABS_API_KEY`.
- Domains the environment must allow: `command-center.tasty-dose.com`, `api.elevenlabs.io`, `huggingface.co`,
  `*.huggingface.co`, `*.hf.co`, `pypi.org`, `files.pythonhosted.org`, `github.com`.
