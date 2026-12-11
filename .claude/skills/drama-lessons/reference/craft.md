# Craft: hook, characters, shots, light, performance, prompt fixes, rhythm, review

Built on 7 Dec 2026 from the course "Directing the Shot", the Hook and Hold Maxxing workshops, the team's Shot
Builder tool, two public Seedance prompt skills and our lessons (originals in `archive/`). It ranks below the
template, the decision log, the editor's exceptions and the rulebook in SKILL.md, and only adds wording inside the
template's blocks. Phrases marked (untested) go into a lesson after their first clip. Open only the section a step names.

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

## 2. Characters and the transformation
- Cast for our viewer, middle-aged mothers: real everyday people, never like an actor, a real person or a stock photo.
  New script, new characters. An invented full name must not belong to a public figure.
- Accessories in positive words ("plain earlobes without jewellery", "bare ring finger"): a negated item gets drawn.
- **The after sheet is the money shot** (editor, L62): a 10 out of 10 for her age, model-like, about 8 to 10 years
  younger, sculpted face, snatched jawline, very slim toned figure, polished glam hair and makeup, a figure-flattering
  outfit with a tasteful neckline, confident attitude. Check the logic of her life (no wedding ring after she filed for
  divorce). This is for the after sheet only; every other face stays everyday. In clips the change shows through face,
  hair, makeup, outfit, posture and confidence in MS and MCU, never body focus. It is not flagged at stage 1.
- **After recipe** (L23): only a tight face crop of the before sheet as identity (plus the layout image), and a fresh
  prompt: smiling large portrait, styled hair, makeup, glow, slim figure. The whole before sheet anchors the heavy
  body, flat hair, light and neutral face.
- **Overweight, never pregnant** (editor, L92): weight over the whole body (fuller face, soft double chin, thick neck,
  full upper arms, broad soft back, wide hips, love handles). The stomach is soft and wide, fullest low below the
  navel, sagging over the waistband, wider from the front than it sticks out from the side. Never "round", "firm",
  "sticks out", "bump" or "hard". Side views: a soft low roll sloping into the hips, not a high ball under the chest.
- **The mid look** (L11, L93): a gradual change gets before, mid and after sheets. Default mid: a Seedream edit of the
  approved before sheet as the only image; hips, thighs, back and the soft low stomach stay; only the face a little
  slimmer, the arms a little thinner, a new top. Never thin everywhere with the stomach unchanged (it read as
  pregnant). Option the editor may pick (L63): after a more glamorous redo, the earlier softer after becomes the mid.
- Wardrobe by story day (editor, L126): every new day of the story and every special activity (sport, sleep, party,
  cooking) gets its own outfit variant; scenes of the same day without one keep the outfit. Write the wardrobe table
  (day, clips, outfit per character) at stage 1 and make all variants at stage 2, before any clip, for every
  character who appears on more than one day.
- Other look changes (hair, glasses, an outfit variant) are edits of the existing sheet. Exact small details (a ring,
  a badge) get a close-up reference image and their colours in words.
- The three-panel sheet with an erased face clashes with Luka's sheet layout: only as an A/B test with a yes.

## 3. Shots
Frame height at the person (m) = distance (m) x 36 / focal length (mm) in our 9:16 frame. Distance sets perspective;
the lens only crops. shot_spec.py does the arithmetic and writes the SETUP lines.

| Size | Height | Prompt words | Lens | Use |
|---|---|---|---|---|
| WS | 3.2 m | wide shot, everyone in the room in frame | 28 mm | SETUP A, geography, endings |
| MWS | 1.8 m | medium wide shot | 35 mm | entrances, two people |
| MS | 1.0 m | medium shot | 50 mm | gestures, props in hands |
| MCU | 0.65 m | medium close-up, head and shoulders | 85 mm | the speaker |
| CU | 0.40 m | close-up of the face | 85 mm | peak emotion, the after look |
| INSERT | 0.25 m | insert close-up of <object> | 100 mm | product, hands, key prop |

