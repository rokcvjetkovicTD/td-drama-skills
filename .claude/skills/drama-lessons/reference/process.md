# Process: figures, sources, references, Blender sets, reference videos, coverage, edit, tool fixes

Built on 7 Dec 2026 from the AI CC meeting of 4 Dec 2026 and the cost, source and tool lessons of our first ads
(original: `archive/team_process.md`). Open only the section a step names. Tool notes live in tools.md.

## 1. Planning figures
- Clips: the video model's billed price per second (models.md 2 and 3). Estimate = spoken minutes x 60 x that price,
  plus 10 to 15 percent for tails and lead-ins, before regenerations.
- Seedream 5.5, as billed on 82 stills (C20_NEIGHBOUR_EN, December 2026): 0.035 USD (7.39 credits) up to about 4.2
  megapixels (1440x2560, 2560x1440, 2048x2048), 0.079 USD (16.67 credits) at 8.3 megapixels (3840x2160, 2880x2880), plus
  0.008 USD (1.69 credits) for each reference image. `cc_comfy.py estimate` counts both to the credit: quote its figure
  (R35). `router.py estimate` shows 0.04 for every still. (L228, L230)
- A 1k still (720x1280) is cheaper: one with one reference was billed 5.91 credits (0.028 USD), so about 4.2 credits
  for the image plus 1.69 for the reference; a 2k still (1440x2560) with two references was billed 10.76 credits, as
  the line above says (C20_DANCE_EN, 2026-12-24, both through the house comfy.py).
- ElevenLabs: quote from the price list (eleven_v3 takes 0.5 credit per character, tags included; voice isolation
  1,000 credits per minute; a sound effect with a set duration 40 credits per second). The workspace counter is shared
  by the team and moves some minutes after a call: read it before and a few minutes after a batch and report the
  difference as an upper bound; never turn one reading into a new price (L427, L397).
- German drama scripts: about 130 spoken words per minute (1,272 words in lines.json is about 9 to 10 min). That is the speech
  alone. A whole ad made with HappyWan runs longer: C20_OMA_DE (79 lines, 1,199 words, 68 clips, 2026-12-29) was 823 s as joined clips
  (87 words per minute) and 691 s after the engagement cut (104 words per minute) against 553 s planned at 130. Pauses of 0.6 s or more
  were 398 s of the joined clips; 109 trims at shot changes took 132 s, and 95 of the 218 pauses lay inside one shot, where only a
  punch-in could cut them. Plan the runtime at about 105 words per minute and tell the editor the length of the joined clips as soon as
  the last one is made.
- A whole ad as it came out (C20_GIFTTAG_EN, 953 words, 8:59, 228 shots, photoreal, HappyWan 480p, 2026-12-29): 61.18 USD = 70 stills
  3.65, 78 clips 56.25, music 1.28. 43.65 of it stand in the film; 12.60 went into 15 clips that do not: 7.20 because the final after look
  stood at six weeks and was seen only when nine kitchen clips were made (L547: map the time markers at stage 1), 1.85 lip-sync, 1.05
  one word that skipped in the take (L591), 1.00 the first pilot's voices, 1.20 voice tests, 0.30 a patch. The weeks, the door, the call
  and the ending (2:15 of film) cost 7.40 on the lean path: stills with a free camera move, silent clips under the narrator.

## 2. Sources and downloads
- Look in td_task first (seen 2026-12-22, C20_OMA_DE, a cloud session): `reference.download` fetches the reference
  video through Command Center with plain curl (an Atria reference of 51 MB), `products` gives every product image
  under its element name (PNG with a transparent background), `fileNames` the task's file name per intro (written to
  project.json "final_name" and shown to the editor instead of asking for it) and `comfy.happywan.guide` the
  HappyWan guide. The links last 24 hours: call td_task again for new ones. The lines below are for what td_task
  does not carry.
