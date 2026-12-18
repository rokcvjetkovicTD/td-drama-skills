# Process: figures, sources, references, Blender sets, reference videos, coverage, edit, tool fixes

Built on 7 Dec 2026 from the AI CC meeting of 4 Dec 2026 and the cost, source and tool lessons of our first ads
(original: `archive/team_process.md`). Open only the section a step names. Section 8 only when a tool fails.

## 1. Planning figures
- Seedance 2.5 at 480p: about 0.105 USD per second (3.15 USD per 30 s clip). Estimate = spoken minutes x 60 x 0.105,
  plus 10 to 15 percent for tails and lead-ins, before regenerations.
- Seedream 5.5 billed 0.035 USD with no reference image, 0.043 with one, 0.051 with two; the router estimate prints
  two decimals, so quote the billed figure (R35).
- German drama scripts: about 130 spoken words per minute (1,272 words in lines.json is about 9 to 10 min).

## 2. Sources and downloads
- Atria links (app.tryatria.com/ad/...) open without login: open the page in the built-in browser, press play, read
  the video element's src (cdn.tryatria.com/adfiles/<id>.mp4) and curl it to `ref/reference.mp4`.
- Coffee 2.0 product images: Drive shared drive "Tasty Dose", folder "COFFEE 2.0 COFFEE" (COFFEE PACK.png), the
  per-flavour *-HERO-BAG.png files, and the "Product images" folders Command Center writes. Pick by the brief's
  product and flavour; ask before downloading.
- The country CTA videos (shared drive "Tasty Dose", folder "CTA - Tasty Dose") are no longer used: the ad ends on its
  last clip (editor, 2026-12-09, R32).
- Drive download: download_file_content saves an image under the session's tool-results folder (path in the result),
  not as base64. Copy it into the ad folder and compare its byte size with the Drive metadata.

## 3. References
- With a Blender set the photoreal 16:9 master (3840x2160) is the room's single source. Photoreal setup references
  only for WS and MWS; for MCU, CU and INSERT pass the master and describe the background in words (L105).
- Rooms under about 3 x 3 m and exteriors fail as 16:9 masters: make those views as 9:16 setup images (L103).
- Fallback without a Blender set: `scripts/ref_crops.py blocking/<Lxx>_setups.json locations/<Lxx>_master.png` cuts
  9:16 references; a crop under 900 px tall is too soft, so make that view as an edit of the crop.
- Name each passed reference in REFERENCES ("@image4 is the background behind Maria in SETUP B").
- After the first clip of a location is approved, extract a clean wide frame (SETUP A, everyone in frame) into
  `locations/<Lxx>_frame.png`. Later clips of the same day pass it instead of the still and say it is a frame from the
  approved previous shot; check this before pricing the next batch. Another day: the people-free still (L55).
