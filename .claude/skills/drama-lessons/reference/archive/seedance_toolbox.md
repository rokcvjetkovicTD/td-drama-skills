# Seedance toolbox (ideas to try, not rules)

Techniques taken from two public Higgsfield skills ("Seedance 2.5 Prompt Writer" and "Short Drama Screenwriter",
read 2026-12-03) and adapted to our pipeline: Comfy Router, 480p, 9:16, the scene audio as `@audio1`. Anything that
only works on Higgsfield (SOUL models, the ChatGPT plugin, Seedance making the voice itself, 4:3) is left out.

## Where this sits
- Lowest priority of everything we follow: money rules and 480p, standing rules, Luka's decision log, the editor's
  word, the drama-ad template and approved examples, lessons, and only then this file.
- It never replaces the template's fixed wording. A technique is added inside the template's existing blocks
  (CHARACTERS, STORYBOARD, RULES ...), never as a new prompt structure.
- Nothing here is tested on our ads yet unless a lesson id is named. When a technique drives a visible decision,
  tell the editor in one line ("I'm trying X from the toolbox, because Y").
- After the result: record it with `lesson.py add` (it worked, or it did not), citing "toolbox" in the evidence.
  A technique that worked moves into the lessons; this file is not edited for it.

## When to open it
- Before the pilot clip of an ad, and before every regeneration (lesson L22: fix what limits the result before
  spending a generation).
- When a clip or a sheet failed a check: find the problem in the table below.

## Fixes by problem

| Problem seen | Try this |
|---|---|
| A face drifts between shots or clips | Shorten that person's line in CHARACTERS to: age, role, current state, unique visible features, what they hold, "100% matches the reference". Long appearance text competes with the sheet. Keep the outfit of the day (decision log: outfit per day in the prompt). |
| A person appears in a shot where they should not be | Name each `@image` only in the storyboard rows where that person is in frame. A tag in a row pulls the person into that shot. |
| The model adds cuts we did not ask for | Add to RULES: "Cuts only at the specified points; the camera does not cut on its own." |
| Characters swap sides or the eyeline jumps | Add to LAYOUT one camera side for the whole location ("all cameras stay on the window side of the line between Sabine and Michael") and each person's look direction from the camera ("Sabine looks screen-right"). Left and right are always from the camera. |
| A returning shot comes back framed differently | In STORYBOARD give that shot a name and write "identical framing every time it returns". |
| The first frame starts empty or with the wrong person | Describe frame one in the first STORYBOARD row: who is where (left, centre, right), what they hold, where they look. |
| Only one moment of an otherwise good clip fails (a fall, a hand, a prop) | Offer the editor a short insert clip of just that moment (a new generation: price and ask) to cut into the clip, instead of regenerating the whole clip. Counts toward the regeneration cap of that reason. |
| Stiff or labelled acting ("she is sad") | Write the visible muscle action: "her eyes drop to the table, jaw tightens, she swallows once before answering". Restraint by default. |
| Floating hair, fabric or papers | Add a PHYSICS-style line to RULES: "Objects have weight; the air in the room is still." |
| Studio gear or a crew member in frame | Add to RULES: "The frame holds only the set and the named people." |
| Background people get mixed up with a named character | Take extras from one group reference image and write who they are not ("the waitress is never one of the guests"). |
| Light changes between cuts | Name one light source and its direction for the location and repeat it word for word in every clip there; optionally a white balance in Kelvin (3200K warm interior, 5600K daylight). |
| Lens words are ignored | Give shot sizes as field of view in degrees: 47 (neutral medium), 29 (dialogue bust), 18 (close portrait). Keep the template's framing limits (no extreme close-ups). |

## Sheets and images (with conflicts marked)
- **Three-panel sheet with the front face erased** (full body front with a blank face oval, full body back, one
  large portrait, grey background): the Higgsfield reason is that a sheet with many faces lets the video model take
  the face from a different panel per shot. CONFLICT: our sheet layout is Luka's decision (decision log
  "Characters"). Use only as an A/B test with the editor's yes, on one character, never as the default.
- **A changed look as an edit of the first sheet:** fine for small changes (hair down, glasses off, a jacket off).
  CONFLICT for body transformations: lesson L23 showed that the whole before sheet pulls the after look back to the
  heavy body and flat hair; there use only a face crop as the identity reference, as L23 says.
- **Small details that must be exact** (jewellery, a ring, a badge): one close-up image as an extra reference when
  making the sheet. Write critical colours and details in words too, because the model can drop them.
- **A location used for only one short scene:** no own still needed; pass the main location still as a style
  reference and describe the new room in words. Saves one image generation. Check lesson L26 (same house) first.
- **Character names:** check that an invented full name does not belong to a real public figure; rename if it does.

## Pacing ideas (only where the script and the scene audio allow it)
- Before a key character's face appears, build it: from behind, then clothes, hands, eyes, then the face.
- Lines start while people are still moving; no dead pause between a gesture and a line. Our timing comes from the
  scene audio, so this applies to actions placed around the lines in STORYBOARD, never to the audio itself.

## Not for us
- Writing or improving the script (lesson L1: the Command Center script is used as delivered).
- Prompts with "positive phrasing only": the template's fixed negatives (lip-sync, no music, no text) stay as they are.
- Voice description in the prompt to keep a voice: our voice comes from `@audio1`.
- Camera, film or lens brand names, director names.
- Video-to-video edits of a reference video (remix never passes the reference video to a generation).