- An earlier ad of ours whose body, people, places or voices are reused (seen 2026-12-24, C20_DANCE_EN: new intros
  for the live UK2.5 S2; L543): on the shared drive its script folder holds `Export/<market>/` with the final and
  `Media/` with `AICC/Reference` (every reference image and voice sample, `ref_<hash>.png` or `.wav`), `IMG`
  (Seedream stills) and `Video/<part>` (raw clips with their own sound), each generation with a `.json` beside it
  (prompt, model, refs, parameters). Walk up from the final's folder and list by `parentId`; a title search
  returns unrelated files. The prompts name the files ("SARAH = Image 1", "Audio 1 is only a sample of SARAH's
  voice"): build the table of who and what is which file from them and check it on one contact sheet before stage
  1. A subagent downloads them with the Drive connector, comparing byte sizes; it refuses a file over 10 MB (7 of
  21 raw clips), so ask the editor for such a clip only when a frame or a voice from it is needed.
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
- With a Blender set the place is bought as one or two wide photoreal stills, and every setup's background is a free crop
  of them, so the houses, the tree and the furniture are the same in every shot (R23, L533, L567; C20_NEIGHBOUR_EN L04: 21
  setups from two wides and one group photo in place of eight stills). In a room the wide is the 16:9 master (3840x2160);
  outdoors, or where the scene looks in two directions, name one wide per direction under "masters" in the setups file
  and blender_set.py renders their empty views. After the photoreal versions, `scripts/ref_crops.py
  blocking/<Lxx>_setups.json` lays the set's edges as each setup's camera sees them over the wide and cuts the 9:16
  background at that place and size (tools.md, ref_crops.py). A setup gets its own paid still, made from its Blender view at
  its own lens, only where the script warns that the wides show the place from another side or too small, or where the
  shot needs what they do not hold (a group photo, an open door). scene_check.py pre shows each view beside its
  background.
- Never buy the still of a close setup from its blockout (85 to 135 mm, mostly one flat wall, a doorway or the side of a
  van): there is nothing in it for Seedream to keep, so it returns the look image as a wide view. The plate is a crop of a
  wide around what stands behind the person, scaled up two times and softened (gblur about 2.5) for the 85 mm look, or
  the last frame of the clip before at that place (L474, L533).
- The same place at another hour or season (a party night, the barbecue, the morning after) is the approved master with
  one Seedream edit ("Keep everything exactly the same. Change ONE thing only: the light ...", then the props the same
  way): a new generation from the blockout changes doors, windows and fixtures, also with the master as its second image.
  Another direction of the same room is a crop of the 4K master first; buy a new view only for a wall the master does not
  show, name every fixture of that wall by its place, and compare it with the master object by object before a clip uses
  it (L100, L567).
- An edit gets ONE picture, the one to edit (C20_DUBAI_DE, 2026-12-29, 0.05 USD lost): 'Edit the first image ... the dress
  of the woman in the second image, the window of the second image', with a close-up and the dinner frame attached, came
  back as the dinner frame made again, wide, with both people (correlation 0.56 with the second picture, -0.20 with the
  first). What the second picture would have given is written in words; and what can be changed in the reference itself is
  changed there first, free (a dress colour: a hue shift of its pixels below the chin), so the edit changes one or two
  things and 'Keep everything exactly the same' can open it.
- A still without people describes only the space and the camera height: "where neighbours could stand for a photo" or
  "as seen by a man at the top of a ladder" put the people and the ladder in, although the prompt said it is empty (L419).
- A close single's start frame comes from that person's sheet and at most the plate behind them, never from the wide
  master (start text). Passing the master plus words for close setups (L105) is retired.
- An empty grey view means the model invents the background: every setup's still has the set built behind the person
  (R23). A later state always wins: no reference shows a prop, a garment or a place in an older state (L444, L446).
- Rooms under about 3 x 3 m and exteriors fail as 16:9 masters: make those views as 9:16 setup images (L103).
- Fallback without a Blender set: `scripts/ref_crops.py blocking/<Lxx>_setups.json locations/<Lxx>_master.png` cuts
  9:16 references by shot size; a crop under 900 px tall is too soft, so make that view as an edit of the crop.
- Name each passed reference in REFERENCES ("@image4 is the background behind Maria in SETUP B").
- A later clip at the same place passes the end of the clip before it in story order: its last frame, plus a frame
  of each person's latest approved angle (R23, L365); preflight asks for it. Another day with other outfits: the
  people-free still (L55).
- Seedream 5.5 accepts at most 10 input images, each under 10 MB, and caps an image at 8,294,400 pixels: 3840x2160 is
  its largest 16:9 size, 2400x3200 its largest 3:4. A 4K PNG can pass 10 MB: send JPEG copies
  (`ffmpeg -v error -y -i refs/<Name>.png -q:v 2 tmp/refs_jpg/<Name>.jpg`), never change the PNG master (a
  colleague's skill, Dec 2026).
- A `reference_audio` shorter than the model's minimum is refused (models.md 2 and 3): give a short insert its line
  with a lead-in and tail.
- The wide setup gets its own 9:16 reference that already holds every element the people stand at or lean on (a
  staircase, a banister, a whole worktop, the counter with its products); write "both feet on the floor" (why:
  models.md 3, L120).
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
- Every object answers who put it there and why now: story props are in their story state, nothing decorative the
  brief does not need, no light source the brief does not name (craft.md 4); furniture and props are used as real
  people use them, never placed symbolically to illustrate a line (R11).
- Logic in every still (R12; the LOGIC line in every still prompt): doors fully closed or clearly open, light only
  from a visible source, every object in one clear state. One house shares walls, floors, woodwork and doors (pass
  another room's still: "same house, a new view"); plain ceilings, no photos with strangers' faces, outside things only
  where they can be seen. Zoom on doors, lamps, edges, text and bent wall surfaces before approving.
- Run from the ad folder: `python3 "<this skill's folder>/scripts/blender_set.py" blocking/<Lxx>_setups.json`
  (`--quick` while blocking). Fix every WARN. When the editor moves things in `blocking/<Lxx>_set.blend`, copy the
  positions back (or give a setup "cam" and "aim"). While staging, `--quick --no-master --views --only <setups>`
  redraws only what changed (about 2 s a setup); one full run at the end.
- A whole scene lives in one setups file: a setup of a later moment brings its own "positions" (null = not here), and
  "colors" gives each mannequin the colour of its clothes, so no set piece moves between two staging files.
- **Realistic scene before a demanding staging (R9; editor 2026-12-31, free).** Demanding = people sit, lie, drive, embrace, hand something over
  or use furniture, stairs, a car, a bed, a table, three or more people. Boxes with a ball on top cannot show it: the car of C20_JACKET_EN passed on
  boxes, and the stills then sat both women in front of the front seats, facing backwards, with the front of the car on another side in every shot.
  1. Setups file: "bodies" (real_people.py: sex, age, height, weight, hair, clothes, pose with the hands and what they hold) and "pieces" (a Python
     file with the set pieces in real shape and measures; `scripts/set_pieces_car.py` is a finished right-hand-drive car: copy it into the ad's blocking folder).
  2. Render every setup and one extra view from the opposite side. Check in each: which way the seats and the bodies face, who sits on which side
     (UK: the driver on the right), hips in the seat, hands on the thing, both looks meet, every camera on the same side of the line between the people,
     the same thing (wheel, window, door) on the same screen side in every shot. A `WARN body ... out of reach` means the prop or the seat is wrong.
     Name the thing that tells where the front is in "landmarks" (a car: the steering wheel): the table prints how much of it is in every frame and on
     which side. It is whole where its user is on screen (a driver has the wheel and a hand on it) and absent elsewhere, never a stump. Every camera
     stands where a crew could put it, never inside the dashboard, the windscreen or the wheel: from there the image model invents bars and floating
     parts. In a car the cameras stand between the front seats, near the back seat: the dashboard, the wheel and the windscreen are then in the picture.
     No belt, cup or bag may come and go between the shots: write what is worn and held once for the whole place.
  3. The editor sees these views before the price of the stills.
  4. Each still is made from its own view: the view is @image1 ("keep the camera, the seats, both bodies' position, pose and the direction they face"),
     then the sheets and the photoreal look of the place. The grey view goes to the image model only, never to the video model (R10).
  5. Lay every still beside its view before the clip's price: a turned seat, body or side is a new still, never a clip.
- **Moving storyboard (free, before any paid still or clip):** `scripts/previs.py blocking/<Lxx>_previs.json` plays every
  shot at its planned length from its own camera, with the walks, the hand-overs and the recorded lines; its table gives
  the median shot length and WARN lines. `scripts/set_map.py blocking/<Lxx>_setups.json blocking/<Lxx>_previs.json`
  draws the top-down map with the cameras and the walks. The editor gets both with the plan; the shot lengths and line
  times go from there into plan.json (C20 L04).
- A different staging of a location for one beat (a reveal played as one take) gets its own copy with its own id:
  blocking/L01w_setups.json with "location": "L01w". Every output is named after "location", so a copy that kept
  "L01" overwrote L01's .blend, cameras, views and photoreal prompts (C20_NEIGHBOUR_EN, 2026-12-21); blender_set.py
  now refuses a file whose name and location differ.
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
- Exteriors are Blender sets too (editor 2026-12-17): lay out the whole place (both sides of a street, the vehicle,
  the ladder) in blender_set.py with interior false and open walls, give every setup cam and aim by hand, keep the
  cameras of a conversation on one side of the line, draw a top-down map with the cameras for the editor, then make
  each shot's 9:16 photoreal still with the empty blockout as image 1 and the approved location stills as the look,
  and pass that still as the place of its shot (L439).
- Camera placing in blender_set.py, three facts (C20_OMA_DE, 15 staging files, 2026-12-23): a 'depth' setup puts the
  camera in front of the first name in "frames", so list the person nearest the camera first (with the far person
  first it landed behind them at the far wall: 'the camera crossed the line', faces blocked by the wall cabinets); a
  wide of three or four people gets "cam" and "aim" by hand; a single is shot from its partner's side, so the plate
  behind a person is the side wall behind them, not the far wall, and the 16:9 master shows a side wall only as a
  sliver: plan one view for every side wall that stands behind a face.
- A place still shows no prop that comes into the clip from its own reference image (the product bag, the silver
  cup, a phone): copy the staging file as `<id>x` without those furniture items and with only the setups whose view
  is needed, and render it with --no-master; the still is made from that blockout (C20_OMA_DE: L04x, L05x).
- A later state of the set (the story props moved, a new prop on the table) gets its own empty blockout of the setup
  without touching the set file: `blender -b blocking/<Lxx>_set.blend --python-expr "..."` moves the props, adds plain
  boxes for new ones (a dark box for the pouch, a flat disc for a tray), hides the `people` collection, sets 1080x1920
  and renders `SETUP_<k>` to `locations/<Lxx>_blockout_<k>_<clip>.png`; with people shown the same call writes the
  `blocking/` view to compare. Then the still as above, its props named on the blockout's shapes ("the dark box",
  "the round disc") (C20 S20, L524).
- A setup whose Blender view shows only a bare wall or an empty doorway is never sent to Seedream: it invents another
  angle and can add a stranger despite "No people". Put something built behind the person (a cupboard edge, a door frame,
  a shelf), or give the setup no still and describe the soft wall in the clip prompt. A plate prompt never says where a
  person will stand or sit; it describes only the empty background (L475).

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
- The reference sets people types, places and feel; our blocking and editing rules decide the shots. How closely the
  shots follow the reference (the hook shot by shot, or more) is the editor's choice, asked once at stage 0 when the
  brief asks to follow the original, and recorded for the ad (editor 2026-12-17 and 2026-12-18, L379; overrides.md
  O22). Never taken: a frame or a likeness of a reference person, the actors' names, the reference's brand, product,
  logos or text (drama-ad Never).
- Cut every reference place frame so no person is in it before using it as a style input; where people fill every
  shot, describe the place in words.

- An iteration remix (ITER task): take only story beats, pacing and character types from the winner; places, season
  and colour palette come from the brief, so Meta does not see the same ad (L213).
- When the reference is our own finished ad and its body stays (new intros only; C20_DANCE_EN, 2026-12-24, L543): the
  subagent's `ref/details.md` covers the old intro and every body scene the brief names: a shot list with size, camera
  and caption, each place as the camera shows it (doors, where tables and the stage stand), wardrobe per person per
  scene, how the lead moves, the median shot length and how many shots move. The old prompts (section 2) give LAYOUT
  and CHARACTERS word for word. Scan the final for its time cards (large white text in the upper band) so a new card
  matches them, and note where the body breaks its own continuity (there: a dress fitted in most shots and flared in
  one): the new intro follows the sheet. Its pace and camera numbers are the measure when the brief's seconds and our
  look disagree: ask the editor which of the two the intros follow before any prompt.

- Joining a new intro to the unchanged body (C20_DANCE_EN, 2026-12-28; scripts/examples/intro_join_example.py): measure
  on the finished ad, never guess: (1) the body's first frame and the join's device frame by frame (there a white glare:
  mean brightness 72, 86, 124, 160, 193, 227 on the intro's last frames, the body's first six frames carry the fading
  half); (2) the caption style, by rendering one of the body's own captions in candidate fonts and sizes until the
  white pixels' boxes agree to the pixel (there Liberation Sans Bold, the Arial look, size 24, outline 2, bottom line
  at MarginV 250 of 854); (3) the loudness of the body's first minute (-16.6 LUFS), which the intro takes. The body's
  picture and sound are taken from its first frame and sample to the end and never treated; one encode of the whole
  film. Prove it before the editor sees it: the body's sound against the finished ad (correlation 1.0000, level within
  0.05 dB) and three frames (PSNR about 47 dB at CRF 17); the join's glare frames show up in flash_check.py as three
  one-frame shots, as they do in the finished ad.
- The body's size and frame rate are measured as well, and the final takes them (C20_DUBAI_DE, 2026-12-29: a live video of
  1080x1920 at 30 fps, our clips 480x854 at 24). Two measures say how the body was made: (1) the share of its detail above
  the limit of a 480-wide picture (0.8 to 2.1 % of all detail, against 0.4 to 1.7 % for the same frames shrunk to 480 and
  enlarged again: an enlarged 480p picture, and ours enlarged with Lanczos carry 1.5 to 1.6 %); (2) repeated frames where
  something moves (every fifth step under a quarter of the median change: 24 frames a second with every fifth repeated, which
  is what `fps=30` does to our clips). Then the intro is enlarged and conformed the same way and the body stays as it is. A body
  with real detail above 480p, or with 30 real frames a second, is the editor's decision before the export: generation stays
  at 480p.
  That share says nothing about faces: on the cheeks, at the same face size, our close shots held 15 to 25 % less texture
  than the body's own close-ups (three sizes of detail, the body 0.86/1.84/3.25 against ours 0.62/1.43/2.43), and the editor
  saw it ('zakaj prizor deluje tako nerealistično?'). Measure the skin of a close shot against the body's own close-up before
  saying the two will sit together.