- Seedream 5.5 accepts at most 10 input images, each under 10 MB, and caps an image at 8,294,400 pixels: 3840x2160 is
  its largest 16:9 size, 2400x3200 its largest 3:4. A 4K PNG can pass 10 MB: send JPEG copies
  (`ffmpeg -v error -y -i refs/<Name>.png -q:v 2 tmp/refs_jpg/<Name>.jpg`), never change the PNG master (a
  colleague's skill, Dec 2026).
- A Seedance `reference_audio` must be at least 1.8 s long (shorter is refused before billing): give a short insert
  its line with a lead-in and tail.
- The wide setup gets its own 9:16 reference that already holds every element the people stand at or lean on (a
  staircase, a banister, a whole worktop, the counter with its products): with only the 16:9 master Seedance crops
  the element off and leaves a stray piece, one step without stairs; write "both feet on the floor" (L120).
- Background and light in close shots (L143): name what stands behind each person, in the same words in every clip of
  the place, and keep the same brightness; "background softly out of focus" alone lets each clip invent a background,
  which also changes the light on the face. From the second clip of a scene on, pass one frame of each person's
  approved angle as an extra reference and write a BACKGROUND AND LIGHT block that binds every shot of that person to
  it (framing, background, brightness, colour); the SETUP lines stay word for word.
- Every element the story depends on gets a picture in `refs/` (key prop, special outfit, a door that must match),
  named in the prompt ("@image5 is exactly the wedding invitation she holds: cream envelope, opened, no readable
  text"). No readable text on any made reference. At most 10 images per job.

## 4. Blender set
`scripts/blender_set.py` (Blender 5.3 in /Applications) builds the location as a 3D set and renders every setup in
about 5 s: one true room from every angle, with checks no prompt can make (faces out of frame or 4:5, blocked faces,
backlight, crossed lines, wrong gaze, a camera moved because the room is small).
- Input: the setups file plus "room", "style", "furniture" and "positions" (format in the script header, example in
  `reference/set_example.json`). Exteriors: `"interior": false` (no ceiling) and `room.open_walls`.
- Design the set object by object (R11). A lived-in room has its everyday things (a kitchen: sink, hob, oven, fridge,
  wall cabinets, kettle, fruit bowl, table and chairs), or it renders as an empty rental flat. A celebration table is
  in use: wine with blank labels, glasses partly filled, used plates, finger food, a cheese board, bread, flowers,
  candles in small lanterns, gifts and cards; never a bare cloth with only the cake.
- Run from the ad folder: `python3 "<this skill's folder>/scripts/blender_set.py" blocking/<Lxx>_setups.json`
  (`--quick` while blocking). Fix every WARN. When the editor moves things in `blocking/<Lxx>_set.blend`, copy the
  positions back (or give a setup "cam" and "aim").
- Outputs: `blocking/<Lxx>_view_<setup>.png` with grey mannequins, the empty `locations/<Lxx>_blockout_*.png`, and
  `tmp/<Lxx>_photoreal_prompts.json`.
- Photoreal pass (R10): first check that the empty master shows every main fixture (a small room's wall camera sees
  little). Setup images pass the photoreal master as a second image ("the same room as @image2"). An approved master
  that deviates from the set becomes the canonical layout: move the fixtures in the setups file, re-render, and make
  every other view from the corrected set or as an edit of a consistent image (L107).
- Set details the editor corrected: a seated receptionist gets a desk-height counter (about 75 cm, a low front ledge;
  1.05 m hides her to the head) and an open laptop with only the blank back of the lid to the camera; check photoreal
  references for bent or slanted wall surfaces near windows (L131). A kitchen runner rug lies in the cooking zone.
- Adding things to an approved location (L144): every added object stands in the same place in every reference view
  (compare object by object); never draw a floor object in a view whose camera cannot see that floor (say so in the
  report); window coverings only as curtains that open to the side or slat blinds, never roman blinds.
- Assets only with a clear licence: Poly Haven (CC0), Blender primitives; check BlenderKit or Sketchfab licences
  first; never a branded object.

- Kitchens and offices with real clearances, checked on a dimensioned floor plan before any render and shown to the
  editor with the new image: a tall fridge ends a cabinet run, in line with the fronts, never in front of base units
  or against an island; an island keeps about 1 m of aisle; furniture flush against a wall is storage, never a desk
  whose monitor faces the wall (L266).

### Live Blender (the `blender` plugin), an extra on top of the script
The script stays the standard build (R9): it needs no open Blender, and only it makes the checks (WARN lines), the
blockouts and the master. The local `blender` plugin (tools `mcp__plugin_blender_blender__*`, set up 2026-12-08)
drives the editor's open Blender and is only for adjusting a built set live and for looking.
- When: the editor wants to move a camera, furniture or a light and watch it; a quick frame check before a full
  render; trying a free asset in the room. Never as a replacement for blender_set.py.
- Needs Blender open with the Blender MCP add-on's server running (sidebar N > BlenderMCP > Start MCP Server). Call
  `get_addon_status` first. When it cannot connect, say so in one line and carry on with the script: never hold up
  an ad for it.
- Open `blocking/<Lxx>_set.blend` with `execute_blender_code`. Opening a file replaces what the editor has open:
  check `bpy.data.is_dirty` first and ask before discarding unsaved work.
- Look with `look` (mode "camera", shading "solid", a small max_size); "rendered" only when the light matters. A
  live look is never the blockout or the master (R10).
- The setups file stays the source of truth: blender_set.py rebuilds the .blend from it on every run, so after a
  live change copy the positions back (or give the setup "cam" and "aim") and run the script again, or the change
  is lost and unchecked.
- Assets: `search_assets` and `import_asset` with Poly Haven only (CC0; switched on in the add-on panel); Sketchfab
  and Poly Pizza licences are checked first, as above. An imported asset lives only in the .blend: add it to the
  setups file as furniture, or it is gone on the next run.
- Money: the plugin's paid tools (generate_3d, generate_gaussian_world, generate_image, generate_video) are denied
  in the settings. Never use them and never call a paid generator through `execute_blender_code`: every
  generation goes through comfy-router with the team's money rules.

## 5. Reference videos (remix, or any brief with a reference)
- Before planning, a subagent goes through the reference (contact sheets, frames at the first second, every reveal,
  the product moment); write `ref/details.md`: framing, light and time of day, wardrobe, props, how the conflict is
  shown, pacing and cuts.
- Then `ref/improve.md`: three to five concrete ways ours will be better, checked against craft.md section 1.
- The reference sets people types, places and feel; our blocking and editing rules decide the shots. Never copy
  shots (team decision log: "our own version, not a copy"); if an editor asks for the same shots, point to it.
- Cut every reference place frame so no person is in it before using it as a style input; where people fill every
  shot, describe the place in words.

- An iteration remix (ITER task): take only story beats, pacing and character types from the winner; places, season
  and colour palette come from the brief, so Meta does not see the same ad (L213).

## 6. Coverage and continuity
- About 40 s of dialogue or more in a location: at least four setups besides inserts (the master, one close setup per
  speaker, and a CU for the peak line or an over-the-shoulder reverse). Tighten as tension rises; go back to the
  master after a turn. A clip of 20 s or more uses three setups or more. shot_spec and preflight warn.
- State changes are written once in plan.json `"continuity"`: `[{"who": "Maria", "from": "S03", "until": "S05",
  "text": "her glasses are off"}]` (until is optional). preflight warns when a clip in that range does not say it:
  video models forget a dropped pair of glasses or a handed-over bag between clips unless every prompt states it.
- When the first approved clip of a location shows a layout that differs from the blocking (sides, who stands where),
  the clip becomes the layout: rewrite LAYOUT and the setups file from it, extract its frames as references, and fix
  earlier clips the cheap way (a short clip regenerated mirrored, a stray background person cropped) instead of
  regenerating the good clip (editor, L116).
- After every batch, `scripts/continuity_pair.py` puts each clip's last frame beside the next clip's first frame
  (`tmp/continuity_<Lxx>.png`). Compare outfit, hair, props, fill levels, positions, light and screen sides, and fill
  the continuity sheet (blocking_template.md section 7).

- Continuity across cuts (R38):
  - A change of people at one place (one leaves, another arrives) is on screen: a row or a short silent bridge with
    the exit and the entrance in one wide, each on her own lane; the reference's wordless shots are the bridges. A
    LAYOUT sentence like "has just come out" puts nothing on screen (L200).
  - An object follows its carrier: write its place into every row ("on the step" / "in her arms"); goods that came
    by post lie as packed, the top one facing the camera, not lined up for the lens (L210).
  - An emotional change between two shots is bridged by the silent beat at the start of the second shot (lips
    pressed, eyes lowering, 1 to 1.5 s before the crying line); never trim it as a pause, and do not try a one-take
    of the change: Seedance barely moves crying lips (L256).
  - A lean in one shot continues in the next: she stays close and straightens up only on screen, before a wider shot
    shows them apart (L257).
  - A change of state is a natural human action that causes it (he turns the loose ring and slides it off over the
    knuckle, then looks at it), never an object moving by itself (L264).
  - A removed prop is gone from every shot of the location, first of all the arrival wide: one frame per shot of all
    the location's clips before saying it is gone. Where a person walks behind it, two cleaned stills crossfaded over
    the walk (bag_fix2.py); an inpaint fill leaves a smudge (L267).

## 7. Engagement cut and music
- Engagement cut without asking, picture and edit only: trim silences before first words (Seedance often starts 2 to
  3 s late), tighten gaps that are not dramatic pauses, drop dragging tails, cut on words, start shots on a closer
  moment, reorder shots inside a scene. Never script words, never faster speech. Say in one line what was cut.
- Music source: ElevenLabs Music (editor, 2026-12-14, R31), made after picture lock, priced and asked before
  generating (recipe below, L208). Any other source (Meta Sound Collection, a business licence such as Epidemic Sound
  Business or Artlist Max Business, ACE-Step) only with the editor's yes. Never YouTube, TikTok sounds or unlicensed
  tracks.
- Write `music_cues.json` after picture lock either way (a lift under the hook, a low bed under the problem, warm
  under the result, up under the last shot). Mix with `scripts/music_mix.py out/<cut>.mp4 <music>
  out/<cut>_music.mp4 music_cues.json` or music_sections_example.py (below); source and licence in report.md.

- Pace pass when the drama drags (L201): pace_scan.py lists pauses, leads, tails and long stills; sort each pause by its
  frames: dead air (cut to 0.3 to 0.8 s), tension (keep the face after a hit, the breath before a decision), scene end
  (1.2 to 1.8 s). Build from the un-subtitled tmp/<clip>_TV.mp4 as kept frame ranges (pace_example.py), then burn the
  subtitles again inside 1:1. Cuts sit on shot changes; a pause inside a shot is cut with a punch-in 12 to 15 percent
  tighter (warpAffine about the face, at most 115 percent at 480p). No fade between following ranges, 100 ms where a
  cut edge is loud; qa_gate every paced clip; voice-over may run up to 6 percent faster with the pitch kept.
- Sound design goes through assemble_sync.py (L192): spots at the MOMENT minus the sound's own peak, beds looped and
  ducked under voices, rooms for tones. ElevenLabs booms and drones sit under 150 Hz, which a phone does not play:
  add harmonics in 170 to 1400 Hz (sfx_prep_example.py) until 150 to 400 Hz carries about a quarter of the energy.
  Afterwards: transcript unchanged at every accent, speech level unchanged, no digital silence in any shot.
- An indoor-sounding voice outdoors: keep the speaker's voice and shorten its room tail (dereverb per frequency, EQ
  towards her good outdoor line, level matched); never swap in the dry take (L193).
- A colour change of a liquid or object keeps the generated pixels and shifts only their shade (a tint under a soft
  key, coffee_shade.py); never a flat colour in a masked shape (L199).
- Music, when the editor chooses ElevenLabs Music (L208): lock the picture first; POST /v1/music, model music_v2_5,
  a composition_plan with one track per act and each chunk as long as its scenes (negative styles: vocals, drums);
  /v1/music/plan is free and tests access; 0.15 USD per minute, asked before. Mix with music_sections_example.py: one
  gain per track, 1.5 s ramps, ducking under speech, the drone out where music plays, at the levels below; check each
  track for words.

### Levels (one table for every mix; R45, R31)
Every other level in these files points here (cleanup 2026-12-18: four different numbers for the bed had grown in).

| Layer | Level against the dialogue | How |
|---|---|---|
| Finished voice | -16 LUFS, peak under -1.5 dB | close_mic.py or the team's TV treatment, one of them (R45) |
| The bed: room tone or the place's ambience | 22 dB under (street, cafe) to 25 dB under (quiet room) | after the treatment, clean, never amplified from a near-silent file; finish_wan.sh lays it on the review copy from plan.json "sound" |
| Foreground action (footsteps, a box set down, a gate) | 14 to 18 dB under | drama-ad el_sfx.py, on the frame of the action |
| Small background detail | 19 to 24 dB under | |
| Distant life (a car far off, a dog, a laugh across the room) | 26 to 28 dB under | |
| Music under dialogue | at least 15 dB under in the worst second | mix_bed.py --under 21 --gap -4 (its defaults); 15 to 17 under a voice-over montage, 12 to 14 on a reveal or the last shot |
| Dead air | under 5 percent of a scene below -60 dBFS | scene_check.py seq; a clip alone: speech_natural.py |

Sources: the team's sound_and_edit.md (bed and effects), L326 (music), L453 (dead air).

### Joins and trims (R41)
- After finish_clip check the last shot: when the trim (last word + tail) lands just after a cut, a fraction of the end
  beat stays as a flash. Pass a tail that keeps the whole end beat (clip length minus the last word) or one that ends
  before that cut (L121).
- Before a rough cut goes out, check every join by numbers: the first and the last shot of every edit-list entry runs
  at least 1 s or is cut off whole at the shot change (an in point just before a cut leaves a two-frame flash). Read
  the three shots around a join as a sequence: A, B, A is fine; A to A (the same person from two clips) is a jump, so
  drop the reaction close-up that ends the first clip when the next opens on the same person, also with a short other
  shot between them. A reaction stronger than the script's direction (sobbing where it says tears standing in her
  eyes) is cut: the next shot cannot follow it (L161).
