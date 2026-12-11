# Sound and edit (approved values)

## Order (decided)
1. Per clip: TV dialogue treatment on Seedance's own audio (`tvdialog.py`, inside `finish_clip.sh`).
2. In the edit: room tone and spot sound effects are layered on top, untreated, then the whole cut is set to -16 LUFS.

## TV dialogue treatment (`scripts/tvdialog.py <in> <out> -26`, never change the values)
High-pass 110 Hz (2nd order); peak EQ -3 dB at 230 Hz (Q 0.9); +2 dB at 2.3 kHz (Q 1.0); high shelf -2 dB at 9 kHz;
0.25 s synthetic darkened room tail (noise decay, low-passed at 4.5 kHz) mixed at -26 dB (about 5 percent; 10 percent was
too much, aecho sounded wrong); compressor threshold -26 dB, ratio 2.5, attack 15 ms, release 250 ms, makeup 2;
loudnorm I=-16, TP=-1.5, LRA=8.

## Sound effects (`scripts/el_sfx.py "<description>" <seconds> sfx/<name>.mp3`)
- Reuse `assets/sfx_library/` first when a location type matches (restaurant, kitchen, health shop, bedroom); copy the
  files you use into the ad folder's `sfx/`.
- Room tone per location: 22 s, "Quiet <place> ambience <time of day>, <2 to 3 concrete background sounds>, no music,
  no clear words". It loops automatically.
- Spot effects: 1 to 3 s, one action, close: a kettle pouring, a mug set down, a chair, a menu closing, footsteps
  leaving, a door chime, a tub taken off a shelf, a wardrobe door, pill jars rattling.
- Find the action moments on the clip's contact sheet or with single frames; place the effect on the action.

Levels (dB relative to the dialogue, set in the edit list):
- Room tone -22 (restaurant) to -25 (quiet bedroom).
- Actions in the foreground -14 to -18; small background details -19 to -24.
- Distant life (a laugh from another table, a till beep) -26 to -28.

## Edit (`scripts/assemble.py edl.json out/<AD_CODE>_RoughCut_vN.mp4`)
Edit list format: see `approved_examples/edl_roughcut_v4.json` (the approved cut).
- `clips`: file, in, out (seconds inside the finished clip), loc (location name).
- `rooms`: one room tone per location: `{"file": ..., "db": -22}` (`db` = level relative to the dialogue).
- `spots`: `{"clip": <index in clips>, "t": <seconds inside that clip>, "file": ..., "db": -14}`.

assemble.py does:
- hard picture cuts;
- 40 ms audio crossfades;
- continuous room tone across all clips of one location (no jump at 3a to 3b);
- the next location's sound starting 0.7 s before its picture cut, as in TV;
- -16 LUFS for the whole cut.

Editing rules (a professional TV drama editor):
- In points:
  - A new location opens with a 1.5 to 2.5 s establishing beat before the first word.
  - A continuing scene of the same location starts about 1 s before its first word, or right on its first breath.
  - Remove dead air before the first breath.
- Out points:
  - Mid-location clips end about 1 s after the last word.
  - The last clip of a location holds the emotional beat 1.4 to 2 s (a stunned look, a look out of the window,
    a person walking out), then cut.
  - No dead silence when the next scene follows.
- Never cut from a shot of one person to another shot of the same person. When a clip ends on a person's close-up
  and the next clip opens on the same person, end the first clip at its previous shot change (use the cut list from
  `ffmpeg -i <clip> -vf "select='gt(scene,0.28)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'`).
- An ending beat ("button": door closes, a look away) only where the script or the action implies one.
- A dramatic silence inside a single shot stays; cutting inside one shot makes a jump cut.

## Rough cut after every batch
- Assemble all scenes made so far with the edit list.
- Compress a copy for the preview player:
  `ffmpeg -i out/<AD_CODE>_RoughCut_v<N>.mp4 -c:v libx264 -crf 27 -preset slow -c:a aac -b:a 128k -movflags +faststart out/player/roughcut_v<N>.mp4`.
- Send both, and update the preview player (see SKILL.md, stage 9).