- The people of a finished ad whose original references cannot be had (C20_DUBAI_DE: an October ad by other creators, its
  Drive folders hold finals only): look for the original references first (section 2); without them, every new shot of a
  person starts from the ad's own frame of that person at the size the new shot needs, as an edit that names only what
  changes (dress, place, light, a person in front). A sheet drawn from frames, a portrait from the sheet and a still from the
  portrait are three re-drawings: the lead came out older, redder and smoother, and the editor called the scene unreal. Read
  the ad's own close-ups for the light of a close shot (brightness, colour and contrast of the cheeks), not its wide shots.

## 6. Coverage and continuity
- About 40 s of dialogue or more in a location: at least four setups besides inserts (the master, one close setup per
  speaker, and a CU for the peak line or an over-the-shoulder reverse). Tighten as tension rises; go back to the
  master after a turn. A clip of 20 s or more uses three setups or more. shot_spec and preflight warn.
- A dialogue is shot as coverage: one speaker per clip (their lines in scene order, the partner silent or out of frame, a
  few seconds of pure listening), and the edit makes the rhythm with intercut.py (tools.md); two speakers in one clip only
  when both must be seen talking in the same frame (L574).
- State changes are written once in plan.json `"continuity"`: `[{"who": "Maria", "from": "S03", "until": "S05",
  "text": "her glasses are off"}]` (until is optional). preflight warns when a clip in that range does not say it:
  video models forget a dropped pair of glasses or a handed-over bag between clips unless every prompt states it.
- The states at every cut (where each person stands and whom they face, what is in their hands, what they wear down
  to gloves and glasses, the set pieces) are written in plan.json "states" and checked by scene_check.py pre (R23).
  A small figure behind a window or far in the background is a person too: its place, and what it stands on, goes into
  every clip whose picture shows that spot, its first appearance is an arrival on screen, and its wide and its close
  shots show the same place (WARN comes / goes; C20_NEIGHBOUR_EN 6:23: James on a ladder that had just stood empty).
- A clip that continues a conversation opens exactly on the last frame of the clip before it: nobody walks in again,
  and a push-in moves only the camera (editor 2026-12-18, L468).
- A change of place that runs on in time shows everybody leaving: in the last shot of the old place each person who will
  already stand at the new one goes there with a reason of their own (Sarah carries a box from the van into her house
  while Emma crosses the road), and the first shot of the new place lets them come out to meet the one who arrives;
  without it the cut reads as a jump. plan.json "states" holds each person's place on both sides of the change;
  scene_check.py pre warns (WARN place) (L553).