- The team's assemble.py lets one frame after an out point through (B-frames, cut by packets): an entry that must end
  on a shot change is cut to the frame first (ffmpeg trim=start_frame:end_frame with -bf 0 into
  `tmp/edl/<clip>_<part>.mp4`, audio with atrim) and goes into edl.json with in 0 and out = its length. In points on a
  shot change are safe. After every assembly `scripts/flash_check.py` must report 0 shots under 12 frames; look at the
  single frames around any join the editor names (L162).

## 8. Tool fixes (read only when a tool fails)
- Word repair ladder (R27; editor, 2026-12-16: the start text's order, never ElevenLabs audio over a generated
  mouth), each repair inaudible.
  - On-screen speech: (1) a cut; (2) a word wrong by one sound (verladen for verlassen) or with a missing or wrong
    ending (Face-li for Facelift): rebuild it from the same speaker's own sounds in the same clip with
    `scripts/phoneme_fix.py` (demucs stems of the raw clip, donor = the same sound between the same vowels, 10 ms
    crossfades, cover the first 10 ms of a plosive release) (L134); (3) a short silent insert over the approved
    sound; (4) a short patch clip (Repairs below); (5) a rewritten line once the editor approves it; (6) a whole take.
  - Speech whose mouth is not on screen (voice-over with closed lips, a speaker with the back to the camera, a line
    under a listening shot) may still take the word from the take: only its unvoiced consonants (f, s, t, k, p) with
    `scripts/consonant_patch.py` (L132); a whole word with `scripts/patch_match.py` (voice EQ from the speaker's
    lines in the clip against the take, brightness pulled to the replaced word, pitch shifted to it by at most 2
    semitones, then wordpatch_at): ElevenLabs words are about 7 to 8 dB brighter above 3 kHz and at another pitch
    (L130); a word the model left out, with silence where it belongs, with `scripts/insert_word.py`.
  - After any repair: a tight transcription, and pitch and level compared with the original word.
