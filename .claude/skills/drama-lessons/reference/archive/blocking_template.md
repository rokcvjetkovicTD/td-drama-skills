# Location plan: space, cameras, movement, shots (one file per location visit)

Write `blocking/<Lxx>.md` in the ad folder before the first prompt of that location (standing step 5 in SKILL.md).
Every clip prompt of the location then copies the same LAYOUT, camera side, light line and setup names, so the room,
the people and the shots stay the same from clip to clip. Left and right are always from the camera.

## 1. Floor plan (top view, as seen in the location still)
A small ASCII map: walls, doors, windows, furniture, stairs, the light source, and where each person is.
```
        [window, dark]            N = the wall facing the camera in the still
   +--------------------------+
   | lamp L        bookshelf  |
   |  (ARMCHAIR)   [TABLE]  (SOFA)   lamp R = key light 3200K
   |   Maria  ------------  Thomas   <- line of action
   |                          |
   +-----------door-----------+
          cameras stay on this (south) side
```

## 2. Line of action and camera side
- The line between the people who talk, and the one side all cameras stay on ("all cameras south of the line").
- Who is screen-left and screen-right for the whole location, and where each person looks (screen-left, screen-right).

## 3. People: start, movement, end
- Start position of each person (sitting, standing, what they hold).
- Every movement as a path with direction relative to the camera (lesson L30): enters from the hall door, walks
  towards the camera, sits down in the armchair; climbs the stairs away from the camera.
- End position at the last clip of the location (the next location may continue from it).

## 4. Camera setups (named, reused identically; calculated by shot_spec.py, standing step 14)
With the room, furniture and people's positions added to the setups file, `blender_set.py` builds the set and renders
every setup (team_process.md section 9); its views replace the ASCII floor plan for checking.
Write `blocking/<Lxx>_setups.json` (sizes, lens, angle, who is in frame, sides, light; format in the header of
`scripts/shot_spec.py`, rules in `reference/shot_grammar.md`), run shot_spec.py and paste its table here. Example:

| Setup | Size and who | Lens, distance, field of view (v x h) | Angle | Move | Faces in 9:16 (from the top) |
|---|---|---|---|---|---|
| A | WS, Maria, Thomas | 28 mm, 2.5 m, 66 x 40 deg | eye | static | both in frame, eyes near the middle |
| B | MCU, Maria, over Thomas | 85 mm, 1.5 m, 24 x 14 deg | eye | static | Maria eyes 30% mouth 39% chin 47% |
| C | MCU, Thomas, over Maria | 85 mm, 1.5 m, 24 x 14 deg | slightly low | static | Thomas eyes 30% mouth 39% chin 47% |
| D | INSERT, the coffee bag | 100 mm, 0.7 m | - | static | - |

Fix every shot_spec WARN before the first prompt: two people side by side in a tight vertical frame, mixed standing
and sitting in one tight frame, a speaker outside 4:5, subtitles that cannot fit under the mouth inside 1:1, a wide
lens on a face, a distance deeper than the room, a person changing screen side.
Copy shot_spec's SETUP lines word for word into FRAMING of every clip prompt of this location, and name the setup
in every storyboard row ("SETUP B"); the line already ends with "Identical framing every time SETUP B returns."

## 5. Light
One source, its side from the camera, the key angle, the colour temperature and the key-to-fill ratio (in the
setups file; shot_spec writes the LIGHT line), repeated word for word in LOOK in every clip prompt of the location.
Before scenes cooler and harder, after scenes warmer and softer (shot_grammar section 7).

## 6. Shot list per clip
For each clip: storyboard row -> setup -> who speaks -> the action. Check: speaker on screen for the whole line
(row ends 0.5 s after the last word, lesson L33), no cut from one setup of a person to another setup of the same person
across a clip boundary (drama-ad editing rule), every movement has a direction.

## 7. Continuity sheet (fill before reviewing the location's clips; directing_craft section 5)
| | S0x | S0y | ... |
|---|---|---|---|
| Outfit | | | |
| Hair | | | |
| Props and fill level (cup, bag, phone in which hand) | | | |
| Light direction | | | |
| Body state (sitting or standing, crying, holding) | | | |
| Screen direction of movement | | | |
Mark a cross where a clip differs; fix with a cut or an insert first, a regeneration last.
Also note the location's place in the colour arc (problem, turn, result) and the focal point of each setup.
