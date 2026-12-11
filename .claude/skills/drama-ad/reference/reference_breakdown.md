# Working from a reference ad (stages R1 to R3)

We make our own ad from the editor's script. The reference only sets the type of people, places and the visual feel.
We never copy it shot for shot and never spend time matching faces or rooms exactly. "Similar type, made fresh."

## R1: break down the reference
1. `cd <ad folder> && python3 $SKILL/scripts/ref_breakdown.py <reference.mp4>` (about 2 minutes for 2.5 minutes of video).
2. Look at every sheet in `ref/sheets/` and at single frames in `ref/frames/` where needed.
3. Group the shots into reference scenes (a new scene = a new place or a jump in time). Write `ref/breakdown.md`:
   - Per scene: id (`RS1`, `RS2`...), shot range, time range, what happens (one sentence), the words spoken.
   - Per place: setting (restaurant, kitchen...), time of day, light (warm lamps, cold daylight), colour palette,
     style level (cheap, middle class, upmarket), the main objects people use, and the best wide frame for the location still
     (shot number and a time inside it, from `ref/shots.json`).
   - Per person: id (`P1`, `P2`...), role in the story, age range, gender, build, hair (length, colour), clothes per scene, how they act.
     Describe the TYPE. Never note facial details for copying, never name or identify the actors.
   - The overall look: camera (handheld or steady, how close), lens feel, grade, subtitle style if any.
4. Do not note the reference's brand, product, logos or on-screen text; none of it is used.

## R2: map the editor's script to the reference
- Parse the editor's script first (SKILL.md stage 1: `script.txt`, `lines.json`, `cast.json`).
- Read both stories. For every script line decide by MEANING, not by words (the reference may be in another
  language):
  - `follow`: the line has a matching moment in the reference (same situation, same purpose in the story). Record the
    reference scene and its words.
  - `own`: the script goes its own way (a new event, a new argument, a different ending, our product instead of theirs).
    Record why in a few words.
- Write `map.json` (format in `scripts/ref_map.py`): `scenes` repeats the reference scenes from `ref/breakdown.md`
  (id, shot range, place, one-line summary); every `own` line needs a `reason`. and run `python3 $SKILL/scripts/ref_map.py check` until MAP OK.
- Usually the script follows the reference at the start and goes its own way later, sometimes back and forth. Both
  are fine; the map is what the scene plan uses.

## R3: our look, based on the reference
Characters (SKILL.md stage 2):
- One character per script character, named as in `cast.json`. Record in plan.json `characters.<Name>.ref_person`:
  the reference person id (`P1`...) or `own`. If the character exists in the reference, take the
  TYPE from `ref/breakdown.md` (age range, build, hair length and colour, style of clothes, attitude) and write it into
  the character sheet prompt. The face is new and original.
- Never pass a reference frame as an image input for a person, never ask for a likeness. The sheet prompt's rule
  "does not resemble any real celebrity" stays.
- Characters that only exist in the editor's script are created as in SKILL.md stage 2, in the same visual world.

Locations (stage 2):
- A place that exists in the reference: extract its best wide frame at full size
  (`ffmpeg -v error -y -ss <time> -i ref/reference.mp4 -frames:v 1 locations/<loc>_ref.png`), record `ref_frame_time` and
  `ref_frame: locations/<loc>_ref.png` in plan.json, upload it and pass it as a
  loose style reference to the location still. Prompt start: "A NEW photoreal empty interior in the same style, light and
  colour palette as the reference image, not a copy: different exact layout and decoration. No people, no readable text,
  no logos, no brand products." Then the LAYOUT objects and props our script needs.
- A place that only exists in the editor's script: first check whether a reference place fits the story (reuse it if
  logical, decided). Only when none fits, create a new place in the same visual world (same light quality, grade and
  style level as the reference places).
- From here on the location still works exactly as in SKILL.md stage 6 (later clips use a frame from our own
  approved clip, never from the reference).

Voices (stage 3): use the reference voices as a guide for type only (age, energy, warmth). Cast from the ElevenLabs
library in the script's language as usual. Characters keep their voice through follow and own scenes alike.

## Scene plan and prompts in `own` parts
- An `own` stretch gets scenes that fit the script's context: who is there, where it logically happens, what they
  are doing, what time of day it is after the previous scene. Keep the same characters, outfits (unless the story moves
  to another day), voices and visual style, so the viewer never feels a break.
- Write the prompt from the same template; nothing in it refers to the reference video.
- Facts from the script still decide what is visible (counts, objects, who has left).

## Editing
- Our editing rules only (decided): cut it by the rules in (`sound_and_edit.md`). The reference's shot rhythm
  is not copied.
