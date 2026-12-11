# Generating through Comfy (Command Center route)

Since 2026-12-09 every Comfy generation goes through Command Center with the video's own `comfy.py` (Matija,
#ai-content). Read the comfy-router skill's SKILL.md once: it says how to get the script (`td_task` → `comfy` link →
`$ROUTER script "<ad folder>" "<link>"`). Never call api.comfy.org, never ask for a Comfy key, and do not call
`td_aicc_cost` for Comfy jobs (comfy.py notes their cost itself).

## What this route cannot do (tell the editor, don't work around it)
- **Clips have no sound and take image references only.** A Seedance clip with the scene audio as reference (the
  spoken, lip-synced drama clip of stage 6) cannot be made this way. The router refuses a body with an audio reference.
  Stop at stage 6 and tell the editor; ask Matija how spoken clips are made now.
- **Images are 9:16 only** (`1k` = 720x1280, `2k` = 1440x2560). The 16:9 character sheet layout (2560x1440) is not
  available: make the sheet 9:16 (`2k`) and tell the editor, or ask how they want it.
- Silent clips (inserts, establishing shots, product shots without speech) and stills work.

## Jobs
One jobs file per batch (`tmp/batch_<n>.json`), a list of comfy.py jobs. `refs` and `out` may be relative to the ad
folder; a bare `out` name lands in `clips/` (video) or `images/` (image). `part` is the TD Editor Studio part the job
belongs to (`look:1`, `I1`-`I5`, `body`).

Images (character sheets, location stills; model `seedream_5_5`, about $0.04 per image):
```json
[{"part": "look:1", "model": "seedream_5_5", "res": "2k",
  "prompt": "<filled prompt from character_sheet_prompt.md>, reference image 1 is the layout",
  "refs": ["<SKILL>/assets/layout/character_sheet_layout_reference.png"], "out": "sheet_Sabine.png"}]
```
Copy the result from `images/` to `sheets/` or `locations/`.

Silent video (model `seedance_2_5`, 480p, about $0.10-0.11 a second):
```json
[{"part": "body", "model": "seedance_2_5", "res": "480p", "seconds": 6,
  "prompt": "<prompt; the references are reference image 1, reference image 2 ...>",
  "refs": ["refs/Sabine.jpg", "refs/L01.jpg"], "out": "X01_t1.mp4"}]
```
- Product shots: name it `@COFFEE` in the prompt and give `refs/COFFEE.png` (from td_task) among the refs.
- Keep references small: `ffmpeg -v error -y -i sheets/Sabine.png -vf "scale='min(1600,iw)':-2" -q:v 3 refs/Sabine.jpg`.

## Price, ask, run
- `$ROUTER estimate tmp/batch_<n>.json "<ad folder>"`: checks the jobs and prints the table and total; show it; ask.
- After the yes: `$ROUTER batch tmp/batch_<n>.json "<ad folder>" --approved`. It writes each job to `costs.csv`.
- Interrupted, or "ključ skripte je potekel": get the script again if needed, then run the same batch again;
  what was made already is collected, nothing is paid twice.
- A job's error or a `PROBLEM:` line: tell the editor its text (no credits: stop).

## Frames from approved clips
After the first clip of a location is approved, take a clean wide frame from the raw take and use it instead of the
still for the later clips of that location (it also locks the outfits):
`ffmpeg -ss <t> -i raw/<id>_t<k>.mp4 -frames:v 1 locations/<loc>_frame.png`.
