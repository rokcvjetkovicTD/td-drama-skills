# Craft: hook, characters, shots, light, performance, prompt fixes, rhythm, review, the look of one ad

Built on 7 Dec 2026 from the course "Directing the Shot", the Hook and Hold Maxxing workshops, the team's Shot
Builder tool, two public Seedance prompt skills and our lessons (originals in `archive/`). It ranks below the
rulebook and the confirmed lessons ("What wins" in SKILL.md), and adds wording inside the template's blocks; a team line
it replaces has its entry in overrides.md. Phrases marked (untested) go into a lesson after their first clip. Open only the section a step names.

## 1. Hook and hold
Our Meta data (Oct to Nov 2026): hook rate = views at 3 s / impressions. Under about 25 to 30 percent an ad almost
never sells; at 50 to 55 percent the median ad sells about 3 times more. Compare a drama only with dramas. A big hook
with an empty middle loses: Video A (58 percent hook) jumped back 15 years without the main character and got 60
percent fewer buyers. The biggest loss is between 3 s and 25 percent of the video.

The opening line packs drama (a person, a conflict), context (who, where, what) and a promise (a reason to stay).

| Line (purchases, hook rate) | Verdict |
|---|---|
| "My sister is getting married in June, to my ex-husband. And I am invited." (351, 41.8%) | wins: betrayal and a twist in 10 words |
| "His new girlfriend walked into my living room for my son's 8th birthday. Skinny jeans. Perfect smile. 25 years old." (333, 45.6%) | wins: rival, place, occasion, then short sharp details |
| "The woman I work for handed me a bin bag full of designer clothes, worth more than my car." (189, 49.7%) | wins: humiliation and a status gap in one picture |
| "2,500 years ago, a Greek historian wrote down a flat-stomach routine ..." (14.3%) | loses: 25 words before you know why to care |
| "Your beer belly. Your puffy face. Your broken sleep. ..." (21.0%) | loses: body faults at the viewer, no person, a Meta risk |
| "Been married thirty years, and I cannot even remember ..." (24.6%) | loses: 34 words of backstory over a sad face |

Picking: fill the Drama / Context / Promise table in hook.md (hook_pick.py) for the top candidates, the brief's hook
line first. Prefer 15 words or fewer, first person and a relationship over body lists, studies and history. Keep a
weak brief hook line only when the brief demands it, and say so.

The first second:
- The line's key object or situation, literally: the invitation in her hands, the bin bag changing hands.
- People large in frame: MCU or CU of the conflict, a close INSERT of the story object, or a two-shot where both fill
  the frame. A wide shot only when every key element reads at once.
- The main character in the first or second shot; the action in the first second, not after a walk-in.
- If the pilot's problem does not read in its first second, try a closer first frame in the edit (a later moment, a
  cold open) before pricing a regeneration of the opening shot.
- A physical peak makes the strongest first frame (the colleague's idea bank opens on one every time: a fall, a slap,
  a spill, a door slammed, an invitation dropped). When the script implies one, propose it as the opening shot in the
  stage 1 flags; it is an invented action, so it waits for the editor's yes (R5), and the words stay as delivered (R1).
  hook_pick.py has a column for it.
- A pay-off the script only tells in words (he came for his boxes and could not stop looking at her) is proposed at
  stage 1 as a silent cut-in of about 2 s under that line, its extra place named; it is invented, so it waits for the
  editor's yes (R5, L381).
- The benchmark's opening (R29, reference/benchmark.md): the story starts in order on the problem itself, the misdeed
  in the first second and the first line within 1.6 s; a wide of at most 1 s is fine when the conflict and the
  onlookers read in it at once (V5), then straight to a CU. A cold open only when the strongest moment comes later.
- A headline band is a hook option (benchmark V2 and V4): one sentence that names the problem above a boxed video,
  held to the emotional peak (17 to 20 s), then the video breaks out to full screen with a whip and its whoosh. The
  band is our own design in our text style (L504), never a copy of a social post, an account name or like and view
  counters.

Swings and reactions (a colleague's short-drama skill, `comfy-short-drama-screenwriter`, Dec 2026):
- An emotional swing at least every 20 to 30 s (a hit, then hope, then another hit, then a chance): a flat stretch of
  explanation is where viewers scroll away. The words are given (R1), so a stretch over 30 s without a hit gets a
  visible swing in picture and edit: a reaction CU, a reveal insert, a sting, a tighter cut. emotion_check.py lists
  the stretches from the hits and the word count.
- Reaction contrast carries a short drama: two characters read the same moment in opposite ways on camera (she thinks
  it is the end, he looks pleased). At a hit, plan both reads: the hurt reaction row and the attacker's contrasting
  face (a cut to it, or a two-shot where both read), section 5.
- Spell out the movement in the storyboard (who stands up, who crosses the room, who steps back), and let lines start
  while people are still moving, so there are no dead pauses.
- Before a key face, build anticipation: from behind, then the clothes, hands and eyes, and only then the face. Use it
  for the after reveal: shoes and hem, then hands and hair, then the face in CU (with the match cut of section 7).
- Close to the turn and the product, pick up the pace: changing angles, small interactions, an entrance.

Hold checks on every rough cut: (1) do we know who this is about in the first 3 s, and are before and after clearly
the same person; (2) does every scene answer what the hook promised; (3) paused anywhere in the first 25 percent, can
you tell how it links to the hook? When numbers come back, a weak hook means fix the first 3 s first, a strong hook
with few buyers means check the hold; record the change and the new number as a lesson.

- The cold open can be the heroine's emotional reaction alone, her close shot with her own line, without the other
  person's line that causes it; the cause plays later at the full replay. The first second belongs to her (L196).

## 2. Characters and the transformation
- Cast for our viewer, middle-aged mothers: real everyday people, never like an actor, a real person or a stock photo.
  New script, new characters. An invented full name must not belong to a public figure.
- Rivals (editor, 2026-12-15): the women the story sets against the lead (sister, cousin, the other woman) are cast
  gorgeous and striking, never plain, and the lead's after look still clearly outshines them: the most glamour, the
  richest colour and the strongest styling in the room are hers. Compare the after sheet with the rivals' sheets side by
  side before any clip.
- Accessories in positive words ("plain earlobes without jewellery", "plain bare hands"): a negated item gets drawn. Never "bare ring finger":
  the word ring puts a band on the hand (L292; again in C20_GIFTTAG_EN L10s, where "her ring finger is bare" gave her a
  thin ring in both shots that showed the hand; the next clip, L08s, said "plain bare hands" and both hands stayed bare
  round a cup for 26 s). Read a sheet's text for it too before it is copied into CHARACTERS;
  preflight.py warns.
- **The after sheet is the money shot** (editor, L62): a 10 out of 10 for her age, model-like, about 8 to 10 years
  younger, sculpted face, snatched jawline, very slim toned figure, polished glam hair and makeup, a figure-flattering
  outfit with a tasteful neckline, confident attitude. Check the logic of her life (no wedding ring after she filed for
  divorce). This is for the after sheet only; every other face stays everyday. In clips the change shows through face,
  hair, makeup, outfit, posture and confidence in MS and MCU, never body focus. It is not flagged at stage 1.
- **After recipe** (L23, L276): only a tight face crop of the before sheet as identity (plus the layout image), and a
  fresh prompt: smiling large portrait, styled hair, makeup, glow, slim figure. The whole before sheet anchors the heavy
  body, flat hair, light and neutral face. The benchmark the editor set (2026-12-15: "Takšni morajo biti rezultati") is
  `assets/after_benchmark.jpg`, made on the first take with `reference/after_sheet_example.txt`: copy its wording
  ("an exaggerated, head-turning beauty, a ten out of ten glamorous bombshell for a woman in her forties", full evening
  glam, big Hollywood waves, "a strikingly feminine, sculpted hourglass figure", a figure-hugging wrap dress in a rich
  warm colour, a confident knowing smile) and change only the person, the hair colour and the outfit of the story.
  Before the sheet is shown: look at all fifteen small portraits and all four standing views enlarged (a bolder make-up
  wording put the heavy before face into three portraits and a soft stomach into one side view, C20_DANCE_EN; both
  repaired free with copies and a mirrored view of the same sheet, R13), lay it beside the rivals' sheets, and measure
  it against the before with same_face.py on a neutral front portrait. An inherited after sheet gets the same look.
- **Overweight, never pregnant** (editor, L92): weight over the whole body (fuller face, soft double chin, thick neck,
  full upper arms, broad soft back, wide hips, love handles). The stomach is soft and wide, fullest low below the
  navel, sagging over the waistband, wider from the front than it sticks out from the side. Never "round", "firm",
  "sticks out", "bump" or "hard". Side views: a soft low roll sloping into the hips, not a high ball under the chest.
- Check the side views of an overweight lead's sheet before approving it: the stomach low and wide, hips and thighs at
  least as wide (a pear), never a forward dome over slim legs. A dome on the sheet comes back in every full-body shot
  and cannot be edited out of a frame: fix the sheet, with a body reference photo from the editor if words do not hold
  (L180).
- **The mid look** (L11, L93, L341): a gradual change gets before, mid and after sheets. The mid is made fresh from the
  layout, the before face crop as identity and the after face crop as the direction, about a third of the way there: a
  visibly younger, less puffy face (eyes open, jaw and chin showing) and a slightly slimmer figure, the after still a
  shock; an edit of the before sheet barely moves the face (editor 2026-12-18, L341). Never thin everywhere with the
  stomach unchanged (it read as pregnant, L93). Option the editor may pick (L63): after a more glamorous redo, the earlier softer after becomes the mid.
  At stage 1 every time marker of the script gets one look stage, and the final after is kept for the last marker (editor,
  L547): when the script shows a result and then promises more time (six weeks, then 'Call me in 8 weeks'), the scenes before
  the promise get their own sheet, clearly better, the dress closes, strong enough for what the others say about her, but
  fuller, with simpler hair and less make-up; the after is revealed in full figure at the last marker, not in a video call
  that shows only the face. This second step between mid and after is the same recipe one stage on: the mid face crop as identity, the after face crop as direction, "only half of the way there, exactly in the
  middle", the figure given as a dress size against both; HappyWan keeps it when the character line says the same full,
  soft build "exactly as on her sheet in every shot" (approved, C20_GIFTTAG_EN 2026-12-23, 0.059 USD on the first take).
- Wardrobe by story day (editor, L126): every new day of the story and every special activity (sport, sleep, party,
  cooking) gets its own outfit variant; scenes of the same day without one keep the outfit. Write the wardrobe table
  (day, clips, outfit per character) at stage 1 and make all variants at stage 2, before any clip, for every
  character who appears on more than one day.
- Other look changes (hair, glasses, an outfit variant) are edits of the existing sheet. Exact small details (a ring,
  a badge) get a close-up reference image and their colours in words.
- The three-panel sheet with an erased face clashes with Luka's sheet layout: only as an A/B test with a yes.

- A male lead's after is exaggerated beauty as well: exceptionally handsome for his age, model-like, an athletic
  V-shaped build visible through a slim-fit suit, a rested glowing face, thick styled hair, about 10 years younger;
  "a healthy natural glow on the skin" replaces the template's "matte natural complexion". Fit and tidy is not enough (L224).
- A sexier after look only on the editor's pick (R5). The wording that delivered it on the first take: "a ten out of
  ten glamorous bombshell for a woman in her sixties, sultry and seductive, looking about 50", "a strikingly feminine,
  sculpted hourglass figure: a full, voluptuous bust, a small tightly defined waist", a figure-hugging wrap dress "with
  a deep plunging V neckline that shows a hint of cleavage", and "a smouldering, seductive gaze, her chin slightly
  lowered and her eyes looking up into the lens through her lashes, a slow knowing half smile"; made fresh from the
  layout and the before face crop, not as an edit (L415).
- A character's earlier photo (a rival's snapshot from last Christmas) shows weight and puffiness at her real age: a
  round swollen face and a double chin, never extra years or aged skin. Make it fresh from her face crop plus the
  lead's before face crop for the degree of puffiness; an edit of the snapshot barely moves the face (L348).
