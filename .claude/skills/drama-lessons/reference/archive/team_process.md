# Team process from the AI CC meeting (4 Dec 2026)

Source: the editor's notes from the AI CC meeting of 4 Dec 2026, interpreted for drama ads. Standing steps 16 to 18
in SKILL.md point here. Untested techniques are recorded with `$L add` after the first ad that uses them.

## 1. References: one 4K 16:9 master per location, close views cut from it (step 16)
Meeting: "4K reference images 16:9, make close-ups from them."
- Make the location still as one 16:9 master at 4K (`"size": "3840x2160"` in the Seedream body; price it first; if
  the router or the model refuses the size, use the largest it accepts and record it as a lesson). It shows the whole
  room, so every camera setup can be cut from the same picture and the room stays the same in every view.
- Cut a 9:16 reference for each setup with `scripts/ref_crops.py blocking/<Lxx>_setups.json
  locations/<Lxx>_master.png` (crop centre and height per setup in the setups file). A crop under 900 px tall (below the 480p video's own height) is too
  soft: make that close view as a Seedream edit of the crop ("Edit the reference image: the same room, a closer view
  of ..., nothing else changes", L53).
- In a clip, pass the crop of the setup that opens the clip as the location reference (the team's single location
  image), and the crops of the clip's other setups after it when the background behind a close shot matters, each
  named in REFERENCES ("@image4 is the background behind Maria in SETUP B"). After the first approved clip, the frame
  from that clip still wins for the same day (L42).
- At most 10 reference images per job (router_generation.md): sheets, location crops, product, props. preflight counts.

## 2. A reference image for everything you describe (step 16)
Meeting: "reference images of exactly what I want, with the description."
- Every element the story depends on gets a picture, not only words: a KEY PROP (the wedding invitation, the "8"
  balloons, the bin bag of designer clothes), a special outfit (L69 outfit variant), a door or detail that must match
  (L51), the product (team rule). Make it with Seedream (about $0.04, price first) or take it from Drive, keep it in
  `refs/`, and name it in the prompt: "@image5 is exactly the wedding invitation she holds: cream envelope, opened,
  card inside, no readable text". Words alone drift; the picture locks shape, colour and size.
- No readable text on any made reference (product_and_policy section 4); products stay exactly as the team image.

## 3. Reference videos: watch the details, then make ours better (remix and any brief with a reference)
Meeting: "review reference videos to understand how it should look, the details"; "deep dive and think about
improvements over the reference for the concrete case".
- Before planning, go through the reference in detail (drama-ad R1 contact sheets, plus single frames at the first
  second, every reveal and the product moment) and write `ref/details.md`: framing per scene, light source and time
  of day, wardrobe and props, how the conflict is shown, pacing and where cuts land. Do the frame-by-frame review in a
  subagent so only the findings enter the chat (section 7).
- Then write `ref/improve.md`: three to five concrete improvements for our script, checked against
  `hook_playbook.md` and `directing_craft.md` (a closer first frame, the conflict in the first second, the main
  character from frame one, the product with gaze, fewer static stretches, a cleaner colour arc). The remix rules stay:
  our own version, never a copy of shots, people or brand (decision log, L41).

## 4. Long conversations: plan more camera angles (step 17)
Meeting: "in long conversations, sensibly split into different camera angles."
- A location with a long dialogue (about 40 s or more) gets at least four setups beyond inserts: the master, one
  close setup per speaker, and at least one more (a CU for the peak line, a second two-shot from the other side of the
  room on the same side of the line, an over-the-shoulder reverse, a reaction insert). Tighten as tension rises (MS,
  then MCU, then CU on the turn) and go back to the master to reset geography after a turn.
- A clip of 20 s or more uses at least three setups; B, C, B, C only is ping-pong. shot_spec and preflight warn.

## 5. Continuity across clips (step 17)
Meeting: "we must watch continuity."
- After every batch run `scripts/continuity_pair.py` from the ad folder: for each pair of consecutive clips of a
  location it puts the last frame of the first next to the first frame of the second (`tmp/continuity_<Lxx>.png`).
  Compare outfit, hair, props and fill levels, who sits or stands where, light direction and screen sides, and fill
  the continuity sheet (blocking section 7). Fix with a cut or an insert first, a regeneration last.

## 6. Editing for engagement, music at the end (step 18)
Meeting: "you may cut the video yourself for more engagement"; "add music at the end: the clips are assembled without
music, Claude fits the music to what happens in the video; commercial licence music."
- Engagement cut, allowed without asking (picture and edit only, never script words, L1): trim silences before
  first words (L74), tighten gaps between lines that are not dramatic pauses, drop held tails that drag, cut on words,
  start a shot on a later and closer moment, reorder shots within a scene where the story still reads, cold open
  (step 8). Never speed up speech. Say in one line what was cut and why.
- Music is the last layer: the rough cuts and the final are assembled without music; after the picture is locked,
  Claude writes `music_cues.json` from the edit (a sting or lift under the hook, a low tense bed under the problem, a
  lift at the turn, warm under the result, up under the CTA) and lays one track under the whole ad with
  `scripts/music_mix.py out/<cut>.mp4 <music file> out/<cut>_music.mp4 music_cues.json`. It ducks the music under
  the voices, applies the cues, and sets -16 LUFS with a true peak at or below -1 dBTP.
- Only music with a commercial licence for paid ads, from the source the team approved; never YouTube, TikTok sounds
  or unlicensed tracks. Write the source, track and licence into `report.md`.
- **No source is approved yet** (editor, 4 Dec 2026: the options are researched after the first two ads: Meta Sound
  Collection, a business licence such as Epidemic Sound Business or Artlist Max Business, ElevenLabs Music only with
  written confirmation that the plan covers ads, open models such as ACE-Step). Until a source is approved, deliver
  without music, prepare `music_cues.json` anyway, and say in the report that the music step waits for the source.

## 7. Context budget: keep the chat light (meeting: "how do we optimise context overload")
- Read lessons as one-line rules: `$L show` once at stage 0, `$L show <stage>` before each stage; open `lessons.md`
  only for the why or evidence of one lesson.
- Open each reference file at its stage only (the table in SKILL.md "What to read when"), not all at stage 0.
- Let the scripts carry the checks (preflight, shot_spec, voice_check, subs_11_check, continuity_pair): read their
  WARN lines, not their full output; write long outputs (transcripts, frame lists) to files and grep them.
- Heavy looking and reading (reference video breakdowns, many frames, long transcripts) goes to a subagent that returns
  only the findings.
- One chat per ad (L24). When a chat gets long, finish the stage, make sure progress.json and the report notes are
  current, and continue in a new chat with the same project name: drama-ad resumes from progress.json.

## 8. Tools that changed
- The extend clip and edit clip modes are no longer available: plan every clip complete within its 30 s, and fix
  in the edit or with a regeneration.

## 9. Sets built in Blender (meeting: "Blender"; tool ready 4 Dec 2026, not yet used on a real ad)
Blender 5.3 is installed in /Applications. `scripts/blender_set.py` builds a location as a simple 3D set and renders
every camera setup in about 5 s, without opening a Blender window.
- What it gives us: one room in true 3D, so walls, doors, windows, furniture, prop counts, light direction and the line
  of action are identical from every angle; cameras placed with the size, lens and angle of each setup (36 mm sensor
  on the frame's long side, the same as shot_spec.py); and checks no prompt can make: faces outside the frame, the
  speaker outside 4:5, a face blocked by furniture, the light behind a person (face in shadow), a person crossing to
  the other screen side, a single whose gaze runs the wrong way, a camera that had to move or change lens because the
  room is too small or because an over-the-shoulder shot needs the camera behind the listener.
- Input: the location's setups file plus "room", "style", "furniture" and "positions" (format in the header of
  `scripts/blender_set.py`; a full example in `reference/set_example.json`). Take the room and furniture from the
  floor plan of the blocking file; people's positions and where they face from the blocking plan.
- Run from the ad folder: `python3 "<this skill's folder>/scripts/blender_set.py" blocking/<Lxx>_setups.json`
  (`--quick` renders at half size while the blocking is still changing). Fix every WARN by moving people, furniture or
  the setups and run again; open `blocking/<Lxx>_set.blend` in Blender when the editor wants to move things by hand,
  then copy the new positions into the setups file (or give a setup "cam" and "aim").
- Outputs: `blocking/<Lxx>_view_<setup>.png` with grey mannequins (to check the blocking and show the editor),
  `locations/<Lxx>_blockout_<setup>.png` and `locations/<Lxx>_blockout_master.png` without people, and
  `tmp/<Lxx>_photoreal_prompts.json`: one Seedream edit prompt per render that names every shape in its place.
- Photoreal pass: each empty render goes to Seedream as the first image with its prompt (price first, about $0.04
  each; 9:16 renders at 1440x2560, the master at 3840x2160 if accepted). The photoreal images become the master and
  the setup references of section 1. For the setup images, pass the photoreal master as a second image ("the same room
  as @image2") so the materials match. Never pass a grey render to Seedance: it copies the 3D look.
- What the first tests taught (record the real results with `$L add` after the first ad):
  - Two people side by side or face to face across a table do not fit a 9:16 wide shot from the side (the frame is
    1.8 m wide at 3.2 m tall). Stage conversations on a diagonal towards the camera, one nearer and one further back.
  - Over the shoulder at a normal conversation distance (1.5 to 2 m) puts the camera behind the listener, 2.2 to
    2.7 m from the speaker: an MCU then needs about 120 to 150 mm (shot_spec warns when "positions" are given).
  - A person with the window behind them is backlit from the camera side: plan who faces the window.
- Assets only with a clear licence: Poly Haven (CC0 models, textures, HDRIs), Blender's own primitives; check the
  licence of anything from BlenderKit or Sketchfab before use, and never a branded object.