- Before finish_clip, `scripts/take_vs_clip.py <raw clip> <clip_id>` lists the clip's words with times, its cuts and
  each speaker's voice against the take: the fastest way to find a swapped word or a voice that changed.
- faster_whisper: decode with ffmpeg to 16 kHz mono float32 and pass the numpy array; a file path fails
  ('metadata_errors').
- take_align.py can miss the last short line of a take (cov=0): transcribe the tail with the medium model and set the
  line's times in `<take>.mp3.align.json` by hand instead of re-recording.
- Known misreads: "Taille" as "Teil", "Tal", "Talen"; "Halsstrafung" and "Unterlidstrafung" with one f;
  "Deep-Plane-Facelift" split in three. A lower match there is a recogniser effect, never worth a regeneration.
- The tight-window test decides: transcribe a tight window around the word. Right alone is a recogniser error, so keep
  the take; consistently wrong alone is a real mispronunciation, so re-record (L109, offer and CTA lines).
- qa_gate extra words at the very end with zero-length times: transcribe the tail alone and split it with demucs; a
  silent vocals stem means a hallucination, so shorten that error to the real word's times.
- qa_gate reports a whole stretch missing, often the opening lines: transcribe it alone and read the subtitle log
  before calling it a fail; the recogniser can skip a clip's opening segment.
