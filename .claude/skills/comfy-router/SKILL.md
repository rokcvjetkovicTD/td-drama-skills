---
name: comfy-router
description: The team's generation engine. Generates images and silent video clips through Comfy, via Command Center with the task's own comfy.py (from td_task), with the team's money rules, project folders and cost log. Never calls api.comfy.org and needs no Comfy key. Use for every generation, directly ("make an image of ...") or from a format skill (drama-ad and others).
---

# Comfy (team engine, through Command Center)

Since 2026-12-09 (Matija, #ai-content): every Comfy generation goes through Command Center with the video's own
`comfy.py`. Command Center adds the Comfy key and notes every job's cost on the right video.

- **Never call api.comfy.org. Never ask for a Comfy key, a secret or a network secret.** If claude.ai asks for one,
  the user clicks *Not now*.
- **Do not call `td_aicc_cost` for Comfy generations**: comfy.py notes them itself. (A generation made outside Comfy
  still needs `td_aicc_cost` right after it.)

`$ROUTER` = `python3 "<this skill's folder>/scripts/router.py"`. If `python3` is missing or old, use `~/.claude/oglasi-venv/bin/python3`. Run `$ROUTER` with no arguments to see every command.

## Getting the script (once per video, and again when it expires)
1. The video's Command Center task is `command_center_task` in project.json (`t_xxxxx`); if it is missing, ask the user.
2. Call `td_task` for that task and take the link in its `comfy` field.
3. `$ROUTER script <project> "<link>"` downloads it to `<project>/comfy-<task>/comfy.py` (overwriting the old one) and
   checks that its `API` line is `https://command-center.tasty-dose.com/api/aicc/comfy/<task>`. If it says api.comfy.org,
   or the task does not match, it refuses: call `td_task` again and repeat.
4. If a run stops with "ključ skripte je potekel" (the script's key expired): repeat steps 2-3 and run the same batch again.

## What comfy.py can make
`$ROUTER models <project>` lists them. Defaults: video `seedance_2_5` (Seedance 2.5), images `seedream_5_5` (Seedream 5.5).
- Video clips are **9:16 without sound**, from a text prompt and **image references only** (no audio, no video references).
  A spoken, lip-synced drama clip cannot be made this way: say so to the user, do not work around it.
- Images are 9:16 (`1k` = 720x1280, `2k` = 1440x2560).
- In the prompt, the references are "reference image 1", "reference image 2" ... in the order of `refs`.
- Our products: a prompt naming `@COFFEE` (or `@SLEEP`, `@TUMBLER`, `@SPOON`, `@FROTHER`, or another brand's element
  such as `@ZENIT`) needs that product's image among the refs, saved as `COFFEE.png` etc. (download it from td_task). A
  coffee bag only described in words is refused. comfy.py adds the "no text or logo except our product" line itself.
- Seconds: Seedance 4-30, Wan 2-30, Kling 3-15, Veo 4/6/8 (8 with refs). At most 10 refs (Kling 7, Veo 3).

## Money rules (always, no exceptions)
1. **Nothing runs without a yes.** Before any generation, price every job (`$ROUTER estimate`), show the user a short
   table (what, model, price) with the total and the project total so far, and ask. One yes covers exactly the listed
   jobs. Then run with `--approved`. Never add `--approved` without that yes in this conversation.
   Command Center's route gives no price of its own: `estimate` uses the prices Comfy charged us (`prices_usd` in
   config.json; Seedance 480p about $0.103-0.109 a second, Seedream about $0.043 an image). A model without a known price
   is shown as "price unknown": tell the user, and run it only after a clear yes, with `--unknown-price`.
2. **Video is 480p only.** No higher resolution, no upscaling. The router refuses them (comfy.py would allow 720p).
3. **Budget per project:** `budget_per_project_usd` (team default $50). At the budget the router stops: tell the user
   and continue only after a clear yes (`--over-budget`).
4. **Pilot first.** The first job of a new kind in a project (the first clip of an ad, the first clip of a new
   location, a new prompt style) runs alone. Only after the user approves it, the rest goes in batches. How many run
   at once is set by Command Center inside comfy.py; extra jobs wait there.
5. **A failed or bad result is not retried on its own.** A redo is a new generation: price it and ask (a new `out`).
6. Interruptions are safe: run the same batch again. What was asked for already is collected, never paid twice.

## Settings
`$ROUTER settings [project]` shows what is in force. Order: team defaults (`config.json` in this skill), then the
person's `~/Documents/Oglasi/settings.json`, then the project's `project.json`. Same keys in all three:
`video_model`, `image_model`, `max_video_resolution`, `budget_per_project_usd`, `report_channel`.

## Projects (every format)
- **Command Center name:** at the start of every project ask the user for the exact file name the finished ad must
  have in Command Center (they copy it from Command Center). If they don't have it yet, ask again before the final
  export. Pass it as the third argument (`$ROUTER new <format> <name> "<final name>"`) or write it to `final_name` in
  project.json. The finished file is `final/<final name>.mp4`, exactly that name, nothing added. Also write the task
  id to `command_center_task` in project.json.
- `$ROUTER new <format> <name> ["<final name>"]` creates `~/Documents/Oglasi/<format>/<date>_<name>/` with `clips images audio refs final logs tmp`
  and `project.json`, and prints the path. Format = `drama`, `ugc`, `product` ... (lower case, one word).
- Generated files land in `clips/` and `images/`. The finished ad goes in `final/`: that is what gets uploaded to
  Command Center.
- `costs.csv` in the project lists every job and its estimated price (Command Center has the exact one).
  `$ROUTER report <project>` writes `report.md` and prints one Slack line: give it to the user to post in the team
  channel with costs.csv attached.
- Disk space: when a shot is approved, `$ROUTER approve <project> <shot> <kept take>` deletes its rejected takes
  (S03_t1, S03_t2 ... are takes of shot S03). Not before approval: an earlier take may still be needed.

## Making jobs
1. Write a jobs file in the project's `tmp/`, a list of jobs:
   - clip: `{"part": "body", "model": "seedance_2_5", "res": "480p", "seconds": 5, "prompt": "... reference image 1 ...", "refs": ["refs/maria.png", "refs/COFFEE.png"], "out": "S03_t1.mp4"}`
   - image: `{"part": "look:1", "model": "seedream_5_5", "res": "2k", "prompt": "...", "refs": [], "out": "sheet_Maria.png"}`
   `part` is the part of the task in TD Editor Studio the job is for (`look:1`, `I1`-`I5`, `body`): the person sees the
   progress there. `refs` and `out` may be relative to the project; a bare `out` name goes to `clips/` or `images/`.
   Shrink big reference images first (`ffmpeg -v error -y -i in.png -vf "scale='min(1600,iw)':-2" -q:v 3 out.jpg`).
   The old batch format (`{"model": "<Router model>", "body": "<body.json>", "clip": "S01_t1"}`) still works: it is
   converted, and refused if a body has an audio or video reference.
2. Price: `$ROUTER estimate <jobs.json> <project>` (checks the jobs as comfy.py would; nothing is sent).
3. Run: `$ROUTER batch <jobs.json> <project> --approved`. The jobs file is copied next to comfy.py
   (`comfy-<task>/<name>.jobs.json`) and comfy.py runs there; each job prints one JSON line (`out`, `ok`, `credits` or
   `error`). The router logs each in costs.csv. Open results for the user with `open "<file>"`.

## Problems
- A job's `error`: report it to the user (and on its part with td_progress problem=true when working in TD Editor Studio).
- `PROBLEM: ...` stops the whole run; tell the user its text. The usual ones:
  - key expired (`ključ skripte je potekel`): get the script again (above) and run the same batch.
  - no credits on Comfy: stop and tell the user.
  - `Comfy ključ ... v Command Centru ni nastavljen` / no access to Router: the lead sets it in Command Center
    (People & roles > Comfy keys). Tell the user.
- `Not valid: ...`: fix the jobs file as the message says (refs, seconds, product images).

## Never
- Never call api.comfy.org, never ask for or store a Comfy key, never add a network secret for Comfy.
- Never print, log or paste the token inside comfy.py.
- Never use the Higgsfield connector or other generation services for team work.
