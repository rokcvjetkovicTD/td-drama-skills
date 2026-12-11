---
name: drama-ad
description: Makes a drama ad from a pasted script (any language) into the finished 480p video, generating through Comfy Router. Three modes - automatic (Claude decides and checks every step), guided (stops for the editor's review at every step), remix (our own ad from a reference video plus the editor's script). Use for any drama ad; needs the comfy-router skill.
---

# Drama Ad

The editor pastes a script (remix: also attaches the reference mp4). You run every tool. Generation goes through
Comfy Router with the **comfy-router** skill: read its SKILL.md once at the start; its money rules apply to every
generation here. Follow `reference/standing_rules.md` in everything you write. Talk to the editor in the language
they write in, in short plain sentences.

**Since 2026-12-09 Comfy goes through Command Center** with the video's own `comfy.py` (from `td_task`; see
comfy-router). Never call api.comfy.org, never ask for a Comfy key, no `td_aicc_cost` for Comfy jobs. This route makes
**silent clips from image references and 9:16 images only**: the spoken, lip-synced clips of stage 6 (scene audio as
reference) and 16:9 character sheets cannot be made with it. When the ad needs them, stop and tell the editor
(`reference/router_generation.md`).

## Pick the mode first
If the editor did not say, ask with AskUserQuestion (one question):
- **Automatic** (default): you make every creative decision with the approved standards (`reference/decision_log.md`,
  `reference/checklists.md`) and approve each stage on Luka's behalf. You still ask before every generation (money).
- **Guided**: you stop at every checkpoint in `reference/checkpoints.md`, show the result and wait for the editor.
  Read checkpoints.md before stage 1.
- **Remix**: a reference video is attached. Stage R and the remix rules below apply. Read
  `reference/reference_breakdown.md` before stage 1.
Write the mode into `project.json` (`"mode": "auto" | "guided" | "remix"`).

In every mode, ask the editor when:
- a generation needs approval (always: see Money);
- a regeneration cap is reached (2 per reason per clip);
- the product image is needed and missing;
- a decision can't be undone and the rules don't settle it.
When the editor asks about a problem, explain the cause and the options first and wait for a go before redoing anything.

## Money (overrides everything else in this skill)
- Nothing is generated without the editor's yes to the price. Before each image or video batch: price every job with
  `router.py estimate <jobs.json> <ad folder>`, show one short table (clip, model, price) plus the total and the project total so far, and
  ask. One yes covers exactly the listed jobs.
- Video is 480p only. No 720p, 1080p, 4K, upscaling or draft finals; the router refuses them anyway.
- Budget per ad: the `budget_per_project_usd` in project.json (team default $50). The router stops at the budget;
  tell the editor and go on only after a clear yes (`--over-budget`).
- Regenerations count as generations: same rule, same question.
- When the ad is finished, run `router.py report <ad folder>` and give the editor the Slack line to post.

## Files

| Path | Contents |
|---|---|
| `scripts/` | Every tool. Always run them from the ad folder: `cd "<ad folder>" && python3 "$SKILL/scripts/X.py" ...` |
| `reference/router_generation.md` | How images and video are made through Router: bodies, references, downloads |
| `reference/seedance_prompt_template.md` | Seedance prompt template and rules |
| `reference/approved_examples/` | The exact approved prompts, spoken lines, edit list and a plan.json example from the benchmark ad |
| `reference/character_sheet_prompt.md` | Character sheet prompt |
| `reference/voices_and_dialogue.md` | Casting, audio tags, takes, phone voices |
| `reference/sound_and_edit.md` | TV treatment values, sound effects, editing rules, edit list |
| `reference/checklists.md` | Pass or fail checklists for every stage |
| `reference/checkpoints.md` | Guided mode: every stop, what to show, what to ask, why |
| `reference/reference_breakdown.md` | Remix mode: stages R1 to R3 |
| `reference/decision_log.md` | Every approved decision with Luka's words |
| `assets/` | layout reference, benchmark clip, fonts, face model, sfx library, preview player, product images |

`$SKILL` = this skill's folder (the folder holding this SKILL.md). `$ROUTER` = `python3 "<comfy-router folder>/scripts/router.py"`.
Shell state does not carry between Bash calls: write every command in full, starting with `cd "<ad folder>" &&`.
Python: the tools need the team's Python environment. If `python3 -c "import numpy"` fails, use `~/.claude/oglasi-venv/bin/python3` instead of `python3` in every command.