- An after sheet is measured before anything is made from it: same_face.py, its most neutral portrait against the before
  face. About 7 percent or more reads as another woman: remake it once, naming the before face's own features in place
  of the generic beauty ones (her own lips, straight brows and eyes; never full plush lips, arched brows, large eyes),
  with one identity picture of her front and three-quarter views side by side, so the price stays the same. Then look at
  every small portrait: a whole row with the before face is replaced by a copy of the row above (free, R13) (L709).

## 3. Shots
Frame height at the person (m) = distance (m) x 36 / focal length (mm) in our 9:16 frame. Distance sets perspective;
the lens only crops. shot_spec.py does the arithmetic and writes the SETUP lines.

| Size | Height | Prompt words | Lens | Use |
|---|---|---|---|---|
| WS | 3.2 m | wide shot, everyone in the room in frame | 28 mm | SETUP A, geography, endings |
| MWS | 1.8 m | medium wide shot | 35 mm | entrances, two people |
| MS | 1.0 m | medium shot | 50 mm | gestures, props in hands |
| MCU | 0.65 m | medium close-up, head and shoulders | 85 mm | the speaker |
| CU | 0.40 m | close-up of the face | 85 mm | a silent reaction, the after look; a speaker only at an emotional peak and only when crop_check passes (R25, benchmark.md) |
| INSERT | 0.25 m | insert close-up of <object> | 100 mm | product, hands, key prop |

- No extreme close-up or wide; a clip with a CU adds "close-up" to FRAMING's list of sizes. No body-part framing words.
- Under 35 mm closer than MS bends faces. Indoors, when a size needs more distance than the room has, take a wider lens.
- A standing person in an MS has the eyes at about 22 percent of the frame height, above the 1:1 crop: frame the
  standing lead (the after reveal above all) as an MCU and write the headroom into the prompt (next line). Never move
  a shot down afterwards and fill the top: review rejected the blurred band (C20_TRAKTOR_DE, 2026-12-21; R25, L493).
- HEADROOM block in every prompt with a close or medium shot of a person who speaks or carries the shot, for 9:16, 4:5
  and 1:1 at once: "The top quarter of the frame shows only <the background>, with clear empty space above her hair.
  The top of her hair sits a full hand's width below the top edge. Her eyes sit a little above the middle of the frame
  height. Her chin sits at the middle of the frame. Her whole head stays in the middle of the frame height from the
  first frame to the last." Eyes at 30 to 45 percent from the top; no tilt that starts on the hands in a close shot;
  never the words square, crop or safe zone. A shot that still comes out too high is regenerated (L493).
  Write the block in full in every medium shot too: "the top fifth" or "a third of the way down" put the eyes on the
  top line of the 1:1 crop; measure with face_height.py (L592).
  The words alone move a close shot (MCU: eyes from 7-24 to 27-35 percent on the first take), not a medium shot of a
  standing person with a product in the hands (eyes stay at 22 to 24 percent): that shot is planned as an MCU plus a
  separate product insert, or gets a first-frame reference with the wanted framing, cut from the wide shot, with the
  table and props kept below the frame. Measure the eyes of every new shot against the 1:1 line before calling it
  fixed (L495).
- Depth of field: wide "deep focus, the room readable"; 40 to 50 mm "background slightly soft"; 65 mm and closer
  "background softly out of focus". Never "creamy bokeh": the room must stay recognisable.
- The template's LOOK ("shallow depth of field") and FRAMING sizes stay unchanged; shot_spec's SETUP line wins for its
  own shot (WS deep focus, CU, INSERT, 85 mm). Record the first result as a lesson.