- Movable props are planned in plan.json "props" before any generation: where each one is, who holds it, and the one
  action on screen that moves it; between cuts nothing appears, disappears or moves without that action (editor
  2026-12-18, L467).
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
    of the change (why: models.md 3, L256).
  - A lean in one shot continues in the next: she stays close and straightens up only on screen, before a wider shot
    shows them apart (L257).
  - A change of state is a natural human action that causes it (he turns the loose ring and slides it off over the
    knuckle, then looks at it), never an object moving by itself (L264).
  - A door that a clip opens or holds ajar is written with its hinge side and the side its leaf lies on, as the camera sees
    it ("hinged at its right edge, the leaf at the right of the gap, opening towards the camera"), in every clip that
    shows it, and a clip that continues its state is generated after the clip that set it, with that clip's last frame
    attached: from the location still alone HappyWan put the leaf on the other side of the opening (L629).
  - A removed prop is gone from every shot of the location, first of all the arrival wide: one frame per shot of all
    the location's clips before saying it is gone. Where a person walks behind it, two cleaned stills crossfaded over
    the walk (bag_fix2.py); an inpaint fill leaves a smudge (L267).
  - A prop that came back after its state changed is not painted out (the editor sees the smear): regenerate the
    clip, priced and asked, and pass references that show only the new state (R23, L444).

- A line that points at something ("this one", "for that") needs a referent on screen; the speaker's own look often
  gives it. Move an action (a hand-over) in front of its line only when it is motivated at that moment: a gift handed
  over on arrival, before any greeting, reads as a cut with no sense (L283).
- A later clip that shows a spot already on screen (where she fell, where they sat) takes that spot from a frame of
  the approved clip only ("the shot opens exactly on @imageN", "the frame shows this wall only"), keeps the location
  master and the whole-room description out of that clip, and names what is directly behind the people. A continuous
  action that fits one clip is made as one clip, with no seam (L296).

## 7. Engagement cut and music
- Engagement cut without asking, picture and edit only: trim silences before first words (the video model often
  starts a line late, models.md 2 and 3), tighten gaps that are not dramatic pauses, drop dragging tails, cut on
  words, start shots on a closer moment, reorder shots inside a scene. Never script words, never faster speech. Say in one line what was cut.
  The target is the benchmark's rhythm (R49, reference/benchmark.md): at a change of speaker the cut sits 0.05 to 0.3 s
  after the last word and the next line starts 0.1 to 0.4 s after the cut (overrides.md O25); the median shot of each
  section as R49 gives it, measured with arc_sheet.py --sections.
- Music source: proposed and asked for every ad before picture lock; ElevenLabs is no default any more (editor
  2026-12-30, L701). Where the editor agrees to ElevenLabs Music (the source since 2026-12-14, R31), the full music is made
  after picture lock and a short sketch under the pilot (L323), each priced and asked before generating (recipe below, L208). Any other source (Meta Sound Collection, a business licence such as Epidemic Sound
  Business or Artlist Max Business, ACE-Step) only with the editor's yes. Never YouTube, TikTok sounds or unlicensed
  tracks.
- Write `music_cues.json` after picture lock either way (a lift under the hook, a low bed under the problem, warm
  under the result, up under the last shot). Mix with `scripts/music_mix.py out/<cut>.mp4 <music>
  out/<cut>_music.mp4 music_cues.json` or scripts/examples/music_sections_example.py (below); source and licence in report.md.

- Pace pass when the drama drags (L201): on a finished rough cut pace_edl.py (its edit list; tools.md, Pace pass), on
  single clips pace_scan.py, which lists pauses, leads, tails and long stills; sort each pause by its
  frames: dead air (cut to 0.3 to 0.8 s), tension (keep the face after a hit, the breath before a decision, and the
  2 to 5 s wordless beat of a turn with its music lift, R49), scene end (1.2 to 1.8 s). Build from the un-subtitled tmp/<clip>_TV.mp4 as kept frame ranges (scripts/examples/pace_example.py), then burn the
  subtitles again inside 1:1. Cuts sit on shot changes; a pause inside a shot is cut with a punch-in 12 to 15 percent
  tighter (warpAffine about the face, at most 115 percent at 480p). No fade between following ranges, 100 ms where a
  cut edge is loud; qa_gate every paced clip. A voice is never sped up or slowed down, voice-over included (R30,
  start text).
- Sound design goes through assemble_sync.py (L192): spots at the MOMENT minus the sound's own peak, beds looped and
  ducked under voices, rooms for tones. ElevenLabs booms and drones sit under 150 Hz, which a phone does not play:
  add harmonics in 170 to 1400 Hz (scripts/examples/sfx_prep_example.py) until 150 to 400 Hz carries about a quarter of the energy.
  Afterwards: transcript unchanged at every accent, speech level unchanged, no digital silence in any shot.
- The sound of a wordless action (a gift unwrapped, paper torn, a pack opened, a pour, a door): the clip's own
  HappyWan sound comes first. Voice isolation takes it out of the voice track, so that segment is laid back from the
  RAW clip (mapped through the edit's cut frames, 10 ms in, 0.25 s out, at the foreground level, lag 0 ms against the
  raw envelope). Before any effect, check clip by clip which actions really lost their sound: loud ones (a bench
  crack, a clap, a cup set down) often survive the isolation; soft ones (a door, slippers, a blanket) and everything
  finished as picture plus dry voice-over do not. Order of sources: the raw clip, then drama-ad's assets/sfx_library
  when the location type matches; el_sfx.py (ElevenLabs) only on the editor's yes for that sound (L701). Each hit is laid by its own loud part (an ElevenLabs effect can lead
  in for 0.2 to 0.9 s) on the picture's own moment, found on a sheet of every frame with burned-in times, and judged
  inside the full cut. Never a whole effects pass on clips the editor has not named (L368).
- What a person does with the voice beside the words (a sob, a gasp, a sigh, a laugh, the breath before a line) HappyWan
  made together with the face, so it goes into the cut with the picture (editor, L653): a shot without words gets "breath"
  in intercut.py's list, never only "voice": null (WARN person names each one that is left out; breaths.py on older lists).
  Another person's words over it are no reason to leave it out: move the shot by some frames until the sound falls into the
  pause, the scene keeps its length. Before a scene goes to the editor each of these lines is laid or has a reason he accepts.
- An indoor-sounding voice outdoors: keep the speaker's voice and shorten its room tail (dereverb per frequency, EQ
  towards her good outdoor line, level matched); never swap in the dry take (L193).
- A colour change of a liquid or object keeps the generated pixels and shifts only their shade (a tint under a soft
  key, coffee_shade.py); never a flat colour in a masked shape (L199).
- Music, when the editor chooses ElevenLabs Music (L208): lock the picture first; POST /v1/music, model music_v2_5,
  a composition_plan with one track per act and each chunk as long as its scenes (negative styles: vocals, drums);
  /v1/music/plan is free and tests access; one track up to 600 s, up to 30 chunks of 3 to 120 s each (the API's own
  openapi.json, 2026-12-28); 0.15 USD per minute, asked before. The approved model for one act
  (C20_GIFTTAG_EN kitchen-to-mirror v3a, editor 2026-12-21: 'Verzija A'): scripts/examples/mk_music_act_example.py (one
  warm theme, felt piano over a string pad, one major key, no drums, pulses or drones) and
  scripts/examples/mix_act_stereo_example.py (stereo, the base 18 dB under the voice, ducked at most 2.5 dB, swells of 3
  to 8 dB in the gaps, a wordless montage lifted 12 dB, the 15 dB floor per second, one fixed gain). The older
  scripts/examples/music_sections_example.py ducks 8 dB, against the benchmark. For a whole film whose voices, own
  sounds and rooms are already approved, copy scripts/examples/mix_film_music_example.py (the approved sound stays as
  it is, from its lossless layers; only the music comes in). Check each track for words and its key:
  chroma of the harmonic part per 5 s, the third tells minor from major. music_v2_5 ignored a named minor key once and gave D
  major for an ordered G major, so tell the editor the key you got and promise no key change before both tracks are measured
  (L511). One track is the bed of one act (R31, reference/benchmark.md): it runs without a gap, also through
  the act's dips, and the next act's cue or key starts at the turn, in the black of its dip (R48).