- First subtitle stretched because the recogniser missed a short opening word ("Aber?"): fix the times in the .ass,
  re-burn on `tmp/<id>_TV.mp4` with the team font dir, trim to the same length.
- A short line Seedance speaks much faster than the take, its mouth not on screen (R27): swap the whole line, sped up
  with ffmpeg atempo (ratio = take line length / clip line length), not 2 or 3 words.
- wordpatch.py cannot swap a unit that starts at the first word of the reference audio (empty patch): give the
  reference the previous line too and shift i1 and i2. A word it cannot find at all: `scripts/wordpatch_at.py` with
  times found by hand.
- Seedance refused photoreal sheets (content_policy_violation, not billed) with an old Comfy key and accepted them
  with a key with updated permissions: when jobs with sheets are refused, check the key with the team first.
- Wait for a background router batch on its PID (`$!`) or the "Project total so far" log line, never `pgrep -f` on
  the batch file name (the loop matches itself).
- Loops over "id first last" rows: a bash `while read id a b`, never `for t in ...; set -- $t` in zsh.

### Repairs: sound and patch shots (R27)
- A wrong word inside a voice-over passage (lips closed): replace the whole sentence from the approved track, cut at
  the pauses (patch_match.py, one patch per sentence, fit 0.85 to 1.05), then swap_audit.py and a level check (L168).
  A sentence swap keeps the take's pitch: any shift beyond x0.96 to x1.04 in the swap log is a fault, most often a
  clip pitch mismeasured under a noise (L209).
