# Location plan: space, cameras, movement, shots (one file per location visit)

Write `blocking/<Lxx>.md` in the ad folder from this template at stage 2, before the stills of that location, and
refine it at stage 5 with the clip times (standing step 4). Every clip prompt of the location copies the same LAYOUT,
camera side, LIGHT line and setup names. Left and right are always from the camera.

## 1. Floor plan (top view)
A small ASCII map: walls, doors, windows, furniture, stairs, the light source the brief names, and each person.
Once blender_set.py has built the set, its views replace the map for checking.
```
        [window, dark]            N = the wall facing the camera
   +--------------------------+
   | lamp L        bookshelf  |
   |  (ARMCHAIR)   [TABLE]  (SOFA)   lamp R = key light 3200K
   |   Maria  ------------  Thomas   <- line of action
   |                          |
   +-----------door-----------+
          cameras stay on this (south) side
```

## 2. Line of action and camera side
- The line between the people who talk, and the one side all cameras stay on.
- Who is screen-left and screen-right for the whole location, and where each person looks.
- The depth order of everyone (who is nearer the camera, who behind); it never changes (R19).

## 3. People: start, movement, end
- Start position (sitting, standing, what they hold), and the end position at the location's last clip.
- Every movement as a path with its direction from the camera: enters from the hall door, walks towards the camera,
  sits down in the armchair; climbs the stairs away from the camera.

## 4. Camera setups (named, reused identically)
Write `blocking/<Lxx>_setups.json` (format in the header of `scripts/shot_spec.py`, rules in craft.md section 3),
run shot_spec.py and paste its table here. Example:

| Setup | Size and who | Lens, distance | Angle | Move | Faces in 9:16 (from the top) |
|---|---|---|---|---|---|
| A | WS, Maria, Thomas | 28 mm, 2.5 m | eye | push_in | both in frame |
| B | MCU, Maria, over Thomas | 85 mm, 1.5 m | slightly high | push_in_fast | eyes 30%, mouth 39% |
| C | MCU, Thomas, over Maria | 85 mm, 1.5 m | slightly low | static (named hold) | eyes 30%, mouth 39% |
| D | MS, the cup, then Maria | 85 mm, 2.4 m | eye | rack_focus | eyes 28%, mouth 33% |
| E | INSERT, the coffee bag | 100 mm, 0.7 m | eye | slide_right | none |

Choose each setup's lens and camera intention from its beat (R44, craft.md section 3): what should the viewer feel
here? Most setups hold; a move only where it adds meaning. Write the movement arc of the location in one line:
"problem: held shots, one slow push-in on the hit; the lead small in B and A".

Copy the SETUP lines word for word into FRAMING and name the setup in every storyboard row ("SETUP B").

## 5. Light
One source from the brief, its side from the camera, key angle, Kelvin and ratio (in the setups file; shot_spec
writes the LIGHT line, copied word for word into LOOK). The location's place in the colour arc: craft.md section 4.

## 6. Shot list per clip
For each clip: storyboard row, setup, who speaks, the action, and the camera intention with its motivation and
time ("from 06.10 the fast push-in on 'Du bist nichts', then it holds"). No cut from one setup of a person to another setup of
the same person across a clip boundary (drama-ad editing rule).

## 7. Continuity sheet (the only one; fill it before reviewing the location's clips)
| | S0x | S0y | ... |
|---|---|---|---|
| Outfit | | | |
| Hair | | | |
| Props and fill level (cup, bag, phone in which hand) | | | |
| Light direction | | | |
| Body state (sitting or standing, crying, holding) | | | |
| Positions and depth order | | | |
| Screen direction of movement | | | |

Mark a cross where a clip differs; fix with a cut, an insert or a word swap before a regeneration. A walk keeps its
screen direction across the cut; in a conversation one person looks screen-right, the other screen-left.