- ElevenLabs Music ends every track with its own fade over the last 6 to 8 s and can start the next one quietly:
  measure each track's loudness in 5 s steps before the mix; where a fade or a quiet start falls on a moment that
  needs music, start the next track earlier (crossfade) or give the last chunk 8 s more with "no ending, no fade-out"
  in its styles; then measure the music against the dialogue per cue (Levels below) and adjust music_cues.json (L288).
- A finished track is fitted to the picture by cutting it, before any new order: it is a chain of phrases of equal
  length (16 beats, 13.8 s on C20_NEIGHBOUR_EN), so whole phrases go out or come twice, and up to 2 percent of stretch
  puts two named chords exactly where the film needs them. scripts/music_fit.py prints the beats with their chords and
  makes the cut (tools.md, Music fitted to the picture). Aim the first chord at the title, the bloom of the theme at the
  cut to the new face, the strongest chord at the touch of the kiss, the last chord 0.1 s after the last word (L655).
- Every time jump (R48) gets a small caption in the edit ("WOCHE 3": a dark pill, white letter-spaced Inter SemiBold,
  about 1.9 s with 0.25 s fades, at about 23 percent height inside 1:1, or below the face at about 50 percent when the
  face sits high); without it the after face reads as a new actor (L282). It appears on the first frame after the
  jump's transition, and in a montage of days each day's card stays for the whole day. The style stays ours, also
  against the benchmark's bold cards (L504).
- An approved rough cut is frozen: keep its clips, edit list and file, and build every new scene onto its end in the
  same sound chain. When a new rule or start text would change the sound of approved clips, show one approved clip old
  and new side by side and let the editor choose; a yes to a paid step is not a yes to replacing approved sound (L376).

### Voice chain (R45)
- One chain per ad, and every ad starts on "restore" (editor, 2026-12-28, 'Potrdi glas B', after an A/B in the cut): the
  clip's own generated voice (HappyWan re-performs the take; the take is the guide and is never laid over the mouths),
  brought back to studio quality from the clip's RAW sound by scripts/voice_restore.py. An open restoration model takes out
  the coding, the room and the noise; then the tone is matched to the guide take, a voice darker than every approved one is
  lifted to them (the highs of a dark take are never copied: Olivia in L05f), and the phrases are evened in the pauses,
  without a compressor. Words, timing and lips stay. Free, about 1 s of work per second of sound; no ElevenLabs isolation.
- The chain "raw" (editor 2026-12-30, C20_JACKET_EN, on the pilot sent both ways: 'Surova različica iz Wana je zelo dobra,
  bravo! Nadaljujemo v tej smeri.'): the clip keeps the sound HappyWan made, voice, room and events together, with one gain
  and no limiter (raw_sound.py; finish_wan.sh runs it from plan.json "voice_chain": "raw"). No restoration, no bed, no
  own-sound layer; voice_score.py's WARN stays, with the editor's ear as its reason. Send every pilot both ways, the
  finished clip and the raw one. Open on this chain: the rooms of two clips are not one room, so every join of a
  sequence is read for a jump before the editor hears it, and the restored version of any clip is one free run away.
- Only the editor's ear changes the chain, for one ad, on the pilot's listening file (L611): the same lines on "restore",
  "clean" (voice isolation, then scripts/clean_voice.py: a noise model, the tone of the clip's own studio take, light
  levelling) and "tv" (isolation, then the team's TV dialogue treatment), written in plan.json "voice_chain". On 2026-12-28
  it took "restore" on C20_GIFTTAG_EN and C20_NEIGHBOUR_EN ('Glasovi B', over clean) and "clean" on C20_OMA_DE (over tv and
  restore; on 2026-12-29, 47 clips later, the editor called that ad's voices unacceptable, 'ni dovolj čist, realističen,
  posnet od daleč', and it went to "restore" with cleaned beds: PQ 7.56 -> 7.85, 43 of 47 better, the takes 7.76). The
  same on C20_DANCE_EN, an ad without ElevenLabs: "clean" from the voice stem on 2026-12-28 ('Zvok B'), and on 2026-12-29,
  after a new scene, 'zakaj so nekateri glasovi tako muffled?' and 'Glas B za ves oglas' for "restore" (PQ 6.2 to 7.9 ->
  7.4 to 8.2). Twice now "clean" was taken on a pilot and refused once a whole scene was heard: on a pilot, play the two
  chains on the scene's quietest lines too, not only on its first clip. Older ads carry "tv" or "close" (isolation, then scripts/close_mic.py, 2026-12-17). Never two of them on a voice.
- Hiss between the words has three doors, and all three stood open when the editor heard "static, as if badly recorded"
  (C20_NEIGHBOUR_EN L04, 2026-12-24): (1) the voice: the isolation left the video model's hiss 27 to 35 dB under the
  speech in 5 of 12 clips and the compressor of close_mic.py lifted it; (2) the clip's own sound: the no_vocals stem
  carries the same hiss, which sinks under the words and swells between them, and the own-sound layer brings it back
  (dehiss.py); (3) the bed: a street recording with energy at 1 to 4 kHz is hiss by itself (low-pass it, do not only turn
  it down). voice_iso.py warns of (1), intercut.py of all three (WARN hiss, per shot). No scene goes out with one.
- "restore" keeps ONLY the person. The breaths and word ends an old compressor had lifted come back to their natural level,
  and a sound of the story that lived in the voice track goes with the noise (C20_NEIGHBOUR_EN S27: the phone's buzz before
  "Sorry. Hello?"; S05: the steps of a man walking off). LOST names it; plan.json "voice_keep" brings it back. A laugh or a
  sob that came back changed keeps its raw sound (finish_wan.sh ... -- --raw a-b). In every chain only the sounds the model
  invented at speech level are muted (-- --mute a-b); the breaths next to a line stay (L408). Every LOST line and every WARN
  pressed (intercut.py, breaths.py) is settled before anyone sees the scene: looked up in the spectrum and in the picture,
  then given back from HappyWan's own sound (a word's end or a breath with --raw, an object such as a zip with --keep) or
  named as staying out. A pilot that goes into the film as a finished clip stands in no list: breaths.py <clip> (L666).
- A voice still darker than its partner in the scene is made clearer with voice_restore.py <clip> --bright 3 (2 s; the
  setting stays with the clip). Clearness is read apart on the vowels and on the s and sh sounds (voice_restore.py prints
  what it lifted): a short line without an s reads dark in any average, and lifting its highs only brings hiss.
- The same chain over a whole film (C20_GIFTTAG_EN final, 44 finished voices, 2026-12-29): PQ 7.82 in the mean, the lowest 7.19, none under 7.0.
- Where a voice loses its quality (25 clips, C20_GIFTTAG_EN, voice_score.py): the ElevenLabs take 7.4, HappyWan's raw voice
  6.7, isolated 7.0, after close_mic.py 6.8, restored 7.8. So the take needs no polishing, no 3:1 compressor touches a
  generated voice (L604), and Audio 1 goes out at -16 LUFS (L605, guide_level.py; preflight WARN level). finish_wan.sh rates
  every clip at its end: under 7.0, or worse than its raw sound, the voice is looked at before the editor hears it (L606).
  The listening ladder (take, raw clip, finished) stays the way to find where a fault began (L453).
- "clean" and "restore" side by side (C20_NEIGHBOUR_EN L04, 12 clips, 2026-12-24, sent to the editor as A and B): mean PQ
  studio takes 7.86, Wan raw 6.72, close_mic.py 7.45, clean 7.72, restore 7.85; the voice's own tone over its noise (CPPS)
  7.8 / 6.9 / 7.1 / 7.3 / 7.7. Both keep words, timing, breaths and a laugh. "clean" keeps the performance to the cent and
  takes the hiss out between the words; "restore" speaks it again, so it also loses the grit inside the words, and the
  pitch differs by 13 to 23 cents (48 on a clip with 1 s of speech). A 1.8:1 compressor in "clean" made no difference (7.72
  against 7.73); the harm L604 describes is close_mic.py's 3:1. The editor heard both and took "restore".
  The meters are split, so none of them chooses: against the takes the shimmer of "clean" is 0.5 points higher and of
  "restore" 1.9 (22 lines, speech_natural.py), HNR 0.4 and 0.7 dB lower, and one restored line was flagged ROUGH.
  C20_OMA_DE, three ways (A tv, B clean, C restore; Maria, Thomas, Sabine, Jonas, Claudia, 2026-12-25): PQ 7.00 / 7.38 /
  7.68 (isolated 7.28, guide 7.83); the editor's ear took B, clean. Send the chains in one listening file (the same five
  lines each) at the pilot, so no clip is finished twice (L611).
- Another chain in the middle of an ad (29 finished clips in 8 minutes, C20_NEIGHBOUR_EN; 47 clips and three approved cuts,
  C20_GIFTTAG_EN; both 2026-12-28), only with the editor's yes: voice_restore.py on all of them in one run; voice_swap.py
  names every sound that is gone or back against the voice the editor has heard (look at each); voice_score.py old against
  new (PQ 7.51 -> 7.90, 28 of 29 better); voice_swap.py --lay; then the other two doors, the own sounds (dehiss.py) and the
  beds (air_bed.py), and the cut again with one fixed gain instead of loudnorm.
- A cut that is mixed and approved is never mixed again from its parts: only its voice layer changes, by voice_swap_mix.py.
  With an intercut.py list always --edl <list> (exact at every L-cut; the gains that were set by ear for the old voices are
  levelled again), without one the search by sound (look at each LOOK, GONE, MOVED and CLICK line). Mix = old mix - old
  voice + new voice, one gain to -16 LUFS, the picture copied; then lone_sounds.py on the new layer and a recogniser on the
  full mix, old against new. Its rooms and own sounds stay as approved until the final mix, where the hiss comes out of them
  and the editor hears one scene both ways (L376, L609).
- A voice-over take without a face goes through "restore" as well, with its OWN take as the guide: matched to the same
  speaker on screen it lost 5 dB under 200 Hz (another pitch). A take that stops inside its last sound gets a 130 ms fade.
- The scene's bed (room tone or the place's ambience, then foley) is built from the clips' own sound (tools.md, Room tone
  and footsteps; editor 2026-12-30, L701) and laid after the treatment, clean and never
  amplified, at the levels below: a bed mixed in before the compressor pumps up into hiss (L351), and a clip without
  one is dead air and reads as a dub (L453). No clip is reviewed dry: finish_wan.sh takes the bed from plan.json
  "sound". A voice heard from a distance (a wide, a shout across a street) gets distance in level and air (the
  restored voice is always close and dry: distance is laid on in the edit).