- No extreme close-up or wide; a clip with a CU adds "close-up" to FRAMING's list of sizes. No body-part framing words.
- Under 35 mm closer than MS bends faces. Indoors, when a size needs more distance than the room has, take a wider lens.
- Depth of field: wide "deep focus, the room readable"; 40 to 50 mm "background slightly soft"; 65 mm and closer
  "background softly out of focus". Never "creamy bokeh": the room must stay recognisable.
- The template's LOOK ("shallow depth of field") and FRAMING sizes stay unchanged; shot_spec's SETUP line wins for its
  own shot (WS deep focus, CU, INSERT, 85 mm). Record the first result as a lesson.
- Angle: eye level by default ("camera at <Name>'s eye height"); slightly high ("camera slightly above ... looking
  slightly down") for the before lead under attack; slightly low for the after reveal and the antagonist's power. No
  bird's eye, worm's eye or dutch angle; top-down only for an INSERT of the preparation.

Staging, one rule: side by side needs MWS or wider, face to face in profile a WS. Stage a conversation on a shallow
diagonal, left to right at nearly the same depth, the lead a little nearer. Never one person straight behind the
other (blender_set.py then puts the lead's single on the far side, backlit). In MS and tighter use over-the-shoulder
(camera behind the listener, about 120 to 150 mm at 1.5 to 2 m) or singles; over-the-shoulder only for lines up to
about 3 s, because in one of four longer uses Seedance drew the shoulder as a third body and showed the speaker from
behind; long explanations alternate the single and the wide (L158). One standing and one sitting person never
share an MS or tighter. Each person keeps one screen side per location; nobody who speaks sits with the window behind.

Composition: one focal point per shot; the product wins it in its shot, with the gaze, hands and head turned to the
bag on its line. Centred for the product and the result, off-centre and tighter for the hook and the problem. One
foreground element in wide setups. Never prompt a safe zone; check the Meta interface areas in review.

Movement (editor 2026-12-08): the camera is cinematic and smooth. A held shot by default ("locked-off shot, static camera,
the frame perfectly steady"); on a dramatic beat one slow, motivated move per shot is welcome: a dolly push-in (a
realisation, a decision, a hit line), a dolly pull-back (loneliness, an ending), a sideways dolly move (a reveal, a
montage insert), a slow tilt or pan; walking: the camera glides alongside. shot_spec.py writes the wording (move:
push_in, pull_back, slide_left, slide_right, tilt_up, tilt_down, pan_left, pan_right, alongside) and repeats "the frame
perfectly steady"; name the move again in the storyboard row ("while the camera glides slowly towards her face").
A push-in starts one size wider than it ends (MCU to CU, never from a CU). Never: shake, handheld, "natural drift",
zoom, crane, arc around a person, slow motion. Two to three moves in a clip are enough; the rest are held shots.
After each clip shake_check.py on wide and medium shots, with a region that shows only the room: the jitter must stay near
0.1 px in held and in moving shots (a large drift is fine when the move is intended). Fix shake without generating:
steady_shots.py locks a held shot, or with a smoothing of 0.6 to 1.0 s keeps an intended move and removes only the
shake; then finish the clip again. Close-ups cannot be measured this way: judge them by eye. Freezes are made in the
edit. The template's "slight natural drift" in LOOK is replaced by "the frame perfectly steady" (editor, L156; preflight
warns).

| Beat | Setup |
|---|---|
| Opening | WS 28 mm, eye level, everyone in frame |
| The cruel line | MCU 85 mm on the speaker, over the listener's shoulder |
| The lead takes the hit | CU or MCU 85 mm, slightly high, 4:1 light |
| The after reveal | MS, then CU 85 mm, slightly low, soft 2:1 warm light |
| The product | INSERT 100 mm, front side, real size, soft light |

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
- Grade the world, never the skin; an extra shift in the edit stays subtle (about 10 percent saturation).
- 60-30-10: walls, then wardrobe and props, then the accent; the product is the smallest area with the strongest
  colour, never against its own colour.
- Product light: "soft diffused light on the bag, colours exactly as the reference". Light shows shape, never changes
  colours; the label faces away or stays soft.

## 5. Performance
Editor, 4 Dec 2026: heightened emotion, real faces, and the pain lands at betrayals, insults and humiliations.
C20_TAILLE_DE came out stoic because our words asked for it ("she does not cry", "cold and controlled", flat tags).

- Every hit (insult, betrayal, humiliation, rejection, shocking reveal) gets a strong reaction readable in one second
  with the sound off. The after triumph is just as big.
- Real, not theatre: eyes, face, breath and voice. No grimaces, cartoon crying or arm-waving; the template's "No
  grimaces, no big gestures" means exactly this.
- The team checklist's "reactions are small and believable" is for background and everyday moments. At a hit the
  editor's rule wins: strong, readable, real. Never cut this line.
- Composure still shows the crack: her chin trembles, her eyes fill.
- Generic prompt guides (the colleague's Seedance prompt-writer, public Seedance skills) say "restraint by default, a
  whisper out-acts a shout". That holds only for everyday moments; at our hits the editor's rule wins (R21).

Tags (stage 4; the take drives the face):
- Attacker: [cold, cutting], [mocking], [dismissive little laugh]. Hurt answer: [voice breaking], [holding back
  tears], [shaky breath], [choked], [fighting tears, angry]. Triumph: [laughing through tears], [proud, glowing].
- Never only flat tags on a hurt line ([quiet], [controlled], [flat], [calm]). Non-verbal tags ([gasps], [quiet sob])
  are not script words and never in subtitles. Re-record a flat take once before any video.
- Service roles sound like a person in the moment ("a little awkward, lowering her voice"), never "businesslike".
  Over about 10 semitones (p10 to p90) on a short neutral line hints at an announcer read.

Prompt (stage 6): PERFORMANCE adds "Emotions are strong, fully felt and clearly readable on the faces, like real
people in this moment; no theatrical crying, no grimaces, no big gestures", plus each arc with its peak ("from tired
and hopeful to shocked, then deeply hurt: tears she cannot hold back, then a broken, quiet anger"). "Calm" only for
the attacker. The reaction row: CU or MCU 85 mm, slightly high, 1.5 to 3 s, "the camera holds on her face", 2 to 4
visible actions in order.

| Emotion | Actions to write |
|---|---|
| Hurt | her eyes fill with tears; her chin trembles; her pressed lips quiver; she swallows hard; she forces her eyes back up |
| Betrayal, shock | her mouth falls open; she freezes for a beat; her breath goes fast and shallow; she takes a small step back |
| Humiliation | her face burns; she looks away; her shoulders curl in; she blinks fast |
| Anger through pain | her jaw clenches; tears stand in her eyes; her voice shakes |
| Breaking | a tear runs down her cheek; her face crumples, then she fights it; her hand goes to her mouth |
| The attacker | one corner of the mouth lifts; a slow look down and up; a cold half smile |
| The attacker after the hit (contrast) | a satisfied little nod; he leans back; she looks at her nails, bored; a smirk to the third person |
| Triumph | her eyes shine; a smile breaks through tears; she stands taller |

Realism words: "real tears, wet eyes with red rims, natural skin". Not "rosy flush" or "sparkling" (filter words).
A stoic, flat or grimacing reaction at a hit is a visual fail: try the edit (hold, push-in, another take's moment),
then regenerate with stronger physical wording (cap 2).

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
| Slow-motion drift | "real-time speed, natural pace" |
| A hard word comes out wrong (Seedance re-voices) | in DIALOGUE: "A tiny pause of 0.2 seconds just before "<word>", then "<word>" spoken as <PHO-ne-tic>, stress on <syllable>, calm pace." Phonetics only in that sentence, the quoted line keeps the spelling; no brisk pace in that sentence. Then check the word alone and for a doubled word (tested by a colleague on cortisol, belly, drainage, Rhodiola, Reishi; the phonetic note without the pause failed at a brisk pace) |
| A clip must open exactly on a frame (continuity from the last clip, a fixed product hold) | pass the still as a reference image and write "The shot opens exactly on @imageN" (tested by a colleague; untested for us) |
| A product drifts, grows a handle or turns into paper | the lock line, the hold restated in every row, the five-digit hand line, no look-alike objects (product_and_policy.md 3, Product locks) |
| The prompt leans on another clip | each generation has no memory: never "as above", "previous clip/scene", scene or clip numbers; write the positions, outfits and props of this clip in full. A frame of an approved clip is fine when it is attached and named (@imageN). Internal cuts of the same clip may say "at each cut exactly where they were" (preflight checks) |
| A voice drifts between clips | Seedance 2.5 ties the voice to the character sheet it sees: pass the very same sheet file (same path, never a re-saved copy) for that character in every clip (a colleague's prompt-writer skill; untested for us, compare with voice_check.py) |
| Movement too fast or too slow | give speeds in km/h: "she walks at about 4 km/h", "the camera glides in at about 1 km/h" (untested) |
| A discovery or being-watched beat (she sees them through a doorway) | the observation pattern: an out-of-focus foreground edge over 20 to 30 percent of the frame (a door frame, a wall corner, a banister), a long lens (about 100 to 135 mm), the camera far back; the door itself stays fully open or closed (R12) (untested) |
| Colours drift or read flat | colour as material, light and role, never a list: "a cobalt silk dress catching the warm lamp light", not "she wears blue" (untested) |
| Faces look flat in drama beats | camera on the shadow side of the face (the key light on the far side of the face from the camera, short lighting); broad or butterfly light only for the after glow (untested) |
| Faces look waxy or dead | "living eyes with catch-lights, visible breath, natural skin texture with pores" in PERFORMANCE; never "capillary flush" or "rosy flush" (filter words) (untested) |

Positive phrasing (editor, 8 Dec 2026): our own lines name the state we want, not the action we do not want ("the full glasses stay untouched on the table", not "nobody drinks"; "the only products in frame are the bag and the silver cup", not "no other coffee"); the team template keeps its own wording, and tested exceptions stay (L30 "never walks down"). preflight warns; test T11 measures it.

Not for us: improving the script; positive phrasing inside the team template; voice descriptions (the voice is @audio1); camera, film,
lens or director names; video-to-video edits of a reference.

## 7. Rhythm, cutting and sound
- Every cut changes size, angle, place or action; never the same SETUP twice in a row. Cut on stressed words; the
  product appears on its word.
- Short shots at the hook, longer holds on the product and the end. A row over about 7 s stalls: change size at a pause.
- Hard cut by default; smash cut for the hook and the turn; a match cut for the transformation (the after reveal in the
  same setup and pose as a before shot); J and L cuts between scenes. A half-second silence before the turn.

Cold open (L50): move the hook line's shot to the front and end it on a short freeze while her last syllable plays,
with a boom sting; then a 4-frame white flash with a whoosh into the chronological start. The hook scene plays again
in full at its place in the story, right after the scene that leads to it, so the drama makes sense and the viewer who
stayed for the hook gets the whole moment and its aftermath; in the edit list the hook and the replay are two entries
of the same clip (editor, L159). Joins between clips follow R41 (process.md 7).

Effects: stings on reveals, cruel lines and decisions; whooshes only on cold-open and flash transitions; under tense
scenes a low drone or sound-effect bed, never music until a source is approved; push-ins, freezes and flash cuts made
in the edit. Sounds from drama-ad's el_sfx.py, kept in `sfx/`, listed in the edit list.

Mix: the voice always wins. The bed sits about 28 to 32 dB under the dialogue, dipped around 2 to 5 kHz, never masking
a word. The team's -16 LUFS, true peak at or below -1 dBTP. Check the final on a phone speaker.

## 8. Review by craft
Every clip after checklist 6 and every rough cut, one craft at a time:

| Craft | Check |
|---|---|
| Frame | right size, one focal point, nothing key at the right edge or bottom |
| Camera | one motivated move or none, no floating |
| Light, colour | a believable source on the same side as the other clips; the arc; natural skin |
| Continuity | the continuity sheet (blocking_template.md section 7) |
| Performance | every hit frozen: the pain reads in one second, sound off |
| Rhythm | cuts on words, no two similar shots in a row, a close first frame |
| Sound | voice clear, effects audible, a silence before the turn |
| Hook and hold | the three hold checks (section 1) |