## Showing things to the editor (Mac)
- Files: give the path and open it: `open "<file>"` (images in Preview, video and audio in QuickTime).
- When a stage is done or you need an answer and the editor may have stepped away:
  `osascript -e 'display notification "<AD_CODE>: <what>" with title "Drama Ad" sound name "Glass"'`.
- Questions with options: AskUserQuestion (at most 4 per call).

## Stage 0: setup and resume
1. `bash "$SKILL/scripts/setup_check.sh"` must end with SETUP PASS. If a line says FAIL, fix it or tell the editor exactly what is missing.
2. Resume check: save the pasted script to `<projects_root>/drama/_incoming.txt` (projects_root from `$ROUTER settings`)
   and compare it with every `<projects_root>/drama/*/script_raw.txt` (`cmp -s`). If one is identical and its folder
   has a `progress.json`, use that folder (whatever its date), run `python3 "$SKILL/scripts/progress.py" show` and
   continue from the first stage that is not done. Never redo finished, approved work.
3. Otherwise ask the editor for the exact Command Center file name of this ad (they copy it from Command Center; "later" is fine).
   Create the ad: `$ROUTER new drama <AD_CODE>_<LANG> "<Command Center name>"` (it prints the folder; leave the name out if they said later). AD_CODE = brand prefix (C20 for
   Coffee 2.0) plus one memorable word from the story; LANG = script language. Inside it also create:
   `sheets locations takes scenes prompts raw sfx out` (remix: also `ref`). Move `_incoming.txt` in as `script_raw.txt`
   (never edited) and copy it to `script.txt`. Remix: copy the reference to `ref/reference.mp4`.
4. After every stage: `python3 "$SKILL/scripts/progress.py" stage <stage> done "<short note>"` (stage keys `0` ... `10`,
   remix also `R`), a notification, and a one-line update. Guided mode: only after its stop is answered, plus
   `progress.py stage stop<N> approved "<editor's answer in a few words>"`; on resume, a stop without `approved` is shown again first.

## Stage 1: read the script
1. Detect the language. Add to `project.json`: `"lang": "<iso>", "ad_code": "<AD_CODE>", "brand": "<brand>"` (keep the keys the router wrote).
2. Prepare `script.txt` as one line per spoken line, `LABEL: text (direction)`: remove headings, scene titles and any
   other line with a colon that is not dialogue; join lines that wrap. Change no words. Then
   `python3 "$SKILL/scripts/parse_script.py" parse script.txt` and read it back with `parse_script.py show`.
3. Name the characters (easy, fitting the country), write `cast.json` (`{"WOMAN 1": "Sabine", ...}`), then `parse_script.py cast cast.json`.
4. Remix only, **Stage R** (`reference/reference_breakdown.md`):
   - R1: `python3 "$SKILL/scripts/ref_breakdown.py" ref/reference.mp4`, look at the sheets, write `ref/breakdown.md`.
   - R2: write `map.json` (every line `follow` or `own`), run `python3 "$SKILL/scripts/ref_map.py" check` until MAP OK.
   - Checklist R (first two items).
5. Write `plan.json` (structure: `reference/approved_examples/plan_example.json`): locations in story order (id `L01`...,
   name, line range, time of day, LAYOUT, props, per character the outfit and, for the transforming lead, `look`:
   before or after); phone or off-screen voices; where the product is shown. Remix also: per location `source`
   (reference scene `RS<n>` or own), per character `ref_person` (`P1`... or own). If the product is shown and its image
   is missing from `$SKILL/assets/product/` and the ad's `refs/`, ask the editor for it now.
6. Write `facts.md`: every concrete fact a viewer could check, each with the clip where it must be visible.
7. Checklist 1. Guided: **STOP 1**.

## Stage 2: characters and locations (images, see `reference/router_generation.md`)
1. Character sheets from `reference/character_sheet_prompt.md`: one per character; Before and After for the lead who
   transforms. Saved to `sheets/<Name>[_before|_after].png` and listed in plan.json. Remix: people from the reference
   are described as a type in words; never pass a reference frame for a person.