- Voice samples (editor 2026-12-28, L640, start text): a character's first appearance has none, HappyWan gives the
  voice from the description in CHARACTERS. When the editor has approved that character's first speaking clip by ear,
  2 to 8 s of clean, uninterrupted solo speech from it, cleaned like the clip's voice, is the character's sample in
  every later clip, named in the prompt; never padded from a short line, never an ElevenLabs line or preview. A
  character without enough clean speech is flagged and gets a sample from the next approved clip. An ad already made
  with takes keeps its samples to its end.
- Voice-over is HappyWan's voice too (editor 2026-12-28, L641). An ElevenLabs voice-over is the one exception: proposed with
  its reason and its price when we judge it better for that ad, and recorded only on the editor's yes (editor 2026-12-30,
  L701). The narrator's lines are
  spoken in a voice clip: a short HappyWan clip of the narrator saying them in a close shot, the character's voice
  sample attached (a narrator who never appears gets a voice from CHARACTERS, approved by ear on the first voice
  clip, whose sample then carries it). Its sound goes through the ad's voice chain like every other voice (L481), is
  laid under silent pictures with vo_block.py, and its picture is not used. A narrator who also appears on screen keeps
  one voice in both. A narrator's line spoken from off screen inside a scene clip is untested (test bench T20).
- `scripts/finish_wan.sh` does all of it and ends with scene_check.py clip (end beat, shot lengths, speech
  naturalness, dead air). The editor listens on headphones: a meter or a transcript cannot approve a voice. When the
  editor says a voice is not okay, read voice_score.py first: a clip with an older chain is finished with "restore"
  (free); for one that has it, propose Auphonic on the voices layer and wait (L454).
- Before a final goes to the reviewer, these reads of the whole cut that no clip check makes (C20_GIFTTAG_EN sent back 2026-12-29:
  three lines with an American accent in a British mouth, "weak speech", "more attention to sound design"; tools.md, Before a final goes out):
  (1) an English ad: `scripts/accent_check.py` on every take before its clip is paid for, on every character's first clip, and on the
  finished voices line by line; (2) `scripts/voice_even.py <voices.wav> <phrases.json>`: one tone per speaker from cut to cut, no sharp s
  sounds, not brighter on top than a finished drama (L401), led towards the ad's own reference film (`--tone`, `--ref`; the editor's
  pick on C20_NEIGHBOUR_EN, tools.md); (3) `scripts/room_gaps.py <voices.wav> <effects.wav> --places "..."`: a room a
  phone can play in every place, not only a hum; (4) an ad made with takes: `scripts/voice_source.py`, with `--also` for the voice-over: every
  voice from its speaker's own recording, none of a dropped one (C20_NEIGHBOUR_EN: two were still in version 21). A WARN is mended before the upload or named to the editor with its film time.

### Levels (one table for every mix; R45, R31)
Every other level in these files points here (cleanup 2026-12-18: four different numbers for the bed had grown in).

