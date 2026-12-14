# Animated dramas (3D animated feature-film look)

Read this when the brief, the winner we follow or the Command Center file name says the ad is animated (for example
"3D-Pixar" in the file name). Everything else in drama-lessons and drama-ad applies to both kinds of drama: money,
480p, Meta and policy, hits and performance, voices and takes, sync, flash frames, edit. Only what differs for the
animated look is written here (R43). Photoreal ads ignore this file.

First built on C20_DRESS_EN (11 Dec 2026), where the editor approved the lead's sheets with "odlicne so sarine
generacije, bravo, zapomni si to".

## 1. Style words
- Never "photorealistic", "unretouched", "pores", "cinematic realism": they pull the model back to photoreal.
- Use: "Stylised 3D animated feature-film character render in exactly the art style of reference image 2: soft
  subsurface skin, expressive eyes with soft catchlights, detailed hair strands and fabric weave, gentle natural
  asymmetry". Never name a studio or a film (a trademark and a likeness risk).
- The photoreal benchmark sets only the quality bar, not the style (L212).

## 2. Characters: the recipe that worked
1. **Faces first, 9:16:** one Seedream 5.5 1K still per character in a scene of the story (the place, its light,
   the whole person), all characters at once (about 0.02 USD each). The editor approves the faces on these.
2. **Sheets from the approved faces:** the team sheet layout as reference image 1 and the approved still as
   reference image 2, 2560x1440 through Command Center (cc_comfy.py, about 0.051 USD). The team sheet prompt's head
   stays (layout, 4 full-body views, 15 portraits, walking view, large portrait); "a completely NEW original person"
   becomes "the person of reference image 2"; the closing is the style words of section 1.
3. **The leads are dramatic (L216):** the before is a dramatic low (puffier cheeks, a soft double chin, heavy
   tired eyelids, dark shadows and bags under big sad glassy eyes, a dull sallow complexion, slightly frizzy hair,
   an exhausted hurt expression); the after and the friend who brings the solution are exaggerated, show-stopping
   beauty (big luminous eyes with long dark lashes and bright catchlights, high sculpted cheekbones, a snatched
   jawline, flawless glowing skin, full glossy lips, long thick glossy voluminous waves with highlights, a very slim
   toned figure, radiant proud posture). Side characters stay everyday faces.
4. **The after** from a tight crop of the before sheet's large portrait (identity) plus the layout, with a fresh
   prompt: "the SAME woman as the face in reference image 2 (same eyes, nose, freckles, hair colour), at her very
   best, looking about 10 years younger, an exaggerated, show-stopping beauty that turns every head, like the
   heroine of an animated film". The animated look keeps her recognisable with a much bigger change than photoreal.
5. **Mid and outfits are edits of the approved sheet** (only image, about 0.043 USD): "Edit the reference image.
   Keep EVERYTHING else exactly as it is: the layout, the background, the light, the face, the hair, the body,
   every pose and every portrait angle. Change ONLY the outfit, in every panel: ..." Seven of seven held in one pass.
6. **Overweight before (R8):** pear-shape words keep the front views right, but the 3D side profile can keep a
   forward dome even after two edits. When the clips show her from the shoulders up or in long loose knitwear, the
   editor accepts the sheet rather than paying for more edits.
7. A sexier after outfit (deep neckline, a slit) only when the editor chooses it against the Meta rule (L218).

## 3. Locations
- The Blender blockout becomes a master in the same animated style: "a stylised 3D animated feature-film set" in the
  set's style line and the master prompt, with the time of day and the visible light source (R10). Exteriors and
  small rooms as 9:16 setup images (L103).

## 4. Cloud sessions
- Seedream results reach a cloud session only through Command Center's file address, at about 20 KB/s: ask for
  `"output_format": "jpeg"` on sheets and stills (about 5 times smaller); keep PNG only where an edit needs it.

## 5. Subtitles (animated dramas only)
- Editor's choice for animated dramas (C20_DRESS_EN, 2026-12-14): the bold reference style, not the team's TV style.
  After finish_clip.sh run `scripts/subs_bold.py <clip_id>` (Montserrat Black 76 on 1080x1920, upper case, white with a
  thick black outline, 1 to 3 words per caption, centred at 66 percent of the height, a short pop), then
  `subs_11_check.py <clip_id> tmp/<clip_id>_bold.ass`. The TV version stays as clips/<id>_tv.mp4.
- Photoreal dramas keep the team's TV subtitles under the mouth (decision log).