2. Locations: one establishing still per location (2K, the image model's highest allowed), saved to `locations/`.
   Remix: a reference place's best wide frame is a loose style input ("a new room in the same style, not a copy").
3. Checklists 2 and 3 (remix: and R third item). Automatic: show the sheets and stills in one message, don't wait
   unless something failed. Guided: **STOP 2** (sheets), then **STOP 3** (stills).

## Stage 3: voices
`reference/voices_and_dialogue.md`: search, audition, write `voices.json` (`{"Sabine": "<voice_id>", ...}`). Every
name in lines.json needs a key spelled exactly the same, phone voices included. Remix: reference voices guide the
type only. Checklist 4. Guided: **STOP 4**.

## Stage 4: dialogue takes
- Write the spoken text with audio tags and small human reactions for every line (`spoken.json`, then
  `parse_script.py spoken spoken.json`). Example: `approved_examples/lines_example_de.json`.
- One take per location, take id = location id: `el_dialogue.py L01 <first> <last>` writes `takes/L01.mp3`; align
  it (`take_align.py`); filter phone voices (`phone_filter.py`, then use the filtered file as the take).
- Checklist 5 (first half). Guided: **STOP 5**.

## Stage 5: scene plan
For each location, cut clips between lines:
- At most 30 s per clip (Seedance's limit) including lead-in and tail; aim for 18 to 28 s. Longer locations split at
  a natural turn into S03a, S03b. scene_cut.py stops when a clip is over 30 s.
- `python3 "$SKILL/scripts/scene_cut.py" takes/<take>.mp3 <first> <last> <lead 0.3-0.6> <tail> scenes/<clip_id>.mp3`.
- Tail: mid-location clips about 1.5 s; the last clip of a location as long as its behaviour beat needs (2 to 6 s).
Save the printed line times into `plan.json` under the clip; they drive the storyboard. Remix: also record each
clip's `follow` and `own` lines; `own` lines get scenes that fit the script's context with the same characters,
outfits and voices, and nothing in any prompt refers to the reference video.
Clip ids `S01`, `S02`, `S03a` ... in story order. Checklist 5 (second half). Guided: **STOP 6**.

## Stage 6: generate (in batches, `reference/router_generation.md`)
- Batch size: every mode starts with a pilot: the first clip of the ad alone, and approved, before anything else.
  Automatic and remix: then the next 5 to 7 clips per batch, and the first clip of each new location goes alone.
  Guided: the second clip alone too, then 2 or 3 at a time, never before the editor approved the previous clips.
- Write each prompt from `reference/seedance_prompt_template.md` into `prompts/<clip_id>.txt`. Copy the wording of
  `approved_examples/`; fill in the facts, the LAYOUT, the outfits and the storyboard times.
- References in this order: the cast's sheets (the lead's `look` for this location only), the location image, the
  product image when the clip shows the product, then the scene audio. After the first approved clip of a location,
  use a wide frame from that clip instead of the still.
- Build one body per clip (`tmp/<clip_id>_t<k>.json`) and one `tmp/batch_<n>.json`, price it, ask (Money), then
  `$ROUTER batch tmp/batch_<n>.json "<ad folder>" --approved`. Clips land in `clips/<clip_id>_t<k>.mp4`; move each to
  `raw/<clip_id>_t<k>.mp4`. A regeneration becomes `_t2`, `_t3`.
- Record per take: `progress.py clip <clip_id> job_t<k> <request_id>` and the take in use: `progress.py clip <clip_id> best t<k>`.

## Stage 7: check and finish every clip
For each clip, in this order:
1. **Speech:** `python3 "$SKILL/scripts/qa_gate.py" raw/<id>_t<k>.mp4 scenes/<id>.mp3 <first> <last>` (writes `raw/<id>_t<k>.mp4.qa.json`).
   - SPEECH OK: continue.
   - Errors or blurred words: `progress.py regen <id> speech` (exit code 3 = cap reached). Under the cap: regenerate
     with the stricter wording from the template (name the failed words; price and ask first) and check again.
     At the cap, or when the new take is no better: automatic mode swaps only the failed words from the best take;
     guided mode asks the editor (try once more, swap, or accept). The swap:
     `python3 "$SKILL/scripts/wordpatch.py" raw/<id>_t<k>.mp4 raw/<id>_t<k>.mp4.qa.json scenes/<id>.mp3 <first> <last> raw/<id>_swapped.mp4`.
   - Swap rules: adjacent wrong words are swapped as one unit (merge their json entries: t0 of the first, t1 of the
     last, i1 of the first, i2 of the last; join `script` and `heard`). When Seedance runs words together, swap the
     whole short sentence. Give one entry its own margins with `"pre"`/`"post"`. Check the result with qa_gate again;
     a word that sounds right when transcribed alone is a recogniser error: keep the original.
2. **Picture:** `ffmpeg -v error -y -i raw/<id>_t<k>.mp4 -vf "fps=1/2,scale=200:-1,tile=8x2" -frames:v 1 tmp/<id>_raw_sheet.png`,
   look at it and at single frames where something happens, using checklist 6. A failed item: `progress.py regen <id> visual`;
   under the cap regenerate with the fix in the prompt (price and ask first); at the cap stop and report.
3. **Finish:** `bash "$SKILL/scripts/finish_clip.sh" <id> <raw or swapped file> scenes/<id>.mp3 <first> <last> <tail>`
   (TV treatment, subtitles under the mouth, trim, 4:5 check, final speech check, contact sheet). An OUTSIDE CROP
   moment that belongs to the speaker (per `logs/<id>_subs.log`) is a visual fail; otherwise note it for the report.
4. Remix: checklist R (fourth item) for own scenes. Guided: **STOP 7** with the finished clip (first clip: also show
   `assets/benchmark/benchmark_scene01_restaurant.mp4` to compare). Mark approved: `progress.py clip <id> status approved`.
5. Clean up: `$ROUTER approve "<ad folder>" <id> <kept take>` deletes the rejected takes of that clip (costs stay in
   costs.csv). Do this only after the clip is approved; until then the word swap may need an earlier take.

## Stage 8: sound design and edit
- Room tone and spot effects for every location (`reference/sound_and_edit.md`): `assets/sfx_library` first, otherwise `el_sfx.py`.
- Write or extend `edl.json` (format: `approved_examples/edl_roughcut_v4.json`) with in and out points by the editing
  rules and an effect on every action that makes a sound.
- End card (final cut only, only if the script has one): the product image and the script's CTA in capital letters,
  2 to 3 s, Inter font, made with ffmpeg as `clips/END.mp4`. Standing rules apply to its text.
- `python3 "$SKILL/scripts/assemble.py" edl.json out/<AD_CODE>_RoughCut_v<N>.mp4`. Checklist 7.

## Stage 9: deliver the batch
1. Copy the batch's clips to `out/<AD_CODE>_<id>.mp4` and open the rough cut.
2. Preview player: first batch copy `$SKILL/assets/player/index.html` to `out/player/index.html`. Make the web copy
   `out/player/roughcut_v<N>.mp4` (command in `sound_and_edit.md`), put `<option value="roughcut_v<N>.mp4">Rough cut v<N></option>`
   first in the list, set the video's `src` to it, and `open out/player/index.html` (it opens in the browser).
3. Notify "<AD_CODE>: rough cut v<N> ready". Guided: **STOP 8**, then say which clips come next and ask. Automatic and
   remix: offer the next batch with its price (stage 6).

## Stage 10: finish the ad
1. Check `final_name` in project.json. Empty: ask the editor for the exact Command Center file name now and write it
   there. Assemble the full video as `final/<final_name>.mp4`, exactly that name (this is the file that goes to
   Command Center), open it, update the player.
2. Write `report.md` in the ad folder: what was checked per stage, every regeneration (clip, reason, result), every
   word swap, every 4:5 note, anything the editor should look at. Remix: which clips follow the reference and which are our own.
3. Run `$ROUTER report "<ad folder>"` and give the editor the Slack line and the path of `costs.csv`.
4. Guided: **STOP 9** (approve or changes). There is no 1080p finalizing.

## Never
- Never generate without the editor's yes to the price; never above 480p.
- Never lay the ElevenLabs track over Seedance's voice. ElevenLabs words are only for single-word or short-phrase swaps.
- Never generate 1:1 or reframe; never put a square or safe-zone instruction into a prompt.
- Never exceed 2 regenerations per reason per clip without asking.
- Never change script words. Subtitles always show the script text.
- Never print, log or copy the API keys.
- Remix: never pass a frame of a reference person to any generation, never ask for a likeness, never name the actors;
  never carry over the reference's brand, product, logos or on-screen text; never spend regenerations on looking more like the reference.
