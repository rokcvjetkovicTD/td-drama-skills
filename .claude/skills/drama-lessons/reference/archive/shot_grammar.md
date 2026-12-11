# Shot grammar: camera, lens, composition and light for drama ads

Source: the knowledge in the team's "Shot Builder 3D" tool (kept unchanged in `assets/shot_builder.html`),
adapted to the Seedance template, the decision log and our lessons. Added 4 Dec 2026 at the editor's request:
"ne spreminjaj orodja ampak uporabi kar je za nas vredno da lahko dvignemo kvaliteto dram".
It ranks below the template, the decision log and confirmed lessons, and only adds wording inside the template's
blocks (FRAMING, LOOK, STORYBOARD rows). `scripts/shot_spec.py` does the arithmetic; `preflight.py` checks the result.
The lens and angle wording is untested on Seedance: say in one line when it drives a pilot, and record the result
with `$L add prompts ...` (worked or did not), as with the toolbox.

## 1. Shot size is a distance, not a word
- Shot size = how tall the frame is at the person. In our 9:16 frame (full-frame equivalent, 36 mm tall):
  frame height at the subject (m) = distance (m) x 36 / focal length (mm).
- Distance decides perspective (how big the room is behind the face, how a nose bends); the lens only crops.
  The same SETUP must come back with the same size, lens and distance, so it is written as numbers once per
  location and copied word for word.

| Size | Frame height at the person | Prompt words | Lens | Use |
|---|---|---|---|---|
| WS | about 3.2 m | wide shot, everyone in the room in frame | 28 mm (24 to 32) | SETUP A, geography, openings, endings |
| MWS | about 1.8 m | medium wide shot | 35 mm (32 to 40) | entrances, two people staggered in depth |
| MS | about 1.0 m | medium shot | 50 mm (40 to 50) | dialogue with gestures, props in hands |
| MCU | about 0.65 m | medium close-up, head and shoulders | 85 mm (65 to 85) | the dialogue workhorse, the speaker |
| CU | about 0.40 m | close-up of the face | 85 mm (85 to 100) | peak emotion, the reveal, the after look |
| INSERT | about 0.25 m | insert close-up of <object> | 100 mm | product, hands, the KEY PROP |

- No extreme close-up (template) and no extreme wide. A CU is for single peak beats; when a clip uses one, add
  "close-up" to the FRAMING sentence's list of shot sizes for that clip.
- Never name a frame by body parts ("mid-thigh up", "waist up", "cowboy shot", "knees up"): filter words and Meta
  body focus (product_and_policy.md). Use the words in the table.

## 2. Lens and faces
- A lens under 35 mm closer than a medium shot bends the face (big nose, small ears, wide cheeks): never on a
  speaker's MCU or CU, never on the transformed lead's after look.
- 85 mm on an MCU or CU flatters faces and softens the background: the after look (L62), emotional beats, the
  speaker in dialogue.
- Interiors: when the distance a size needs is deeper than the room, take a wider lens, never more distance (the
  camera would stand behind the wall and the set reads as a stage).
- A long lens on a wide frame feels like a watcher far away: only when the story is about being watched.
- Depth of field words: wide lens and wide shot "deep focus, the room readable"; 40 to 50 mm "background slightly
  soft"; 65 mm and closer shots "background softly out of focus". Never "creamy bokeh" or "background melted away":
  the room must stay recognisable for continuity between clips.

## 3. Camera angle carries meaning
| Angle | Prompt words | Story job |
|---|---|---|
| eye level (default) | camera at <Name>'s eye height | neutral, we meet her as an equal |
| slightly high | camera slightly above <Name>'s eye height, looking slightly down | smaller, judged, humiliated: the before lead under attack |
| slightly low | camera slightly below <Name>'s eye height, looking slightly up | confidence and power: the after reveal, the antagonist's dominance |
No bird's-eye, worm's-eye or dutch angle: they break the calm TV look. One exception: a top-down INSERT of the
preparation (spoon, powder, warm water, stirring) or of hands with the product reads clean and graphic.
Light patterns for faces (butterfly for the after reveal, split for the problem), the colour arc and the rhythm of
cuts are in `directing_craft.md`.

## 4. Composition in a vertical frame
- A 9:16 frame is only 0.56 times as wide as it is tall. Two people side by side need about 1.15 m of width, so
  they fit only in a medium wide shot or wider; two people facing each other in profile need about 1.6 m, so a wide
  shot. In MS and tighter use over-the-shoulder, stagger them in depth (one nearer, one further back), or singles.
  Cramming two people into a tight vertical shot is a main cause of a speaker cut in 4:5 and of swapped positions.
- Lead room: a person looking screen-left stands on the right of the frame and the other way round. Looking into
  the near edge (short-sided) feels cornered and tense: only on purpose.
- One standing and one sitting person cannot share an MS or tighter: the standing head leaves the top or the
  sitting mouth falls below the subtitle band. Use singles or a wider shot.
