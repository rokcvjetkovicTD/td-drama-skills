<!-- The drama-lessons SKILL.md as it was before the 7 Dec 2026 consolidation (19 standing steps). Frontmatter removed so it is never loaded as a skill. -->

# Drama lessons

The drama-ad skill holds the approved standards (`decision_log.md`, `checklists.md`, `standing_rules.md`). This skill
holds what we learn on top of them, ad by ad, so the next ad starts smarter than the last one. A lesson is worth
keeping only when it would change what you do next time: a wording, a setting, a check, a question to ask earlier.

`$L` = `python3 "<this skill's folder>/scripts/lesson.py"`. The rules live in `lessons.json`; `lessons.md` is the
readable copy the script rewrites after every change. Never edit either by hand.

**The team skills stay untouched.** Never edit `drama-ad` or `comfy-router` (their SKILL.md, references, scripts or
config): they belong to the team and are updated centrally. Everything we add goes into this skill, as a step below
or as a lesson.

## Additional steps on top of drama-ad (do them in every ad)
1. **Load this skill first.** Before drama-ad's stage 0, read this SKILL.md and run `$L show` (all rules, one line
   each); open the reference files at their stage only ("What to read when" below).
2. **Name the chat after the Command Center task, first.** The very first thing in every ad chat (new or resumed),
   before any other step: set the chat title to the task's name exactly as Command Center shows it (e.g.
   `PACK 30.5 S7 C-MOM / Cortisol belly · DE`; from td_tasks/td_task "title", or ask the editor). In the Claude app
   use the session title tool (`set_session_title`, session "self"); where there is none, ask the editor to rename
   the chat. One chat per ad, so every ad's chat is found by its name. (Editor, 4 Dec 2026, lesson L88; this replaces
   the earlier `<AD_CODE>_<LANG>` title. The project folder keeps its `<AD_CODE>_<LANG>` name.)
3. **Lessons before each stage, lessons after each event** (below), and the end-of-ad pass in drama-ad's stage 10.
4. **Open the Seedance toolbox before the pilot and before every regeneration.** `reference/seedance_toolbox.md`
   holds untested techniques (from public Higgsfield skills, adapted to Comfy Router) sorted by the problem they fix.
   It ranks below the template, the decision log and the lessons, and only adds wording inside the template's
   blocks. Say in one line when a technique from it drives a decision, and record the result with `$L add`
   (worked or did not), so tested techniques become lessons.

5. **Plan each location's space, cameras and movement before its first prompt.** Write `blocking/<Lxx>.md` in the ad
   folder from `reference/blocking_template.md`: a top-view floor plan, the line of action and the one camera side,
   each person's start, movement path (direction relative to the camera) and end, named camera setups (A master,
   B and C close shots, D insert) with shot size and movement calculated by shot_spec.py (step 14), one light source,
   and the shot list per clip. Every
   clip prompt of that location copies the same layout, camera side, light line and setup names.
6. **Check the voices in every clip.** After `finish_clip.sh`, run
   `python3 "<this skill's folder>/scripts/voice_check.py" <clip_id>` from the ad folder: it measures each speaker in
   the finished clip where the clip's own subtitles place them (Seedance re-times the lines, so the scene-audio times
   do not fit the clip) and compares with the cast voice in the scene audio. Listen to every speaker it marks
   (over 12 percent), and compare the same character across clips; a voice that drifts is a speech fail.
7. **Subtitles must fit the 1:1 view; the picture follows the team's framing.** The shots keep the official framing
   (9:16 first, 4:5 second; no square or safe-zone wording in a prompt, drama-ad "Never" list). After `finish_clip.sh`
   (and after any extra subtitle pass, such as a VO), run
   `python3 "<this skill's folder>/scripts/subs_11_check.py" <clip_id> [file.ass]`: every subtitle must sit fully
   inside the 1:1 crop (21.9 to 78.1 percent of the frame height) and the 4:5 crop. If one is outside, move it up and
   burn it again before the clip is shown. Also run the team's crop check in 1:1 for the report only
   (`crop_check.py clips/<id>.mp4 1:1`, rename `clips/<id>_crop.png` to `clips/<id>_crop11.png`, put the 4:5 picture back);
   a face cut in 1:1 is noted, never a reason to regenerate.
