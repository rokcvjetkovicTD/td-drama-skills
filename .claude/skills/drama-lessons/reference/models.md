# Video models: which one, how its call looks, how it behaves

The model of an ad is in plan.json "video_model". General craft lives in craft.md; this file holds only what depends
on the model. Images stay on Seedream 5.5 for every ad.

## 1. Which model
- Every new ad is made on HappyWan (wan/happywan) at 480p since 2026-12-14 (editor, L281; overrides.md O1).
- An ad keeps the model it started on: an ad with approved Seedance clips is finished on Seedance; a new model starts
  with a new ad (L286).
- The stage card leaves out the lessons for the other model when it runs from the ad folder.

## 2. HappyWan
- The call: input.prompt plus input.media (reference_image up to 50, reference_audio up to 10 clips of 2 to 45 s, 45 s
  in total, inline data URLs allowed) and parameters (resolution 480P, ratio 9:16, duration 2 to 45, audio); a
  negative_prompt of up to 500 characters exists. References are named Image 1 and Audio 1 in the prompt (L281).
- The route: the task's house comfy.py takes HappyWan audio references and plans dialogue with `--dialogue`
  (start text, L338); a body of our own (its negative_prompt) is made from the template body with scripts/wan_body.py
  and sent with scripts/cc_comfy.py (R42, process.md 10).
- It re-performs the reference audio instead of playing it: the voices stay, but line starts drift 0.5 to 2.5 s from
  the storyboard times and a word ending can be lost; subtitles and cuts are timed on the words spoken in the clip, and
  the speech check runs on every clip (L284).
- Price: about 10.55 credits a second at 480p, a silent clip the same as one with sound (L445).

## 3. Seedance 2.5 (ads started on it)
- The call: the team's template (drama-ad reference/seedance_prompt_template.md), with our blocks and checks on top.
- It shifts speech later than the take: check speaker-on-screen against the clip's own word times (R22).
- A reference_audio must be at least 1.8 s long (shorter is refused before billing): give a short insert its line
  with a lead-in and tail (process.md 3).
- Price: about 0.105 USD a second at 480p (3.15 USD per 30 s clip) (process.md 1).