- Keep each person on their screen side for the whole location (line of action, blocking section 2).
- Never ask for a face position in a prompt (template). `shot_spec.py` predicts where faces will land instead.

## 5. Crop and subtitle prediction
- 4:5 keeps 14.9 to 85.1 percent of the frame height, 1:1 keeps 21.9 to 78.1 percent.
- subs.py puts every subtitle just under the lowest visible mouth (3 percent gap, 3.4 percent per line). To stay
  inside 1:1 (standing step 7) the lowest visible mouth must sit above about 66 percent for two lines and 70 percent
  for one line.
- `shot_spec.py` estimates eyes, mouth and chin for every person in a setup from head geometry (top of the head to
  the eyes 0.12 m, mouth 0.18 m, chin 0.23 m; eye height standing 1.58 m, sitting 1.18 m), normal TV headroom for
  MS and tighter, and a level camera for MWS and WS. It warns when a speaker's eyes or chin fall outside 4:5, when a
  head leaves the frame, and when subtitles cannot fit under the mouth inside 1:1. Fix the setup before writing the
  prompt: it is free; a regeneration is not.

## 6. Camera movement
- Clip prompts: "static camera with slight natural drift" (template). When people walk: "the camera moves
  alongside at walking pace" (and the direction from the camera, L30).
- Push-ins, freezes and flash cuts are made in the edit (standing step 9). A digital push-in has no parallax and
  reads like a zoom: keep it slow and short.
- Never in a prompt: zoom, dolly zoom, crane, arc around, handheld or shaky camera, and never "tripod" or
  "phone stand" (filter): write "static camera".

## 7. Light (one source per location, toolbox)
Describe the source, its side from the camera, the key angle, the colour temperature and the key-to-fill ratio,
in one LIGHT line repeated word for word in LOOK in every clip of the location.
- Key angle: near the lens = flat and open (comedy, the after glow); about 45 degrees = Rembrandt light (the drama
  default); from the side (90 degrees) = split light, half the face in shadow (secret, conflict, inner split).
- Key-to-fill: up to 2.5:1 bright and soft (high key: safe, happy, the after scenes); 3 to 5:1 contrasty and
  dramatic (the default for conflict); over 6:1 low key with deep shadows (night, shame, a secret).
- Colour temperature: 1900 K candle, 2700 K warm table lamp, 3200 K tungsten, 4300 K mixed or office light,
  5600 K daylight, 6500 K overcast, 8000 K open shade.
- Night interiors are lit by visible practical lamps and never high key (it reads as artificial). Midday sun on a
  close shot outdoors gives hard shadows in the eye sockets: move into shade or overcast.
- The grade stays the template's (slightly desaturated warm): no noir, teal and orange or other looks from the tool.
- Let the light carry the transformation too: before scenes cooler and harder (4:1, 4300 to 5600 K), after scenes
  warmer and softer (2:1, 3200 K warm practicals or soft daylight). This supports L62 without a word of body focus.

## 8. Quick setups by story beat
| Beat | Setup |
|---|---|
| Opening, geography | WS 28 mm, eye level, everyone in frame (SETUP A) |
| The cruel line | MCU 85 mm on the speaker, eye level, over the listener's shoulder |
| The lead takes the hit | CU or MCU 85 mm on the lead, slightly high, dramatic 4:1 light |
| Realisation | CU 85 mm, held; a slow push-in added in the edit |
| The after reveal | MS, then CU 85 mm, slightly low, soft 2:1 warm light |
| The product | INSERT 100 mm, the bag front side, real size, soft light, no other brands |

## 9. Per location: setups file, shot_spec.py, prompt
1. Write `blocking/<Lxx>_setups.json` (format in the header of `scripts/shot_spec.py`) together with the blocking
   plan (standing step 5).
2. `python3 "<this skill's folder>/scripts/shot_spec.py" blocking/<Lxx>_setups.json` from the ad folder. It prints
   the setup table for `blocking/<Lxx>.md` section 4, one SETUP line per setup, the LIGHT line and WARN lines, and
   writes `blocking/<Lxx>_setups.out.json`. Fix every WARN or say in one line why it stays.
3. Copy the SETUP lines word for word into FRAMING (after the template sentence) and the LIGHT line into LOOK of
   every clip prompt of that location; every storyboard row names its setup ("SETUP B"). preflight.py checks it.

## 10. The tool itself (optional picture for the editor)
`assets/shot_builder.html` is the team's tool, unchanged. For a picture of a setup (guided mode, or when the editor
asks), serve it locally (a `.claude/launch.json` entry running `python3 -m http.server` on its folder, then
`preview_start`), run the `window.__sb.set({...})` object that `shot_spec.py --sb` prints, and take a screenshot of
the 2D view. Use the picture only. Never copy its prompt: it describes one shot instead of our storyboard and contains
"tripod", "mid-thigh up", film-look grades and camera names that break our rules. Known quirks: the camera body
choice does nothing (always full frame), and changing the format keeps the distance, so the shot size changes
(the --sb object sets format, lens and distance together).