| Layer | Level against the dialogue | How |
|---|---|---|
| Finished voice | -16 LUFS, peak under -1.5 dB | voice_restore.py; clean_voice.py, close_mic.py or the team's TV treatment where the ad carries that chain (R45) |
| Hiss between the words, every layer | under -52 dB to the speech at 1 to 4 kHz | intercut.py WARN hiss (clean cut: voice under -56, own sounds under -66, bed -56); the last loudness step is one gain, loudnorm lifts the pauses by 3 dB |
| The bed: room tone or the place's ambience | 22 dB under (street, cafe) to 25 dB under (quiet room) while its hiss band allows it: finish_wan.sh reads it in every review copy (WARN hiss bed; air_bed.py --check) and a bed that fails is low-passed with air_bed.py and laid lower until it passes (C20_NEIGHBOUR_EN: 31 to 34 under; C20_OMA_DE: a party murmur 36, a kitchen 31, a street 38). A bed with voices in it (a party, a cafe) is the loudest in that band: its murmur makes a clean voice sound far away and unclean, so never lay it by the table's number alone (editor, L665). A silent clip's bed lies at the level of its spoken neighbours | after the treatment, clean, never amplified from a near-silent file; finish_wan.sh lays it on the review copy from plan.json "sound" |
| Foreground action (footsteps, a box set down, a gate) | 14 to 18 dB under | the raw clip's own sound first (own_sound.py), then drama-ad's sfx library, el_sfx.py only on the editor's yes; on the frame of the action |
| Small background detail | 19 to 24 dB under | |
| Distant life (a car far off, a dog, a laugh across the room) | 26 to 28 dB under | |
| Music under dialogue | at least 15 dB under in the worst second | mix_bed.py --under 21 --gap -4 (its defaults); 15 to 17 under a voice-over montage, 12 to 14 on a reveal or the last shot; read only while a voice sounds, not on the gap after a word or its soft end (L656) |
| Dead air | under 5 percent of a scene below -60 dBFS | scene_check.py seq; a clip alone: speech_natural.py |
| Holes (R50) | no 10 s window of the cut more than 6 LU under its integrated loudness, except a planned silence | arc_sheet.py LEVEL lines; the benchmark's own miss: a montage at -36 LUFS for 19 s |
| Stereo | the voice mono in the centre; music and ambience wide | the benchmark's dialogue sits about 20 dB more in the middle than at the sides, its gaps open to full width |

Sources: the team's sound_and_edit.md (bed and effects), L326 (music), L453 (dead air), benchmark.md (holes, stereo).

Holes are measured on the joined cut, not only on each act (L519): an act's held end beat and the next act's establishing
beat add up at the join (14.5 s without a word, 15.6 LU under the cut, between two approved acts), and the last 10 s window
of a single act still holds its last line. At a change of act keep the end beat to the face and the walk-out (1.4 to 2 s),
the new place to 1.5 to 2.5 s before its first word, and let the music swell into the dip and the new cue arrive in the black.

### Joins and trims (R41)
- A laid line ends where its SOUND ends plus 40 ms, never at the end of the word in the transcript: a last s, z, t or k runs
  on for 50 to 120 ms behind it, the recogniser writes the whole word from half of it, and only the listener hears that it
  is not finished (editor; Command Center has rejected a cut for it). WARN word cut (intercut.py, breaths.py) names the
  range; a last s more than 16 dB under its vowel is lifted on its own, split in the silence before it (L658).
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
- After a scene's clips are regenerated, set every edit-list entry's in and out again from the new clip (its storyboard
  end, the whole end beat) before the cut: the old points were made for the old clips. scene_check.py seq flags 'end
  beat is cut' and same-setup joins the old clips hid. Once the cleaned voice is fixed, lengthen an end beat with the
  clip's own isolated voice (breath or silence, one gain to the cleaned level, 10 ms crossfades) and move everything
  after it, voice and picture, by the same whole frames (C20 2:20, L462).
- A first/last-frame bridge comes from a still, so its first frames can turn the arriving camera back and flick the
  eyes away and back: the editor sees the shot rewind. Before showing one, measure 10 frames on each side of each seam:
  the camera by tracking the background against one frame with a mask on three sides (a top strip alone gave the wrong
  direction), and the eyes. When either turns back, end the shot before the turn, start the bridge after it with one
  optical-flow in-between frame, and re-time its camera to carry the arriving motion, settle and reframe in one move
  (bridge_retime.py, tools.md Edit lists and joins). A look into the camera is never kept (C20 5:27, L522). When the two
  takes were filmed from two camera positions, bridge_fit.py matches the light and lets the camera leave and settle softly.
- Every version of the cut is made on one lossless master of the picture (libx264 -qp 0): never re-encode the last
  review file into the next one. Each pass strengthens the 8x8 block edges, seen as faint horizontal lines on walls,
  sky and skin once the 480p picture is enlarged (C20: about 12 passes). The review copy is encoded from the master
  once with -crf 15 -preset slow -x264-params deblock=1,1; an audio-only version copies the video stream. Measure it:
  the step across rows and columns at multiples of 8 against the others, above the subtitles (sources 1.03-1.05;
  tools.md ffmpeg and shell; L528).
- The clip's own sound first (editor, C20_MUSEUM_DE, L703): speech, room, steps and effects come from the video model, and the prompt names the
  sounds the scene needs; a made or library sound only where the clip's own is missing or fails its check.
- The pilot goes to the editor both ways, finished and raw as HappyWan made it (L710). Where the raw one is chosen the ad runs on the chain "raw":
  one gain, no limiter, nothing restored, separated or laid under a clip.

## 8. Repairs (R27; tool notes: tools.md)
- Word repair ladder (R27; editor, 2026-12-16: the start text's order, never ElevenLabs audio over a generated
  mouth), each repair inaudible. Accept small deviations that do not hurt the story; a self-review list holds the
  candidates, and the editor sees the place before any paid fix. A wrong word in a voice-over is fixed in its voice
  clip (a new voice clip of that line, priced and asked), never with an ElevenLabs take (L641).
  - On-screen speech: (1) a cut; (2) a word wrong by one sound (verladen for verlassen) or with a missing or wrong
    ending (Face-li for Facelift): rebuild it from the same speaker's own sounds in the same clip with
    `scripts/phoneme_fix.py` (demucs stems of the raw clip, donor = the same sound between the same vowels, 10 ms
    crossfades, cover the first 10 ms of a plosive release) (L134); (3) a short silent insert over the approved
    sound (`scripts/insert_pics.py`, picture only, frame exact); (4) a short patch clip (Repairs below), laid in with
    `scripts/splice_patch.py` (picture over a span of the clip) or `scripts/swap_shot.py` (one speaker's shot with its
    voice); (5) a rewritten line once the editor approves it; (6) a whole take.
  - Speech whose mouth is not on screen (voice-over with closed lips, a speaker with the back to the camera, a line
    under a listening shot) may still take the word from the take: only its unvoiced consonants (f, s, t, k, p) with
    `scripts/consonant_patch.py` (L132); a whole word with `scripts/patch_match.py` (voice EQ from the speaker's
    lines in the clip against the take, brightness pulled to the replaced word, pitch shifted to it by at most 2
    semitones, then wordpatch_at): ElevenLabs words are about 7 to 8 dB brighter above 3 kHz and at another pitch
    (L130); a word the model left out, with silence where it belongs, with `scripts/insert_word.py`. A swapped word
    may be fitted to the length of its slot within the tools' fit limits; the speed of a line or a voice is never
    changed (R30, start text; editor 2026-12-18, L480).
  - After any repair: a tight transcription, and pitch and level compared with the original word; measure the first
    vowel of a repaired word against the word before it, not only the median of the word (L142).
- A short line the model speaks much faster than the take, its mouth not on screen (R27): record the line again at
  the clip's pace (priced and asked) and swap the whole line, not 2 or 3 words; never change a voice's speed with
  atempo (R30, start text).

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
- A cut that falls into a person's getting up (WARN move of people_check.py --moves), or a head too high for 1:1 once he
  stands: crop that same take first, the window at the very top of the frame, up to 115 percent, placed so that he keeps
  room on the side he looks to (intercut.py "zoom", "dx", "dy"), and measure with face_height.py that the eyes lie at 22
  percent or lower while he speaks. Only when the crop does not reach that, the whole shot, rise and line, is made again
  (priced and asked) with the standing face planned lower; never a patch that takes over inside the movement (editor, L530).