- Angle: eye level by default ("camera at <Name>'s eye height"); slightly high ("camera slightly above ... looking
  slightly down") for the before lead under attack; slightly low only in an MWS or wider, for the after reveal and the
  antagonist's power: in a single (MS and closer) "slightly from below" put the eyes at 16 to 19 percent, outside 1:1,
  every time, so singles stay at eye level or slightly above (editor 2026-12-18, L239). No
  bird's eye, worm's eye or dutch angle; top-down only for an INSERT of the preparation.

Staging, one rule: side by side needs MWS or wider, face to face in profile a WS. Stage a conversation on a shallow
diagonal, left to right at nearly the same depth, the lead a little nearer. Never one person straight behind the
other (blender_set.py then puts the lead's single on the far side, backlit). In MS and tighter use over-the-shoulder
(camera behind the listener, about 120 to 150 mm at 1.5 to 2 m) or singles; over-the-shoulder only for lines up to
about 3 s (why: models.md 3); long explanations alternate the single and the wide (L158). One standing and one sitting person never
share an MS or tighter. Each person keeps one screen side per location; nobody who speaks sits with the window behind. A
conversation is two people talking to each other: face to face, covered in over-the-shoulder shots and profile
two-shots, never both side by side towards the camera with one lecturing into the lens; the speaker's own singles
stay for the lines about the product, with the other person kept in the scene through reactions (L255). At a
worktop, counter or desk against a wall or window, LAYOUT names the room side and puts the person on it with the
worktop between her and the wall; check the first frame (L194). Every person stands on visible ground, and whatever they
stand at or lean on is whole in the wide (its own 9:16 reference, process.md 3); when the first approved clip of a
location shows another layout, that clip becomes the layout (process.md 6).

A reveal in short lines is one take of the two people staged in depth (R21): one half a step nearer the camera, both turned
three-quarters to it, so a waist-up two-shot holds both faces in 9:16; the camera locked, then one slow push of about 1.3
times over 5 to 7 s on the realisation, ending on a tighter two-shot, not a close-up (editor, L505).

Composition: one focal point per shot; the product wins it in its shot, with the gaze, hands and head turned to the
bag on its line. Centred for the product and the result, off-centre and tighter for the hook and the problem. One
foreground element in wide setups; the benchmark's dialogue single over the soft edge of the listener's shoulder is
open on the test bench (T17). Never prompt a safe zone; check the Meta interface areas in review.

Movement and focus (editor 2026-12-08 and 2026-12-14; Maša and the editor 2026-12-21, R44, L489): the camera is steady
and **intentional**, like a TV series scene filmed on location. The default is a locked-off shot. A move, a pan or a
focus pull is used only where it adds meaning to the story at that moment, never in every scene and never to keep the
picture lively; a hold that is itself the point (the stare, the frozen shock) is written as one. shot_spec.py writes the
wording (moves below) and repeats "the frame perfectly steady": steady means no shake.

| Move (shot_spec) | What the viewer feels | Our beats | How |
|---|---|---|---|
| push_in, slow | drawn in; tension rising; a thought landing | the cruel line lands on the listener; she realises; she decides | one size wider to tighter (MS to MCU on a speaker; MCU to CU only on a silent face, R25) over 5 to 10 s: 5 to 15 percent on dialogue, 25 to 40 percent on a realisation or a confession (benchmark.md) |
| push_in_fast | a slap of truth, shock | the hit line; the betrayal is revealed | under 1 s, lands and holds at least 1 s; one per clip at most |
| pull_back | isolation, loneliness, being left | after the hit, when the attacker leaves; the end of the problem | ends held on a wider frame, the lead small in the room |
| pull_back (reveal) | surprise from context | someone stood in the doorway and heard everything | the revealed person enters the frame in the last third |
| slide_left / slide_right | discovery, passing time, depth | an entrance; preparation montage; past a foreground object | one foreground element passes the lens for parallax |
| lead | confidence, momentum, she owns the space | the after walk towards the camera, the coffee in her hand | the camera backs away at her pace, her framing constant |
| follow | we go with her into the tension | she walks in to confront someone | her back to the camera, at walking pace |
| alongside | company, a conversation on the move | two people walking and talking | at walking pace, the same side all the way |
| tilt_up | rising, hope, admiration | from the silver cup on the table up to her hands lifting it | over hands and objects only, never over the body (R6); it ends on the object or the hands, never on a face: the move overshoots and the eyes land at about 16 percent (L374) |
| tilt_down | shame, defeat, a discovery | from her face down to the letter in her hand | ends held on the object |
| pan_left / pan_right | cause and effect, two people linked | from the speaker to the listener's reaction; with someone who leaves at the end of a scene | one direction, ends held on the reaction or where the person goes |
| arc_left / arc_right | the room turns round the speaker: depth, and who is in the frame changes without a cut | the line that explains, sets the stake, promises or proves; never the hit | a quarter circle at most over the whole row, from a two-shot to the speaker or from a single to two people; Sideways moves below |
| whip_pan_left / whip_pan_right | the room answers | along a row of faces right after a peak | under 1.5 s, nobody speaks in it, it lands on one face and holds; Sideways moves below |
| orbit_left / orbit_right | the camera turns with the action: joy, release | a dance turn or an embrace in the result | 2.5 to 3 s at one even speed, no line spoken on screen; Sideways moves below |
| rack_focus | attention moves inside one frame: a revelation, a consequence, a link | product to face, speaker to listener, the lead to the person behind her | camera locked-off; rules below |
| static (a named hold) | the stare, the frozen moment, the silence | the face just after a hit; a confrontation | write it as the intention: "the camera holds on her face" |

How often: most rows hold, and a clip without any move is fine. A move goes where the story turns: at a hit (on the
line or the reaction; a named hold is just as good), at a reveal (the after look, the product, the person in the
doorway) or at a decision, one at most per beat. Contrast makes a move land: the fewer moves an ad has, the more each
one says, so keep the strongest for the strongest beat. A movement arc per act is a choice, not a quota: the problem
may close in once (one slow push-in at the hit, slightly high, the lead small in wider frames), the turn may bring one
steady pull-back, the result may travel with her once (lead or tilt up, at eye level in a single). preflight warns when
more than a third of a clip's rows move, and when a hit has neither a hold nor a move.

Sideways moves (editor 2026-12-30, L699; measured on the finished ad behind C20_DANCE_EN, another editor's work on HappyWan:
135 shots, 19 prompt rows that asked for a sideways move, 16 of them made). **When a beat earns a move, plan a sideways
one before a push-in to a close-up.** A sideways move shows the room in depth: something near the lens slides against
the background and the picture behind the speaker changes, where a push-in only makes a face larger. That ad pushes in
on a face in about 60 of the 109 shots of its body and ending and travels sideways in 13; the editor names the sideways
ones as its filmic, dramatic moments and the push-ins as far too many (L631 rations those). A sideways move is still a
move: the locked-off default, one move per row and the count below all hold.

| Kind (shot_spec move) | What it does | Where | How it ran in that ad |
|---|---|---|---|
| slow arc (arc_left, arc_right) | carries one long line without a cut and changes who is in the frame | the line that explains, sets the stake, promises or proves (the deadline, the cause, "first you'll sleep better", week five); never a hit or a crying line: those keep a hold | a quarter circle at most; the whole row, 3.5 to 4.5 s = one line of about ten words; one slow even speed, 0.1 to 0.25 frame widths a second, half to three quarters of a frame width in all; it moves from the first frame and is cut while it still moves |
| whip pan along faces (whip_pan_left, whip_pan_right) | the room answers in one shot instead of three reaction cuts | right after a peak (her entrance, her last line to the room), over three or more faces in a row | 1.2 to 1.6 s, about two frame widths at 2 to 3 widths a second; it lands on one face or group and holds half a second |
| pan or follow with someone who leaves or crosses (pan_left, pan_right, follow) | an exit ends the scene; a walk opens the room | the last shot of a scene; the walk on to the dance floor | 1.2 to 1.8 s at about one frame width a second; a quarter second held on the people, then with them to where they go |
| orbit (orbit_left, orbit_right) | the camera turns with the action | a dance turn or an embrace, in the result only | 2.5 to 3 s at one even speed of about one frame width a second, cut in and out on the move |

- A slow arc has two frames to plan, its start and its end, each checked like a setup (both Blender views, the screen
  sides, the light on the speaker, the eyes inside 1:1). It starts on the two-shot and ends on the speaker's medium
  close-up with the listener as a soft edge of the frame, or it starts on a single and ends with the second person in
  the frame (the listener's profile in the near foreground; the husband who comes up behind her). So the scene's
  two-shot is a moving one and the cut has its wider frame (L631). It stays on its side of the line between the two
  people: a quarter circle keeps both on their screen sides.
- One thing near the lens slides across the frame for the depth: a shoulder, the table edge, the bag and the cup on
  the table (the bag stayed readable through a 4 s arc).
- The arcs of one location all travel the same way (that ad's five all go to the right).
- Nobody speaks on screen in a whip pan or an orbit: the words would land on blur and the speaker would leave the
  frame (R20). A voice-over may run under an orbit. A slow arc, a follow and an alongside keep the speaker in the
  frame, so she speaks through them.
- How often: one sideways move in a clip of dialogue, about one in 30 to 45 s (that ad's body: 7 in 214 s, 11 percent
  of the time), up to one in 10 to 15 s in a dance or crowd scene (6 in 76 s). Never two in a row: each of the 13 has a
  shot of another kind before and after it, and every slow arc stands between two singles.
- Wording: the start framing, the direction, the end framing and on whom it ends, and that it runs for the whole row
  at one even speed: "From 00.00 to 04.20 the camera travels slowly to screen-right in one smooth arc round the table,
  from the two-shot of Sarah and Charlotte to a medium close-up of Charlotte, at one even speed for the whole shot,
  smooth and steady as on a dolly track." shot_spec writes it from "move" and "ends_on". What the other editor's
  wording made and what came back held: models.md 2, Picture (L700). Our own arc wording made the move on its first
  try (test T15, 2026-12-30: 0.67 of a frame width in 5 s, every word spoken, both people on their sides), and the
  editor passed it ('zelo dober camera movement'). Our whip pan and orbit wordings made theirs the same day (tests T21
  and T22), each slower than the other editor's: the pan peaks at 1.5 frame widths a second, the orbit runs at 0.2 to
  0.35; a faster one is asked for in words ('fast') and tried first.
- A whip pan of ours starts about half a second before its written time and takes about 1.7 s for two frame widths:
  write it from the first quarter second of the row and give the row 2 s more for the hold (T21 held 1.8 s on the face
  it landed on). The faces it passes are soft with motion blur, so the one that matters is the one it lands on.
- An orbit shows the lead's back for part of its way when the pair turns against the camera (T22: 1.7 of 4 s). For the
  after look start it after her face has been seen, or let the pair turn with the camera so she stays towards it.
- The arc closes in for as long as it runs (T15: the speaker's face 13 percent of the frame height at 1 s, 21 at 4 s,
  27 at 5 s): end its row half a second after the line, or it ends as a close shot (L631). Her eyes stay at one height
  all the way (36 to 38 percent), so the 1:1 and 4:5 crops hold from the first frame to the last; write the end
  frame's headroom into HEADROOM ("At the end of the move her eyes sit a little above the middle of the frame height").
- The room behind the speaker is new at the end: the model brings in what the plate shows at its edge (the kitchen's
  window, as in the other editor's arcs). Compare the end frame with its Blender view and the wide before the cut.
- Never: an arc on a hit; an arc round one person on a line under 3 s; more than a quarter circle in a dialogue; two
  sideways moves in a row; a whip pan or an orbit under a line spoken on screen.
- After the clip: float_check.py reads a row that asked for the move as a note, not a fault (it read that ad's arcs as
  320 to 380 px of travel), and move_profile.py prints its speed for every quarter second against the figures in the
  table. An asked move is never locked; when it shakes, steady_shots.py with the fourth field
  'move' keeps the move and takes out the shake. An arc is cut at the borders of its row, moving; a whip pan after its
  hold.
- That ad also starts six shots on a thing or on the other person (the pointing finger, the bag, the listener's
  shoulder) and travels to the speaker in the first second, the line spoken on the hold after it. Ours keep pan_left /
  pan_right for that; a tilt that ends on a face still overshoots (L374). A pan out to a hand and back inside one row
  came out once in two tries: plan it as a cut to an insert.

Wording in the prompt (one move per shot, written as a timed event):
- One move per storyboard row; never two moves in one row. A compound move becomes two rows in sequence.
- Name the start framing, the end framing and the time: "From 04.20 to 07.00 the camera glides slowly forward on a
  dolly from a medium close-up to a close-up of Maria's face, then holds, the frame perfectly steady."
- The move starts on its motivation (the word, the look, the gasp) and ends in a hold of at least 0.5 s before the
  cut, so every cut lands on a settled frame. A slow arc and an orbit are the exception: they fill their row at one
  even speed and are cut moving (Sideways moves above).
- Write the camera's move and the person's movement in separate sentences.
- A row that shows only things (the product, gifts, a room) is never written as held: it comes back as a photo, also with
  steam in it (the editor: "a static picture instead of an insert"). Give it a hand that does something, or a slow
  push-in or slide; shot_spec.py, preflight.py and repeat_check.py (STILL) name the ones that hold. One already in the cut gets a free
  camera move from its paid still or the clip (still_move.py), which also keeps the small print true. Under the closing voice-over
  the camera never comes closer: it glides sideways, "every object keeps its size, never closer", and what stands at the side it leaves keeps a hand's
  width inside the frame (C20_NEIGHBOUR_EN: a push-in there was turned down, the sideways glide approved).
- Steam that has to be seen gets its own block in the prompt: just poured, two or three ribbons from the whole surface, two cup heights above the
  rim, always followed by new ones, the low sun from behind through it, a darker blurred background (C20_NEIGHBOUR_EN S38dS, S38eS: first takes, approved).
- A held row with a person is written as "one held shot, the camera locked off and perfectly still from the first to the last
  frame" (why: models.md 3, L263). Never cut back to a moving setup of the same person after
  a short cutaway inside one line: the return starts at the start size again and reads as a jump back (L263). Check
  every shot's size at both ends before finishing.
- Every end frame keeps a speaker's eyes and chin inside 1:1 (R25; crop_check after the clip).
- The same move every time the setup returns (shot_spec). Speeds: slow = 5 to 10 s, "unhurried" (benchmark.md); fast = "decisive,
  in under a second, then it holds". A slow arc takes 3.5 to 4.5 s, a whip pan under 1.5 s.

Never (editor): shake, handheld, "natural drift", zoom, dolly zoom, crane, slow motion. An arc round a person stood
on this list until 2026-12-30; it is now a planned move with its own rules (Sideways moves above), and test T15 was
the cheap first try of our own arc wording (won the same day). One exception stays open on the test bench (editor's yes for the test,
2026-12-14): a small rise to just above eye height for the after reveal (T16). Use it in an ad only after its test is
won and recorded. A second one since 2026-12-31 (the editor asked for untried moves where they serve the character): one silent
dolly zoom on the strongest hit of an ad (T23), on the same terms.
After each clip float_check.py (scene_check.py clip runs it; for a clip that skips finish_wan.sh run it by hand): a held
shot stays under 2 px of drift and warns over 4, and the jitter must stay near 0.1 px in held and in moving shots (a large
drift is fine when the move is intended). A close shot it cannot read gets shake_check.py with a region that shows only the room. Fix shake without generating:
steady_shots.py locks a held shot, or with a smoothing of 0.6 to 1.0 s keeps an intended move and removes only the
shake; then finish the clip again. Close-ups cannot be measured this way: judge them by eye. Freezes and the digital
punch-in are made in the edit: a punch-in from 100 to 110 percent over 3 frames that holds, only on the one or two
strongest hits of the ad (L489; at most 115 percent at 480p, never on top of a generated move). The template's "slight natural
drift" in LOOK is replaced by "the frame perfectly steady" (editor, L156; preflight warns).

Lens as emotion (fixed per setup at stage 2, shot_spec checks the distance):
- 28 to 35 mm from a distance: the room around the person; isolation and overwhelm when she is small in it. Never
  closer than MS (faces bend).
- 50 mm: neutral and honest; dialogue in MS.
- 85 to 100 mm: closeness; the face fills the frame and the background softens; emotion, intimacy, the after look.
- 120 to 150 mm from 2 m or more: being watched, overheard, pressed together (over-the-shoulder, the eavesdropper).
- Lens arc for the lead: before the turn wider and further away (the room presses on her), after it closer on a long
  lens (she fills the frame).

Focus pull (rack_focus): the focus moves from one subject to another inside one held frame.
- Two named targets at clearly different distances: the near one 0.5 to 1.2 m from the camera, the far one at least
  1.5 m behind it. A person as the far target is framed MS at 85 to 100 mm (2.4 to 2.8 m away; shot_spec warns when
  she stands closer). Both targets stay fully in frame for the whole shot.
- 65 to 100 mm lens, "background softly out of focus" depth; never a melted background.
- The camera is locked-off in that row: a pull already is the move.
- Time it like a move: start target sharp, the pull at a named moment over about one second, the end target stays
  sharp to the end of the row.
- Uses: the silver cup on the counter, then her face as she decides (the product link); the speaker in the near
  foreground, then the listener's face as the line hits; Maria sharp in the foreground, then Thomas in the doorway
  behind her (the reveal); an object of the story (the letter, the second cup), then the face that sees it.
- Wording (SETUP MS at 85 mm): "One held shot, the camera locked off and perfectly still, 85 mm lens look. In the near foreground, about
  0.8 m from the camera, the silver cup on the counter is sharp; Maria, 1.6 m behind it, is softly out of focus. At
  05.00 the focus pulls smoothly over one second from the cup to Maria's face; the cup goes soft and her face stays
  sharp to the end of the shot."
- Check it: `scripts/focus_check.py <clip>.mp4 --a x,y,w,h --b x,y,w,h` (boxes as fractions of the frame) shows
  when sharpness moves from A to B. The first uses are recorded as lessons (test T13).

| Beat | Setup | Camera intention |
|---|---|---|
| Opening of a location | WS 28 mm, eye level, everyone in frame (never the ad's first shot, craft.md 1) | a held wide, or one slow slide into the scene |
| The cruel line | MCU 85 mm on the speaker, over the listener's shoulder | hold, or rack focus to the listener |
| The lead takes the hit | MS or MCU 85 mm, slightly high, 4:1 light | the camera holds on the silent reaction, or one push-in (fast only on the strongest hit of the ad) |
| The attacker leaves | MWS 35 mm, the lead small in the room | hold on her, or a slow pull-back |
| The decision | MS 85 mm | hold, or a slow push-in to MCU, or rack focus from the product to her face |
| The after reveal | MS, then MCU 85 mm (CU only while she is silent), at eye level (slightly low only in a wider frame, L239), soft 2:1 warm light | hold on an MCU from the first frame with the cup just below her chin, or lead (L374) |
| The product | INSERT 100 mm, front side, real size, soft light | hold, or a slow slide or push-in |
| The line that explains (the cause, the stake, the promise, the proof) | two-shot MS over the table, ending on the speaker's MCU | one slow arc for the whole line, or a hold |
| The room reacts after a peak | MS along a row of three or more faces | one whip pan that lands on one face, or a held group |
| The dance or the embrace of the result | MWS or MS of the pair | one orbit, or a hold; the lead's after look itself stays a hold or a lead (section 2) |

People at one table are placed by their seats, never by depth: "side by side on the same side of the table, at the same
distance from the camera, their forearms on the same table edge", the edge running through the frame, nobody behind
them. "A step behind" or "further back" puts the neighbours behind the lead's chair. Order such a shot from a start
picture that shows the seats (L755).

House hook text that asks for a moving camera and quick zooms does not replace the steady frame (R44) in a drama: ask
it once at stage 1 with the reference opening's measured pace beside it, and recommend steady intros with short shots,
people moving and one move at the strongest hit (L698).

Shot Builder (`assets/shot_builder.html`) stays unchanged: for a picture, serve it locally, run the object
`shot_spec.py --sb` prints and screenshot the 2D view. Never copy its prompt.

## 4. Light and colour
The brief's light is the rule (editor, L98): never add a light source the brief does not name (floodlight, work lamp,
spotlight). Everything below is preference inside that.

One source per location, in one LIGHT line (shot_spec writes it) repeated word for word in LOOK.
- Key angle: near the lens flat (the after glow); about 45 degrees Rembrandt (drama default); 90 degrees split.
- Ratio: up to 2.5:1 high key (the after); 3 to 5:1 for conflict; over 6:1 low key (night, shame).
- Kelvin: 1900 candle, 2700 table lamp, 3200 tungsten, 4300 office, 5600 daylight, 6500 overcast.
- Night interiors: visible practical lamps, never high key. The grade stays the template's.
- A close shot of a woman who must look good (on her way or after) is lit 2:1, bright and soft, the key high and in front,
  also at night, and she stands tall with her head up ("when she looks down, only her eyes go down"). A lamp above her at
  3:1 and a lowered head put a shadow under her chin and make her neck look fuller. Attach a clean frame of her from the
  approved scene of the same evening, close and head and shoulders (L590; face_compare.py, tools.md).

| Pattern | Use | Phrase (untested) |
|---|---|---|
| Butterfly | the after reveal | butterfly lighting, key light high and in front |
| Loop | everyday dialogue | soft key light 45 degrees to the left |
| Rembrandt | conflict | Rembrandt lighting, triangle of light on the cheek |
| Split | the problem, humiliation | hard side light, half of the face in shadow |
| Rim | hope, a golden-hour turn | strong backlight, glowing rim around her hair |
| Under | alone at night | lit from below by her phone screen |

Soft light for people, hard light only for drama beats. Plastic faces: "soft shadows, negative fill". Separation:
"close to the window, the background falls into shadow". Phrases: "soft morning window light from the left, warm
tones"; "dark room lit only by the cool glow of a laptop screen"; "golden hour backlight, warm rim light on her hair".

Colour arc (written only here): hook and problem cooler and harder (about 4:1, 4300 to 5600 K); the turn neutral;
the result warmer and softer (2:1, 3200 K or soft daylight), butterfly on the after reveal. Write `"arc"` per
location in the setups file and carry it with light, wardrobe and set dressing: before outfits muted and cool, after
outfits rich and warm. When the brief gives a problem scene warm light, carry the problem by contrast and wardrobe; a
shot_spec arc WARN may stay with the reason "the brief's light".
- Grade the world, never the skin; an extra shift on one shot stays subtle (about 10 percent saturation).
- 60-30-10: walls, then wardrobe and props, then the accent; the product is the smallest area with the strongest
  colour, never against its own colour.
- Product light: "soft diffused light on the bag, colours exactly as the reference". Light shows shape, never changes
  colours; the front with its whole label faces the camera, as in the reference (R24, product_and_policy.md 3, start
  text).

Finishing grade (R50, reference/benchmark.md): after picture lock the whole cut gets one grade, made with ffmpeg on the
finished clips (eq, curves, colorbalance), never on the skin alone:
- a warm bias (red minus blue about +20 to +45 in the mid tones), blacks lifted to a 2nd percentile of about 8 to 20,
  highlights rolled off so no face or window clips (98th percentile at or under about 235), saturation about 0.35 to
  0.50;
- the arc carried by brightness: the problem darker (mean brightness about 60 to 80), the solution brighter (about 90
  to 120); the colour arc of the light above stays, the grade keeps the whole cut on the warm side. A flashback is
  flatter with lifted blacks; an expert's or another world's scene darker and amber;
- the shots of one scene match within about 12 brightness and 10 warmth unless the light motivates the jump, judged
  on the arc sheet; arc_sheet.py lists the five largest jumps at hard cuts as MATCH lines for the eye (what fills a
  shot moves the numbers too), and the benchmark's own misses show what to look for: V4 02:05.9 +35, V3 23 to 30.

## 5. Performance
Editor, 4 Dec 2026: real faces, and the pain lands at betrayals, insults and humiliations (C20_TAILLE_DE came out
stoic because our words asked for it). Maša and the editor, 21 Dec 2026 (L490): emotions as in real life. People do not
cry non-stop or at every small thing; sadness, struggle and dissatisfaction show on the face, and tears are kept for
the one or two peaks of the ad that earn them (plan.json "tear_peaks"). A man almost never cries: his hurt shows in the
jaw, the eyes and the voice. preflight.py and emotion_check.py know a man by his line label (MAN, HUSBAND, FATHER, SON
...) or by "gender": "male" in plan.json "characters"; write it there when the label does not say.

- Every hit (insult, betrayal, humiliation, rejection, shocking reveal) gets a reaction readable on the face in one
  second with the sound off: the eyes, the mouth, the jaw, the breath, a look away. The after triumph reads as clearly.
- Real, not theatre: eyes, face, breath and voice. No grimaces, cartoon crying or arm-waving; the template's "No
  grimaces, no big gestures" means exactly this.
- The team checklist's "reactions are small and believable" holds for most moments; at a hit the reaction is still
  small and real, but it must read in one second (overrides.md O10).
- Composure shows the crack in small things: the chin, a swallow, a look away; eyes that fill belong to a peak.
- "Restraint by default, a whisper out-acts a shout" (the colleague's prompt-writer, public prompt skills) is our
  default too; the strongest version (tears, a breaking voice) is kept for the peaks (R21).

How each line is said (stage 6, in its row before the quote: 'At 03.00 Tom says, hurt and quiet: "..."'; the delivery
drives the voice and the face, R15):
- Attacker: cold, cutting; mocking; with a dismissive little laugh. Hurt answer: hurt; stunned; shaky; bitter; quiet
  and hurt; at a tear peak only: voice breaking, holding back tears, choked. Triumph: proud, glowing.
- Never flat words alone on a hurt line (quiet, controlled, flat, calm): give them the feeling under them (quiet and
  hurt, controlled and bitter). A man's hurt line keeps its crack in the breath and the voice, not in tears; for a man
  name the feeling, never "low" or "soft", which pulled his voice under his sample (models.md 2). A gasp or a small
  laugh is written as an action in the row, never inside the quote, and never in subtitles (start text).
- Service roles sound like a person in the moment ("a little awkward, lowering her voice"), never "businesslike".
  Over about 10 semitones (p10 to p90) on a short neutral line hints at an announcer read.

Prompt (stage 6): PERFORMANCE adds "Emotions are real and clearly readable on the faces, as people react in real
life: most of it in the eyes, the mouth and the breath; no theatrical crying, no grimaces, no big gestures", plus each
arc with its peak ("from tired and hopeful to shocked, then deeply hurt: her face falls, she swallows and looks away,
then a quiet, bitter anger"); tears are written only at a tear peak. "Calm" only for
the attacker. The reaction row: CU or MCU 85 mm, slightly high, 1.5 to 3 s, "the camera holds on her face", 2 to 4
visible actions in order.

| Emotion | Actions to write |
|---|---|
| Hurt | her face falls; her pressed lips quiver; she swallows hard; she looks away, then forces her eyes back up (her eyes fill only at a tear peak) |
| Betrayal, shock | her mouth falls open; she freezes for a beat; her breath goes fast and shallow; she takes a small step back |
| Humiliation | she looks away; her shoulders curl in; she blinks fast; she swallows (never "her face burns": it is drawn as a red, blotchy face, L279) |
| Anger through pain | her jaw clenches; her nostrils flare; her voice shakes (tears stand in her eyes only at a tear peak) |
| Breaking (a tear peak only) | a tear runs down her cheek; her face crumples, then she fights it; her hand goes to her mouth |
| The attacker | one corner of the mouth lifts; a slow look down and up; a cold half smile |
| The attacker after the hit (contrast) | a satisfied little nod; he leans back; she looks at her nails, bored; a smirk to the third person |
| Triumph | her eyes shine; a smile breaks; she stands taller |
| Moved (a listener at another's pain) | her face goes serious and still; her mouth relaxed and level, lips gently closed, the corners slightly down; her brows lift a little at the inner ends; her gaze softens with sadness; she swallows. No smile (editor, L514): never "eyes shine", "warm", "kind" or "soft with compassion" here |

Hands that hold something (a tray, a box, a baby) make no gestures in that shot: both hands stay on the object, and a
list or an emphasis is carried by the voice and the face (a small nod per item); for a listing line prefer an MCU with
the hands below the frame. A gesture the story needs comes only after the object is put down (editor, L449).

Realism words: "natural skin, living eyes"; at a tear peak "real tears, wet eyes with red rims". Not "rosy flush" or
"sparkling" (filter words). A stoic, blank or grimacing reaction at a hit is a visual fail, and so is crying where the
moment does not earn it or a man in tears outside a peak: try the edit (hold, another take's moment), then regenerate
with plainer or stronger physical wording (cap 2).

Voices (R14, editor 2026-12-28, L640): HappyWan gives each character its voice. CHARACTERS describes it by how it
sounds (age, warmth, pace, the accent by its sound, never a nationality or a negation) and as a natural person in a
studio-clean recording; nothing is cast or recorded in ElevenLabs. The editor approves each character's first speaking
clip by ear; from then on that clip's clean sample carries the voice (process.md 7, Voice chain). An older man sounds
mature, masculine and decisive; a transforming lead's voice is bright and appealing.

ElevenLabs casting, only for an ad still made with takes (L640): shortlist only professional (PVC) library voices in the market language, two or more per character, and
measure every existing preview first: voice_studio.py's defects (music, other voices, a steady tone, heavy noise,
clipping, a voice so high that it squeaks) exclude a voice, while its band and length limits only mark a preview to
hear first (as gates they removed all 33 suitable voices of one pool, L455). Never cast a voice sold as husky, raspy,
hoarse, gravelly or smoky: it crackled in every take, also after isolation; play the editor a short excerpt of each
newly cast voice from its first take before the full set is recorded (editor 2026-12-18, L431). Never rank by how dry or clean a preview is (that
puts narrator and advertising voices on top): an on-screen character is cast only from natural, conversational
voices. Keep pitch apart for characters who share scenes. For the transforming lead offer at least one bright,
appealing voice; the editor picks it over a lower, warmer one. An older man sounds mature, masculine and decisive, with
clear, clean diction, never generic or young (editor 2026-12-18).

Takes, only for an ad still made with takes (R16 before 2026-12-28): ElevenLabs v3 drops half sentences in long lines and swallows an interjection right after a tag like
[scoffs]: put [pause] inside long lines and write an interjection after a plain emotion tag. Transcribe every line with
cov under 0.9 on its own (medium model). Coffee 2.0 is always spoken "Coffee two point oh": check the last word of
every spoken name (product_and_policy.md 3). Hiss baked into a voice is not removed by ffmpeg afftdn; audio isolation
(voice_iso.py) removes it, so every take is cleaned before it becomes Audio 1 (L430). After every take measure each
speaker's pitch (take_pitch.py) against the same speaker's earlier takes, like with like: calm lines with calm lines,
hurt lines with hurt lines. A calm line more than 20 percent apart is re-recorded with plainer tags ("quiet, tired,
hurt", "flat", "guarded"); lines at a tear peak keep their crying or breaking tags (R15, R21). After the clips,
voice_continuity.py runs over the cut list (editor 2026-12-18, L307, L318).

A HappyWan voice made from its description alone can take the wrong accent for one speaker and the right one for another;
"a natural British accent" did not turn it. What did, in one try: the place and people named as English in FORMAT and
CHARACTERS ("an Englishwoman from London"), the accent written by its sounds in the voice line, "in her London accent"
beside the line in its row, and one word described as it is said there ("mum" with the short vowel of "cup"). The first
speaking clip of a speaker is short (the line alone, 4 s) and is measured on the voice alone (voice_restore.py --out,
accent_check.py, then the r in "your" or "car" with vowel_check.py) before the scene around it is paid for (L720).

## 6. Prompt fixes by problem (the toolbox)
Open before the pilot and every regeneration. Ideas from two public Seedance skills and the course, added inside the
template's blocks, never as a new structure. Say in one line when one drives a decision; record the result.

Tested on a pilot (C20_TAILLE S01_t6, all held): "the camera does not cut on its own", @image tags only in rows where
the person is in frame, short CHARACTERS lines with "100% matches @imageN", one camera side with screen-left and
screen-right looks, one light source with Kelvin, visible muscle actions, "objects have weight", "the frame holds only
the set and the named people". The model still cut 0.55 s early (0.9 s without the rule). preflight checks four lines.

| Problem | Try |
|---|---|
| A face drifts | short CHARACTERS line: age, role, state, unique features, what they hold, "100% matches the reference" (tested) |
| A person appears where they should not | their @image only in rows where they are in frame (tested) |
| The partner stands in a close shot whose row keeps them out of frame (their sheet is attached, or LAYOUT puts them behind the speaker), and the viewer sees a second man | that close shot as its own job: only the speaker's sheet, a clean frame of the approved shot before it as the opening frame, a background without an open doorway, not a word about the partner ("her eyes rest on one point close beside the lens", "the only person in the frame, from edge to edge"; untested wording). people_check.py counts the people of every shot after every clip; from a clip that has the fault keep only the clean shots (L485) |
| Extra cuts | "Cuts only at the specified points; the camera does not cut on its own." (tested) |
| Sides swap | LAYOUT: one camera side, each look from the camera (tested) |
| First frame wrong | describe frame one in the first row: who is where, holding what, looking where |
| One moment of a good clip fails | offer a short insert clip of it (price and ask; counts toward that cap) |
| Stiff acting | the visible muscle action; restraint only for everyday moments, at a hit strong and readable |
| Things float | "Objects have weight; the air in the room is still." (tested) |
| Crew in frame | "The frame holds only the set and the named people." (tested) |
| Extras mixed up | extras from one group image; write who they are not |
| Lens words ignored | field of view in degrees: 47 medium, 29 bust, 18 portrait (untested) |
| Melted hands, plastic skin | simple grips or a cut; "natural skin texture" |
| Hands reach for an object they should keep off | give the hands their own part of the frame in positive words ("the left hand works only in the left fifth of the frame; the middle three fifths show only ..."), and stop naming the object they must avoid; a place outside the frame cannot hold them (L211) |
| A hand-over of an object | the hands never touch (editor 2026-12-16): the giver carries it from below, the receiver grips its upright sides high up and lifts it off her palms, and she slides her hands out only after he holds it; the times of each phase in KEY PROP, and "holding hands, hands touching, interlocked fingers, the object changing size" in the negative prompt. After two failures the object is put down and picked up (editor 2026-12-18, L372, L422) |
| Slow-motion drift | "real-time speed, natural pace" (used in the recipe of the row below on close shots, L642) |
| A hard word comes out wrong (the video model re-voices the take) | in DIALOGUE, a pronunciation note without quotes (a word in quotes outside the quoted line gets spoken, start text): a tiny pause of 0.2 seconds just before the word cortisol, spoken as KOR-ti-sol, stress on KOR, calm pace. Phonetics only in that note, the quoted line keeps the spelling; no brisk pace in that note. Then check the word alone and for a doubled word (tested by a colleague on cortisol, belly, drainage, Rhodiola, Reishi; the phonetic note without the pause failed at a brisk pace). Numbers and the product name are written in the quote as spoken ("Coffee Two Point Oh"); the pouch print keeps its spelling in KEY PROP (L405, start text) |
| A clip must open exactly on a frame (continuity from the last clip, a fixed product hold) | pass the still as a reference image and write "The shot opens exactly on @imageN" (tested by a colleague; untested for us) |
| A product drifts, grows a handle or turns into paper | the lock line, the hold restated in every row, the five-digit hand line, no look-alike objects (product_and_policy.md 3, Product locks) |
| The prompt leans on another clip | each generation has no memory: never "as above", "previous clip/scene", scene or clip numbers; write the positions, outfits and props of this clip in full. A frame of an approved clip is fine when it is attached and named (@imageN). Internal cuts of the same clip may say "at each cut exactly where they were" (preflight checks) |
| A voice drifts between clips | compare it with voice_check.py and keep one voice source per character (start text); what each model ties a voice to: models.md 2 and 3 |
| Movement too fast or too slow | give speeds in km/h: "she walks at about 4 km/h", "the camera glides in at about 1 km/h" (untested) |
| A discovery or being-watched beat (she sees them through a doorway) | the observation pattern: an out-of-focus foreground edge over 20 to 30 percent of the frame (a door frame, a wall corner, a banister), a long lens (about 100 to 135 mm), the camera far back; the door itself stays fully open or closed (R12) (untested) |
| Colours drift or read flat | colour as material, light and role, never a list: "a cobalt silk dress catching the warm lamp light", not "she wears blue" (untested) |
| Faces look flat in drama beats | camera on the shadow side of the face (the key light on the far side of the face from the camera, short lighting); broad or butterfly light only for the after glow (untested) |
| A close shot reads as AI: a face that barely moves, a mouth that opens without shaping the words, a soft face before a sharp background | write the performance as a person talking ("her head moves a little with her words, her eyes go to the side and come back, she blinks, her lips form every word fully and the corners of her mouth move; real-time speed, natural pace", what she wants, one or two cues in time) and count the holding words out of the prompt (stays, still, relaxed, unhurried, closed, exactly); open a close single on a still from the person's clear portrait with the focus on the eyes and the background far out of focus, never on a crop of a wide; a hand that touches another person belongs in the shot that shows whose hand it is; measure with face_life.py against the footage or an approved clip (tested, C20_DUBAI_DE, editor 2026-12-28, L642, L638) |
| Faces look waxy or dead | "living eyes with catch-lights, visible breath, natural skin texture with pores" in PERFORMANCE; never "capillary flush" or "rosy flush" (filter words) (untested); the fine detail itself is capped by the 480p output (models.md 2, Picture) |

A close single inside a multi-shot clip is not held by HEADROOM alone when something of hers lies just under the frame,
her eyes drop, or the plate has a strong line at mid height (a clothes rail): the head comes back cut. Pass one still of
her in that setup, the eyes two fifths of the way down ("the shot opens exactly on"), keep hands and things below the
frame out of the row, and write "when she looks down, only her eyes go down" (L725).

A cupboard that closes on screen is one single door: name the hinge side, call the other half a fixed panel and every
neighbouring door closed and still from the first frame, and pass a start picture that shows it. A plain "open wall
cupboard" comes out double, and both doors shut when one is pushed (L748).

Positive phrasing (editor, 8 Dec 2026): our own lines name the state we want, not the action we do not want ("the full glasses stay untouched on the table", not "nobody drinks"; "the only products in frame are the bag and the silver cup", not "no other coffee"); the team template keeps its own wording, and tested exceptions stay (L30 "never walks down"). preflight warns; test T11 measures it.

Not for us: improving the script; positive phrasing inside the team template; voice descriptions (the voice is @audio1); camera, film,
lens or director names; video-to-video edits of a reference.

## 7. Rhythm, cutting and sound
- A shot changes only where the change underlines an action or a feeling: a blow and the reaction to it, a gesture with a
  prop, a character's turn, a move through the room; never only to keep the picture lively. A line without such a point
  stays in one shot with a slow push-in, also for 6 to 8 s (the rhythm WARN of preflight stays, with that reason). One
  setup per person until that person changes, tighter as the tension rises, back to the two-shot when an action involves
  both, the wide at the end of a location; a clip never opens on the person and size the clip before it ended on (editor, L420).
- Every cut changes size, angle, place or action; never the same SETUP twice in a row. Cut on stressed words; the
  product appears on its word. A person's getting up and the line said at its end stay in one shot (L530, process.md 8).
- Each shot is used once in an ad, product shots and a memory inside a later scene too: show another side or moment of the
  same thing, or a free move over the paid still of the place (still_move.py). A clip that needs two product inserts gets
  two different SETUPs: another side and background, another move, where the words allow it another content (the pouch
  and the cup, then the pouch with the gifts). repeat_check.py --lists on every rough cut (editor, L545).
- Pace by section (R49, reference/benchmark.md): median shots of 1.3 to 2.3 s in a conflict, 2.5 to 3.7 s in
  dialogue, 2 to 4 s a day in a montage and 2 s or less in the payoff. A row over about 7 s stalls (change size at a
  pause), except the one hold of 6 to 10 s on the key line of the turn, carried by a slow push-in or a walk.
- The speaker's row ends 0.5 s after the last word ("the next shot starts only after the last syllable", R20).
- Last words running up to about 0.6 s over a silent insert of a hand or the product are an L-cut, not an automatic
  regeneration: show it with the times and the priced options. Product and ingredient inserts the brief asks for while
  a character names them may run 1 to 2 s as voice-over cutaways, the speaker back for the line's last words (R20).
- The closing product voice-over is directed like the speaker's warmest scene line, said quietly to one friend, never "confident" or "clear" (that came
  back as "robotic, too much like an advert"), 0.4 to 0.7 s between its sentences; two or three readings go to the editor side by side before one
  goes into the film (C20_NEIGHBOUR_EN: the quiet, kind reading chosen).
- Pictures under a narrator block (the voice-over that opens or closes the ad): a shot of a person keeps the lips
  closed for its whole length, measured with face landmarks (lip gap over face height: closed about 0.01 or less,
  speech about 0.06; a gape or a broad smile reaches 0.06 to 0.13 and reads as a reaction). A clip's listening frames
  are not safe: HappyWan can move the wrong person's lips during another's line. Pick a replacement with
  scripts/usage_map.py <master> --skip A-B (tools.md, Voice-over), never from memory: first the plan's own closed-lips
  shots that never went in, then unused material with no version in the cut. Old takes of a scene in the cut, and a
  newer take that opens on the same frame, are the same shot again (C20 8:55, L536).
- Speaker changes in the edit (R49): the cut 0.05 to 0.3 s after the last word, the next line 0.1 to 0.4 s after the
  cut; a pre-lap of 0.1 to 0.3 s into the next speaker is fine. A line may run on over the listener's silent reaction
  for as long as the reaction is the point (R20; benchmark V2 00:19.9, the coach's ultimatum 6.3 s over the mother's
  face): plan one or two silent listening shots per dialogue scene, 2 to 6 s, "<Name> listens in silence, lips closed
  and still" (open on the test bench as T18 until it holds), never a moving mouth under another voice (L447), the listener
  alone in the frame or with only the speaker's hair and shoulder: her cheek in the foreground stays still under her own words
  (L669, WARN cheek). First ask whether the cut is needed at all: her own shot runs on when it carries a gesture or the
  feeling. In a clip that exists already, crop her out (at most 115 %, then look at the enlarged edge).
- Inside a scene a hard cut by default; smash cut for the hook and the turn; a match cut for the transformation (the
  after reveal in the same setup and pose as a before shot). A wordless beat of 2 to 5 s on a face at every turn and
  after the strongest hit, the music up 3 to 8 dB (R49); the pace pass keeps it (process.md 7).
- Between scenes one grammar per ad (R48, reference/benchmark.md), written at stage 1 in plan.json "transitions" as
  device, meaning, length and sound; at most two devices, every repeat identical:
  - a new place at the same time: a hard cut on an exit or an entrance (she leaves the frame, a door closes, an action
    crosses into the next place), the new place's sound starting on the cut (overrides.md O24); no whoosh;
  - a time jump: one short dip (5 to 7 frames out, 0 to 4 black, 5 to 15 in) or one light flash, with its time card
    (process.md 7) from the first frame after it, the music running through; a montage of days repeats the same device
    for every day and holds each day's card for the whole day;
  - a change of act or world (the turn, a flashback, an expert's scene): a dip of 0.33 s out, 4 black frames and about
    0.5 s in; the sound leads by 0.3 to 2.5 s (a drone under the last silent reaction, or the trigger line echoed about
    12 dB down into a flashback), a low hit lands on the first frame after, and the music cue changes in the black;
  - a whip only in a montage or at a breakout, made from the real frames with motion blur across the cut, never a
    mirrored edge, with the same whoosh and low hit every time.
  A clip that continues an action starts on the last frame of the clip before, with the same screen side, eyeline,
  hand and stage of the movement (editor 2026-12-17 and 2026-12-18, L411).

Cold open (L50; only when the strongest moment comes later, R29): move the hook line's shot to the front and end it on
a short freeze while her last syllable plays, with a boom; then the ad's time-jump device (R48) with its card into the
chronological start (benchmark V3: a light flash and "28 DAYS LATER"). The hook scene plays again
in full at its place in the story, right after the scene that leads to it, so the drama makes sense and the viewer who
stayed for the hook gets the whole moment and its aftermath; in the edit list the hook and the replay are two entries
of the same clip (editor, L159). Joins between clips follow R41 (process.md 7).

Effects and music (R31, reference/benchmark.md): at most one or two booms in the whole ad, on the biggest threat or reveal
(benchmark V4 01:00.4), each kept only where the beat misses something without it: after a hard line said in close-up the
pause, the face and the swell are enough (editor, L670; intercut.py asks for each accent's "why": WARN effect); a whoosh with a low hit only where the picture moves (a whip, a flash), the same every time;
nothing on hard cuts and dips; a drone only as the lead into a change of act; under the voices the place's own sound and
the sound of every insert and background action, both HappyWan's own, kept from the clips (R42). Music is one continuous bed per act (the problem
and the solution, as the script has them), about 20 dB under the voice and ducked only 1 to 3 dB, never out within the
act, also through a dip; under the problem part too it is warm, full and steady (soft felt piano in broken chords over a
warm string pad, one major key, about 70 BPM), never a dark drone, never sparse single notes with long silences (editor,
L513); its cue or key changes only at the turn; the beats are carried by swells of 3 to 8 dB in the
wordless gaps, a low layer at the reframe and a swell that resolves under the last line, never a tension drone under
hope. From the locked picture write a time-coded cue sheet (what the viewer feels at each beat, the swells and holds, the one
change at the turn, the spot effects, the room's texture, the transitions) and show it to the editor before any music or
effect is generated; a placeholder drone stays under a review cut only in a tense beat (L479). A short sketch under the pilot, the full music after picture lock, each priced and asked first (editor,
R31, L323). Freezes and a punch-in only on the one or two strongest hits (L489). Designed accents come from the clips' own sound or
drama-ad's sfx library; an el_sfx.py sound or ElevenLabs Music only when the editor has agreed to it for that item (editor
2026-12-30, L701). Sounds are kept in `sfx/` and listed in the edit list.

Tension is made with clean pitched sound, never noise: in a reveal, a silent reaction or a held look lay no rustle,
hiss, air, paper or cloth, even when the picture shows the action; use a heartbeat, a held low tone and a clean boom,
lifted into the range a phone plays. Measure the tense stretch before it goes out: next to nothing above 2 kHz and at
least a third of the energy between 200 Hz and 2 kHz (editor, L410).

Mix: the voice always wins. Every layer sits at the levels of process.md 7 (Levels), dipped around 2 to 5 kHz under
the words, never masking one. The voice sits mono in the centre, music and ambience wide. The team's -16 LUFS, true
peak at or below -1 dBTP, and no hole in the level (R50). The music resolves or fades with the last picture, never a
hard stop into silence. Check the final on a phone speaker.

## 8. Review by craft
Every clip after checklist 6 and every rough cut, one craft at a time:

| Craft | Check |
|---|---|
| Frame | right size, one focal point, nothing key at the right edge or bottom |
| Camera | one motivated move or none, no floating |
| Light, colour | a believable source on the same side as the other clips; the arc; natural skin; one grade across the cut (R50) |
| Continuity | the continuity sheet (blocking_template.md section 7) |
| Performance | every hit frozen: the pain reads in one second, sound off |
| Rhythm | cuts on words, no two similar shots in a row, a first frame where the conflict reads, the pace of each section (R49) |
| Sound | voice clear, few exact accents (R31), a wordless beat at the turn, no hole in the level (R50) |
| Transitions | one device per meaning, every repeat identical (R48) |
| Hook and hold | the three hold checks (section 1) |

1:1 and voices (R25, overrides.md O18): every subtitle sits inside 1:1 (21.9 to 78.1 percent of the height) and 4:5, or
is moved up before the clip is shown; a speaker's eyes or chin outside 1:1 (crop_check.py clips/<id>.mp4 1:1) is a
visual fail. Speakers' close shots are MCU (a speaker's CU only at an emotional peak and only when crop_check passes,
benchmark.md), singles MWS, generous headroom in FRAMING without
square or safe-zone words. voice_check.py: listen to any speaker over 12 percent and compare a character across clips;
measure each speaker's loudness and lift a quiet one with a voice-only gain (process.md 8).

## 9. The look of one ad (R46)
Default look (Maša and the editor, 2026-12-21, L491): a scene from a TV series filmed on location, as if someone shot
it: the natural light of the place, a mostly locked-off camera, natural acting and real reactions. The ad's own look
works inside it. "Cinematic" is never written in a prompt (overrides.md O23 replaces it in the template's LOOK line).

Where it comes from: how directors of photography work. They agree on a few rules for one film before the first shot,
give every choice a reason in the story, and let the picture change with the character. Their names never go into a
prompt (section 6); their reasons become our plan. Everything in this section is (untested) until its first ad is
recorded as a lesson.

**The thesis**, one sentence at stage 1: what the picture does to the lead, and how that turns.
- "The room presses on her until she decides; then she fills the frame."
- "Everyone looks past her until the reveal; then every look lands on her."
- "She is always seen through something until she speaks up; then nothing stands between her and the lens."

**Three to five rules** that follow from the thesis, at most one per lever, all inside sections 3 and 4:
| Lever | The question | For "the room presses on her" |
|---|---|---|
| Distance and lens | how near are we, and when does that change | before the turn 35 mm from across the room; after it 85 mm |
| Room in the frame | how much space is around her, where does she sit in it | before small and off-centre; after she fills the frame, centred |
| Light and shadow | which side is dark, and what stays dark | before the camera on the shadow side, 4:1; after 2:1, butterfly |
| Movement | what does the camera do to her | mostly it holds; before the turn it closes in once, at the hit; after it travels with her once (lead or tilt up) |
| Colour | which colour is hers after | muted cool rooms; the warm colour appears first on her after outfit |

**The break**: one rule is broken once, on purpose, at the turn or the reveal, with a means sections 3 and 4 allow:
the first warm light, the first time she is centred, the first shot that travels with her, the first long lens on her
face. One break only; a second one is a new rule.

**The pair**: one before shot and the after reveal share setup and pose (the match cut of section 7). Choose the
before shot at stage 1, so its setup exists when the after is planned. The payoff pair (R47, reference/benchmark.md):
when the script returns to the opening's situation, the payoff plays at the opening's place, in the same setup and
grade, with the behaviour reversed (benchmark V4: the same kitchen; V5: the same playground).

plan.json: `"look": {"thesis": "...", "rules": ["...", "...", "..."], "break": {"clip": "S07", "rule": 3, "how": "..."},
"pair": {"before": "S02 SETUP C", "after": "S09 SETUP C"}, "departs": "where it leaves the default arcs, and why"}`.

**What the model does by itself.** Left alone, a video model tends to light evenly, centre the person, beautify and
keep the camera slightly moving. So the rules name what it would not do: the shadow side, the off-centre place, the
dark part of the room, the locked-off hold (in positive words, section 6).

**Limits.** It is a phone ad at 480p: a dark frame must still read on a small screen, so a face keeps a lit side and
the eyes stay visible. The brief's light and places win (section 4, R11), the hook data wins the first three seconds
(section 1), and no banned move becomes allowed (section 3).

**Reading it back.**
- Per clip, after the craft review of section 8, one question: which rule of the look does this shot show? None
  means the shot is generic.
- Per cut: `scripts/arc_sheet.py out/<cut>.mp4 [--turn <seconds>]` writes one frame per shot in story order
  (`tmp/<name>_arc.png`) and measures brightness, warmth, colour and contrast per shot and for the parts before and
  after the turn. Look at the sheet with the sound off: does the thesis show in the pictures alone, is the break
  visible as a break, does the pair read as the same person? Its WARN only says that the measured direction runs
  against the colour arc of section 4; the eye decides.
- Test bench: light is the least proven part of this file. When a clip fits, offer T03 (shadow side), T08 (butterfly
  after) or T10 (colour as material) first (process.md 9).