- Never swap a phrase of an emotional on-screen line (crying, shouting, laughing) with the take, even in a wide: the
  calm studio voice is heard as another person. Rebuild from the speaker's own sounds in the clip, or leave the word
  and report it (L187).
- A name the recogniser hears wrong is not swapped unless the editor hears it wrong. A swap replaces the whole word:
  transcribe 1 s before to 1 s after and listen for a doubled word (L248).
- A clip regenerated only for its picture keeps its approved sound: map the new picture onto it shot by shot (anchors
  per phrase, speed changes only in pauses), then check mouths against the sound (L189). A patch shot that speaks
  faster or later: interpolate to 96 fps (minterpolate, mci) and map it with anchors at phrase starts and ends (L203).
- Before a patch shot goes in, look at the shots before and after: next to the same person in a similar size, replace
  that end with the patch's head or tail so they become one shot (L205).
- Never lay footage of a talking person over other words, even a wide with small faces; reuse a wide only where the
  person is silent, otherwise regenerate it lip-synced to the clip's sound (L259).
- After every clip measure each speaker's loudness (ebur128 on their spans); a speaker more than about 1.5 LU off
  the others is lifted with a voice-only gain (demucs vocals about +3.5 dB, +2.5 dB at 3 kHz, +1.5 dB at 220 Hz,
  remixed with no_vocals); the room stays as it was (L241).

## 9. Test bench: untested techniques become lessons (editor, 8 Dec 2026)
Every "(untested)" idea in craft.md is tried once as a cheap A/B pair instead of being guessed in a full clip. The
tests and their questions are in `reference/test_bench.json`; `scripts/test_bench.py` prepares and records them.
- When: a test's "needs" fits a clip of the current ad (an MCU and an MS, a walking shot, a hard word, a discovery
  beat). At most one or two tests per ad, offered with their price next to the batch; never instead of a needed clip.
- How: write a short A prompt (one to three rows, 4 to 6 s) from the clip's own prompt and references, then
  `python3 "<this skill's folder>/scripts/test_bench.py" make <test> prompts/TEST_<id>_A.txt tmp/TEST_<id>_A.json
  --audio scenes/<clip>.mp3 --from <s> --dur 5`. Preflight both, price both (about 1 USD for the pair), ask, run them
  as one batch.
- Judge: `test_bench.py measure <test> <A.mp4> <B.mp4> [frame.png]` makes the side-by-side frames and answers what can
  be measured (the frame similarity for opens_on_frame); answer the test's question by eye, the editor decides close
  calls. Then `test_bench.py record <test> <A|B|tie> "<evidence>" --ad <AD_CODE>`: a B win becomes a candidate lesson
  with the test's rule, an A win or a tie a lesson that the wording did not help. A second ad with the same result
  confirms it; then fold it into craft.md and drop "(untested)".
- One change per test; same references, same audio, same seconds. A test never uses a technique the team rules forbid.