- Before a patch shot goes in, look at the shots before and after: next to the same person in a similar size, replace
  that end with the patch's head or tail so they become one shot (L205).
- The isolated voice of a patch still carries the model's own noises (steps in the snow, a crowd, cloth) where nobody
  speaks, above all over a silent start. They stand alone, the music ducks for them, and they are heard as random effects:
  compare the patch's voice with its words and with the cleaned voice that stood there before, silence whatever is neither
  a word nor a scripted breath, gasp or laugh, and let the word before the patch keep its own end. Check every patch of
  the ad at once, not only the one the editor names (L571).
- Never lay footage of a talking person over other words, even a wide with small faces; reuse a wide only where the
  person is silent, otherwise regenerate it lip-synced to the clip's sound (L259).
- A sound the editor wants out of the finished film: when they ask to be shown the spot first, change nothing yet and
  send a clip of a few seconds: the place as it is, then the same picture with only the found sound, louder, a red frame
  while it sounds and the film's own time on top. Name its start and end to a tenth of a second and what it is (editor,
  C20, 2026-12-24; L569).
- After every clip measure each speaker's loudness (ebur128 on their spans); a speaker more than about 1.5 LU off
  the others is lifted with a voice-only gain (demucs vocals about +3.5 dB, +2.5 dB at 3 kHz, +1.5 dB at 220 Hz,
  remixed with no_vocals); the room stays as it was (L241).
- A doubtful word in a language the editor does not speak is never put to them as a question of how it sounds (L723): decide it by measurement
  (vowel_check.py) and two recognisers in three windows, say in plain words what was found, make a free repair without asking, price a paid one.
- On the "raw" chain a sound rebuilt inside a word (phoneme_fix.py) is heard as a cut, also when the recognisers read it right (L726): offer a new
  take with a pronunciation note, priced, and play a rebuilt sound only as an excerpt beside the original. One whole vowel swapped for the same
  speaker's own from the same clip (vowel_swap.py) passed, told to the editor (C20_MUSEUM_DE S12, "Tasse").
- Sounds nobody in the picture makes (L767): read every wordless stretch of a HappyWan clip for short peaks 6 dB or more over its own room (50 ms
  steps) and look at the frames under each. Steps in a shot where everybody stands are laid over, free, with short overlapping grains of the same
  clip's quiet hall; the prompt row of a silent beat names what is heard (only the quiet hall).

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

### The close-up start frame (test T12, settled 2026-12-18)
T12 asked whether a single close setup should open on a still of the character at her place in the room instead of
the master plus words (L105), and waited for Luka's yes because the team's stills are empty of people. The start text
now prescribes it (a close single's start frame comes from that person's sheet and at most the plate behind them,
never from the wide master), and R23 makes every setup's still from its own Blender view. T12 is closed without a
test (overrides.md O4).

## 10. Comfy through Command Center (R42)
- Every Comfy call goes through Command Center (https://command-center.tasty-dose.com/api/aicc/comfy/<task>/) with the
  TD key from the environment (header X-TD-Key, never printed or written, never a Comfy key, never api.comfy.org).
- Start every ad chat with the check in the repo CLAUDE.md (locally also ~/.claude/CLAUDE.md) (curl the /api/aicc/start address). No 200: generate
  nothing and tell the editor in one sentence whether the session is local or in the cloud and what to do.
- The house route: the task's comfy.py, downloaded again before every run as the start text says (`mkdir -p
  comfy-<task> && cd comfy-<task> && curl -sSf -o comfy.py https://command-center.tasty-dose.com/api/aicc/kit/<task>`,
  or the team's `router.py script`). Read its usage first: what it makes changes with Command Center, and the start
  text of the day and `python3 comfy.py` win over the notes here. Before any price goes to the editor run `kit_check.py` on the
  job files: free, it names every job the kit would refuse (tools.md, cc_comfy.py). Since 2026-12-15 it takes audio references for
  Seedance and HappyWan (L338); HappyWan dialogue is planned with `python3 comfy.py --dialogue plan.json` (start text).
- Our route, for a body the house script cannot express (a 16:9 or 4K still, a HappyWan body with its own
  negative_prompt from wan_body.py): the same address directly, `TD_TASK=<task id> python3 scripts/cc_comfy.py
  estimate|run <batch.json> <ad folder>` (`TD_TASK=free` for no video). The team's router.py turns an old-format batch
  into a house job and drops the body's size (L469).
- Before each generation step ask the editor how they want it (lip sync or voiceover, which model) with the price
  (L177).
- Costs: Command Center writes the Comfy cost when the result is fetched through it; `td_aicc_cost` only for a
  generation made outside Comfy (Higgsfield), right after it.

- In a cloud session cc_comfy.py falls back to Command Center's file address when the provider's host (*.volces.com)
  is refused; if a run still stops on that 403, run the same batch again (the request id is kept, nothing is paid
  twice) or fetch the result with td_download_link (L216).
- Submitting a finished drama (L207): td_upload_link with kind final, intro and the whole shot list from 0 to the end
  without gaps (first shot of each generation with its prompt up to 3000 characters, model, refs, settings); then PUT
  the file, then the timeline strip (144x256 frames, 10 a row) to the "pictures" address. Build the list from the edit
  list frame-exact (patch shots by clip time). The package goes to td_task's own address, td_edit and td_edit_file go through
  the connector (tools.md, Submitting to Command Center).
- Upload a final, or a corrected final, only after the editor approved that exact version in the chat: "finish the
  ad" or an approved rough cut is not that approval, and a fix after review is a new version with its own yes. Keep the
  build and the upload in separate commands (L403, L412).
- The job brief (R51; the editor, 2026-12-29: 'vedno me briefaj pred začetkom generacije kar dejansko je v teku! ali
  delamo celotno dramo ali samo introte ali karkoli drugega'). At the top of the first price of an ad and of every chat,
  in the editor's language, eight short lines at most:
  1. Naloga: what the job is (a whole drama from a script, new intros for a finished ad, a localisation, a fix, a test).
  2. Novo: what is generated (which scenes, about how many seconds).
  3. Ostane: what is reused untouched (a body from which second, a hook cut from it).
  4. Reference: what the people and places come from (original sheets and pictures, sheets re-drawn from a video,
     frames of a finished video) and what is missing.
  5. Videzi: which look stages of the lead are made (before, mid, after) and which are not, with the reason.
  6. Recept: how the clips are made (sheets and pictures as references, or a first frame) and whose voices they carry.
  7. Odstopanja: every rule that will not run the usual way, with its reason; 'nobenih' when there are none.
  8. Cena: the estimated total and what is spent.
  Nothing is generated before the editor answers it. Keep it in plan.json "job_brief" ({"job", "new", "reused",
  "references", "looks", "recipe", "departures", "said", "answered"}); preflight.py and cc_comfy.py print
  `WARN brief` while "answered" is empty. Every later price opens with line 1 in one sentence ('V teku: novi uvod 1 k
  narejenemu oglasu; telo ostane.'). When a line changes (another recipe, a reference found or lost, a wider job), brief
  again before the next generation and empty "answered". C20_DUBAI_DE: the editor learned one question at a time that
  only intros were made, that the sheets were re-drawn and that no mid and after sheet existed, after 12.73 USD [L694].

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