8. **The hook must grab at once, and I may build it.** The first 2 to 3 seconds of the ad carry the strongest moment of
   the story. Allowed without asking: changing picture and edit (order of shots, a flash-forward of the strongest
   moment, faster cuts, a sound hit) and choosing which script line opens the ad, word for word (for example the
   brief's hook line as a cold open). Never new words: the script stays as delivered (L1). Say in one line what hook
   you built and why. Our own data (`reference/directing_craft.md` section 1): under a 25 to 30 percent hook the ad
   rarely sells, and a hook with an empty middle loses buyers. So: open on the line that carries drama, context and
   promise; the first frame is close and clear (MCU or CU, the conflict readable in the first second); the main
   character is on screen from frame one; a cold open or flash-forward links back within the first 25 percent.
   Procedure in `reference/hook_playbook.md` (Hook Maxxing workshop): at stage 1 run `scripts/hook_pick.py`, fill
   the Drama / Context / Promise table in `hook.md` for the top candidates (the brief's hook line first), and record
   the pick in plan.json `"hook"`; prefer a first sentence of 15 words or fewer with a person and a conflict (a long
   reading task lost: 14 percent hook). The first shot shows the line's key object or situation literally, with the
   people large in frame (the invitation in her hands, the bag changing hands), never a neutral portrait or an
   abstract scene. preflight checks the opening clip.
9. **Dramatic effects in the edit.** On top of drama-ad's room tone and spot effects (stage 8): short sound hits and
   stings on the key moments (a reveal, a cruel line, a decision), whooshes on cold-open and flash transitions, a quiet
   tension bed (drone or low music) under tense scenes, ducked under the dialogue (about -28 to -32 dB relative to it,
   never masking a word); visual accents made in the edit: a slow digital push-in on a face, a short freeze frame, a
   flash cut. Seedance prompts keep the template's "no music" and "no zooms"; all of this is added in the edit.
   Make sounds with drama-ad's `el_sfx.py`, keep them in `sfx/`, list them in the edit list like spot effects.

10. **Show every rough cut in the HTML player with all formats.** After each rough cut (drama-ad stage 9), update
    `out/player/index.html`: the newest rough cut first, then every finished clip of the ad as its own entry
    (`<option value="../<AD_CODE>_<id>.mp4">Clip <id></option>`), so the editor sees each clip and the cut in 9:16,
    4:5 and 1:1. Open the player in the browser and the rough cut in QuickTime (focused), and send the rough cut file.

11. **Preflight before every generation, to get it right the first time.** After writing a clip's prompt and body,
    run `python3 "<this skill's folder>/scripts/preflight.py" <clip_id> tmp/<clip_id>_t<k>.json` from the ad folder,
    and before an image job think through the same questions. It turns every failure we have paid for into a check:
    row timing (speaker on screen to the last syllable, reaction cuts only in pauses and at most 0.7 s), risky words
    (learned from our own swap errors in `reference/risky_words.json`, pronoun pairs, merge risks; name at most 4 per
    clip), outfits that differ from the sheet (they leak back: use the sheet outfit or make an outfit variant first),
    movements without a direction from the camera, unfinished endings, wrong location reference (frame vs still),
    missing VO sentence, template and toolbox lines. Fix every WARN or say in one line why it stays, and only then
    show the price. Every new failure after a generation goes back into the checks (a word into risky_words.json, a
    pattern into preflight.py), so the same mistake is never paid for twice.
12. **A good take with one small flaw is polished, not regenerated.** When a clip is right apart from a single word or
    short phrase, fix it with drama-ad's word swap (wordpatch.py, adjacent words as one unit when needed) instead of a
    regeneration, and accept small deviations that do not hurt the story (an outfit that matches the sheet). Say what
    was polished. A regeneration stays for picture faults and for speech the swap cannot fix. When wordpatch.py says
    "cannot find in reference" (compound words, loanwords such as Taillentrainer), find the word times in both files and
    use our `scripts/wordpatch_at.py` (same method, given times); a short line whose voice drifted (voice_check, per line)
    is swapped the same way.
13. **Product, Meta and filter rules from the team onboarding.** Read `reference/product_and_policy.md` at stage 1
    and before the first clip prompt. At stage 1: flag risky claims in one line (never change the script), and flag
    any scene that needs something Meta forbids (doctor, bed, mirror, body focus, pills, creams) with its "show
    instead" option before sheets or stills are made. Every shot shows literally what the script and brief say; a shot
    that needs an invented action, prop or place is asked first, also in automatic mode. In prompts: products exactly
    as the reference and never oversized, the handle rule next to the tumbler, the frother only lies on the table,
    "no coffee products of any kind" in clips without products, "(NO BRAND)" on other objects, accessories described
    positively ("plain earlobes without jewellery"), no filter words (preflight's `policy` lines). Before a
    regeneration try the edit first (cut, crop, blur, longer neighbouring shot, speed). When a prompt changes, show the
    whole new prompt and one line on what changed. Run the QA additions at the end of that file on every clip.
    Currency is always the market's local currency (symbol and format) in everything we write; a foreign currency
    in a market script is flagged at stage 1, never changed by us.
14. **Calculate every camera setup before the first prompt of a location (shot grammar).** Together with the blocking
    plan (step 5), write `blocking/<Lxx>_setups.json` (size, lens, angle, who is in frame, screen sides, the one light)
    by `reference/shot_grammar.md`, and run `python3 "<this skill's folder>/scripts/shot_spec.py"
    blocking/<Lxx>_setups.json` from the ad folder. It turns each setup into numbers (frame height, lens, distance)
    and one fixed SETUP line, writes the LIGHT line, and predicts before any money is spent where eyes, mouths and
    subtitles land in 9:16, 4:5 and 1:1. Fix every WARN (people side by side in a tight vertical frame, mixed standing
    and sitting, a speaker outside 4:5, subtitles outside 1:1, a wide lens on a face, a camera behind the wall, a
    crossed line) or say why it stays. Copy the SETUP lines into FRAMING and the LIGHT line into LOOK word for word;
    every storyboard row names its SETUP; preflight checks it. Use the angle and light to tell the story (slightly
    high on the humiliated before, slightly low and soft warm light on the after reveal, 85 mm on faces). For a
    picture of a setup, the team tool `assets/shot_builder.html` (kept unchanged) can be driven with `--sb`; never
    use its prompt.
15. **Direct every shot by craft (directing course).** Read `reference/directing_craft.md` at stage 5, before the
    pilot and at every rough cut. Plan a colour arc per location (`"arc"` in the setups file: problem cooler and
    harder, result warmer and softer, butterfly light on the after reveal) and carry it with light and wardrobe, never
    by grading skin. One focal point per shot; on the product's line the character's gaze, hands and head turn to the
    bag. Plan the after reveal as a match cut of a before shot where the script allows it, and a half-second silence
    before the turn. Fill the continuity sheet of each location (blocking section 7) before reviewing its clips.
    Review every clip and rough cut craft by craft (section 9), with the three hold checks: character in the first
    3 s, every scene answers the hook, the hook's context comes back fast. preflight flags jump cuts (same SETUP in
    two rows), stalls (rows over 7 s) and slow motion; shot_spec flags eyelines that miss and light against the arc.
16. **References from one 4K master, and a picture for everything described (AI CC meeting 4 Dec 2026).** Make each
    location still as one 16:9 master at 4K (3840x2160 if the router accepts it; price first), cut every setup's
    9:16 reference from it with `scripts/ref_crops.py` (soft close crops become a Seedream edit of the crop), and give
    every element the story depends on its own reference image (key prop, special outfit, a detail that must match),
    named in REFERENCES. At most 10 images per job; preflight counts. With a reference video, write `ref/details.md`
    (how it looks, in detail) and `ref/improve.md` (three to five concrete ways ours will be better) before planning.
    The blocking plan and setups file of each location are therefore written at stage 2, before its stills (refined
    at stage 5 with the clip times). Build the location as a Blender set with `scripts/blender_set.py` (rooms, people, cameras from the setups file;
    renders every setup and the 16:9 master, checks faces, 4:5, blocked faces, backlight, crossed lines and gaze), fix
    its WARNs, then make the empty renders photoreal with its Seedream prompts. Details in `reference/team_process.md`
    sections 1 to 3 and 9.
17. **Coverage for long conversations, continuity between clips.** A location with about 40 s of dialogue or more gets
    at least four setups besides inserts, and a clip of 20 s or more at least three (shot_spec and preflight warn).
    After every batch run `scripts/continuity_pair.py` and compare the end of each clip with the start of the next
    (outfit, hair, props, fill level, positions, light, screen sides). team_process.md sections 4 and 5.
18. **Engagement cut, then music last.** I may cut the video for engagement without asking (picture and edit only,
    never script words, never faster speech): trim silences and dragging tails, tighten gaps, cut on words, start shots
    on a closer moment. Rough cuts and the final are assembled without music; after picture lock I write
    `music_cues.json` from the story beats and lay one commercially licensed track under the ad with
    `scripts/music_mix.py` (ducked under the voices, -16 LUFS, true peak at or below -1 dBTP), and note the source and
    licence in report.md (no source is approved yet: deliver without music until it is, L84). The extend clip and edit clip modes no longer exist. team_process.md sections 6 and 8.

19. **Heightened, real emotion at every hit (editor, 4 Dec 2026).** Insults, betrayals, humiliations, rejections and
    shocking reveals get a strong, immediate reaction that a viewer reads in one second with the sound off; the after
    triumph is just as big. Real faces, not theatre: the emotion lives in the eyes, face, breath and voice (tears
    welling, chin trembling, breath catching), never grimaces or arm-waving. Never write restraint words for the hurt
    character at a hit (does not cry, controlled, stoic, without a sound): that is why C20_TAILLE_DE came out stoic.
    Stage 1: mark plan.json `"hits"`. Stage 4: tags with audible pain, check with `scripts/emotion_check.py` before
    recording. Stage 6: PERFORMANCE asks for strong, fully felt emotion; each hit gets its own reaction row (CU, 1.5 to
    3 s, 2 to 4 visible actions); preflight warns. Stage 7: a stoic reaction at a hit is a visual fail.
    Details in `reference/performance.md`.

## What to read when (keep the chat light, team_process.md section 7)
| When | Read |
|---|---|
| Stage 0 | this SKILL.md, `$L show` (all rules, one line each) |
| Stage 1 (script) | `$L show script`, product_and_policy.md, hook_playbook.md sections 2 and 3, performance.md section 2 (mark the hits) |
| Stage 2 (sheets, stills) | `$L show characters`, `$L show locations`, team_process.md sections 1, 2 and 9 (Blender set), set_example.json; the blocking plan and setups file are written here already (blocking_template.md, shot_grammar.md), because the set and the stills come from them |
| Stage 3 and 4 (voices, takes) | `$L show voices`, `$L show dialogue`, performance.md section 3 and emotion_check.py |
| Stage 5 (scene plan, blocking) | `$L show scenes`, blocking_template.md, shot_grammar.md, directing_craft.md sections 2 to 6, hook_playbook.md section 4 |
| Stage 6 (prompts) | `$L show prompts`, seedance_toolbox.md (pilot and regenerations), product_and_policy.md sections 3 to 5, performance.md section 4 |
| Stage 7 (checks) | `$L show qa`, product_and_policy.md QA additions, directing_craft.md section 9, performance.md section 6 |
| Stage 8 to 10 (edit, music) | `$L show edit`, directing_craft.md sections 6 and 7, team_process.md section 6 |
Open `lessons.md` only for the why or evidence of one lesson. Read scripts' WARN lines, not their whole output; put
long outputs in files and grep them; send heavy looking (reference breakdowns, many frames, long transcripts) to a
subagent that returns only the findings. When a chat grows long, finish the stage, keep progress.json current, and
continue in a new chat under the same project name.

When the editor asks to add a new standing step ("dopiši v naš skill", "add this to our skill"), add it to the list
above and record it as a confirmed lesson with their words.

## Read (start of every ad, and before each stage)
- Stage 0 of drama-ad: `$L show` once (every rule in one line; the full `lessons.md` only when a lesson's why or
  evidence is needed).
- Before a stage: `$L show <stage>` (stages: workflow, script, reference, characters, locations, voices, dialogue,
  scenes, prompts, qa, edit, costs, tools) and apply what applies.
- **Confirmed** lessons are followed like the checklists. *Candidate* lessons (seen once) are followed too, but when one
  drives a visible decision, tell the editor in one line ("I'm using what we learned on the last ad: ...").

What wins when things disagree: money rules and the 480p limit, then the standing rules, then Luka's decision log,
then the editor's word in this ad, then lessons. A lesson never overrides those; if one seems to contradict them, ask
the editor and record the answer.

## Write (the moment something teaches you)
Write a lesson right after any of these, before moving on:
1. **The editor decides or corrects** something that will come up again ("the script is never corrected", "stop at
   every step", "Sie in shops"). Record with `--confirmed` and their words as evidence.
2. **A regeneration fixed a problem**: the failure, and the change that fixed it (prompt wording, reference order,
   clip length, a different lead-in). If the regeneration did not fix it, record what did not work: that saves money too.
3. **A check failed for a reason likely to repeat**: words Seedance blurs, a speaker cut in 4:5 because of the layout,
   a policy item (pills, bare belly) that slipped into a frame.
4. **A pilot or first clip was approved**: what in its prompt made it work, if it differs from the template.
5. **Cost or time facts** that change planning (price per 30 s clip, words per minute in a language, how many
   regenerations a scene type needs).
6. **Tool tricks**: how a reference was downloaded, a ffmpeg command that solved something, an error and its fix.

Command:
`$L add <stage> "<rule>" "<why>" "<evidence>" --ad <AD_CODE> [--confirmed]`

How to word it:
- The rule is an instruction for next time, general enough to apply to another ad: "Name every product box as
  'plain white box, no label' in shop prompts", not "S04 had a logo".
- Why: one line, the consequence it prevents ("Seedance invents brand names on empty boxes").
- Evidence: the clip, take and what happened ("S04a_t1 showed 'SLIMFIT' on a box; t2 with the wording was clean").
- English, short, no em dashes (standing rules apply here too).

The script avoids duplicates: a nearly identical rule in the same stage is counted as a new sighting instead, and a
candidate seen in two different ads becomes confirmed by itself. When a rule is only somewhat similar, the script
stops and shows the existing lesson: if it is the same lesson, use `seen`; if it is really a different one, repeat
the add with `--new`. When you see an existing lesson hold again, call
`$L seen <id> "<evidence>" --ad <AD_CODE>`. When the editor confirms one, `$L confirm <id> "<their words>"`. When a
lesson turns out wrong or outdated (a model update, a new standard), `$L retire <id> "<reason>"`; never delete.

## At the end of every ad
In drama-ad stage 10, before the report: go through the regenerations, word swaps and the editor's answers of this ad,
make sure each one that taught something is in the lessons, and list in `report.md` under "Lessons" the ids you added
or confirmed. Tell the editor in one line how many lessons were added.

Not lessons: one-off facts of this ad (names, the story, this ad's locations), anything already in the decision log or
checklists (use `seen` only if it was in doubt), and guesses nobody tested.