### The close-up of the character in the room (test T12, blocked until Luka agrees)
From a colleague's screenwriter skill: for a single close setup, a frontal MCU still of the character at her place in
the room (a Seedream edit of the photoreal master plus her sheet: her table, chair and props as in the master, behind
her exactly what the master shows on that side, the same light direction, shallow depth of field), and the single
opens on it ("The shot opens exactly on @imageN"). It may fix the background behind close shots and hold the face
better than the master plus words (L105). It puts a person into a location image, and the team's stills are empty of
people (checklist 3, decision log), so it waits for Luka's yes; the editor asked for it on 8 Dec 2026. After the yes,
run it as test T12 on one location (set its status to open in test_bench.json) before it becomes a rule.

## 10. Comfy through Command Center (R42)
- What the house script can make changes with Command Center: the start text of the day and `python3 comfy.py` say
  it, and they win over the dated notes below (on 2026-12-16 the start text says it makes clips with sound and
  spoken clips in lip sync from a job's "audio").
- Every Comfy call goes through Command Center (https://command-center.tasty-dose.com/api/aicc/comfy/<task>/) with the
  TD key from the environment (header X-TD-Key, never printed or written, never a Comfy key, never api.comfy.org).
- Start every ad chat with the check in the repo CLAUDE.md (locally also ~/.claude/CLAUDE.md) (curl the /api/aicc/start address). No 200: generate
  nothing and tell the editor in one sentence whether the session is local or in the cloud and what to do.
- The comfy.py td_task gives for the video is the house route: download it into the video's jobs folder, read it
  first, check that its API line names command-center.tasty-dose.com/api/aicc/comfy/, run jobs.json with it (a second
  run skips what is made). On 2026-12-09 it made only silent clips from image references, so spoken, lip-synced
  drama clips cannot go through it: say so before planning a Comfy run for dialogue (L172).
- Spoken, lip-synced clips: the old body (scene audio as reference, generate_audio true) sent with
  `scripts/cc_comfy.py`, `TD_TASK=<task id>` in front, for as long as the team's router.py has no TD_TASK support
  (grep it first). Before each generation step ask the editor how they want it (lip sync or voiceover, which model)
  with the price (L177).
- Costs: Command Center writes the Comfy cost when the result is fetched through it; `td_aicc_cost` only for a
  generation made outside Comfy (Higgsfield), right after it.

- In a cloud session cc_comfy.py falls back to Command Center's file address when the provider's host (*.volces.com)
  is refused; if a run still stops on that 403, run the same batch again (the request id is kept, nothing is paid
  twice) or fetch the result with td_download_link (L216).
- Submitting a finished drama (L207): td_upload_link with kind final, intro and the whole shot list from 0 to the end
  without gaps (first shot of each generation with its prompt up to 3000 characters, model, refs, settings); then PUT
  the file, then the timeline strip (144x256 frames, 10 a row) to the "pictures" address. Build the list from the edit
  list frame-exact (patch shots by clip time). td_edit and the package are not offered by the AICC endpoint.

## 11. Model and effort per stage (editor, 9 Dec 2026)
Claude Fable 5.2 is the most capable model and costs twice Opus 5.5 (8 / 40 USD per million input / output tokens
against 4 / 20; cached input 0.20 on both). Use it where judgement decides the ad, cheaper models for routine work.
| Work | Model | Effort |
|---|---|---|
| Planning an ad: script pass, hook, blocking, setups, the pilot prompt | Fable 5.2 | high |
| Diagnosing a failed take, the craft review of a rough cut, reworking this skill | Fable 5.2 | high; xhigh only for a hard case |
| Prompts for later batches after an approved pilot | Opus 5.5 or Fable 5.2 | medium to high |
| Running scripts, ffmpeg, word swaps, checks, downloads | Sonnet 5.5 or Opus 5.5 | low to medium |
| Heavy reading: reference video breakdowns, transcripts, many frames | a subagent on Haiku 5.5 or Sonnet 5.5 | low |
- On Fable 5.2 start at high: gains above it are uneven; max almost never pays.
- Decide the chat's model at its start and keep it: caches and thinking are tied to the model, so a switch mid-chat
  re-reads the whole context at full price. A different model is used through a subagent (model haiku, sonnet, opus
  or fable), which returns only its findings.
- Fable works best from a goal and a definition of done ("stage 6: pilot S01, done when preflight is clean and the
  price is shown"), then a long turn without interruptions; corrections are sent together, not one by one.
- Fast mode doubles Fable's price (16 / 80 USD): only when waiting matters.
