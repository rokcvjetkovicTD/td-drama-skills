# Performance: heightened, real emotion

Editor, 4 Dec 2026: emotions must be heightened to hold attention, the faces must stay realistic, and the pain must
really land at betrayals, insults and humiliations; not like C20_TAILLE_DE, where Maria reacted stoically.
Read at stage 1 (mark the hits), stage 4 (tags of the takes) and stage 6 (prompts); preflight and
`scripts/emotion_check.py` check it.

## 0. Why TAILLE came out stoic (so it never happens again)
Our own wording asked for it: the prompts said "she does not cry or shout" (3 clips), "cold and controlled" (3),
"takes it without a sound" (2), "Restrained, no crying", "barely moves"; Maria's audio tags were "quiet, controlled",
"flat, exhausted", "dry, tired". Seedance performs what the voice and the prompt give it: a flat take and restraint
words give a flat face.

## 1. The principle
- Drama ads run on emotion bigger than in a film: every hit (an insult, a betrayal, a humiliation, a rejection, a
  shocking reveal) gets a strong, immediate, clearly readable reaction. A viewer with the sound off must read the
  pain in the first second of the reaction shot. The after moments (relief, pride, triumph, joy) are just as big.
- Real, not theatrical: the emotion lives in the face, the eyes, the breath and the voice, with the muscle actions a
  real person shows. No grimaces, no cartoon crying, no open-mouth wailing, no arm-waving (the team template's "No
  grimaces, no big gestures" stays and means exactly this).
- The team checklist's "reactions are small and believable" applies to background and everyday moments. At a hit the
  editor's rule wins: strong, readable, real.
- Hiding it is still visible: if the script or brief says she keeps her composure, show the crack (she tries to hold
  it together, but her chin trembles and her eyes fill). Never write the composure without the crack.

## 2. Stage 1: mark the hits
Write `plan.json` `"hits": [<line numbers>]`: every line that hurts, betrays, humiliates, rejects or reveals something
shocking, and the lines of the after triumph. Also note per hit who takes it (the hurt character) and what the
reaction is (hurt, shock, humiliation, anger, relief).

## 3. Stage 4: the voice carries it (the take drives the face)
- The attacker's hit line: tags with contempt or cruelty that a real person would use: [cold, cutting], [mocking],
  [dismissive little laugh], [cruel, matter-of-fact].
- The hurt character's next line: audible pain, built into the tags: [voice breaking], [holding back tears],
  [shaky breath], [trembling], [choked], [hurt, barely a whisper], [fighting tears, angry]. Non-verbal reactions may
  be tagged inside her line ([gasps], [sharp breath], [quiet sob]): they are not script words and subtitles never
  show them (L1 holds).
- After triumph: [laughing through tears], [proud, glowing], [relieved, breathless].
- Avoid only-flat tags on a hurt line: [quiet], [controlled], [flat], [calm], [dry] alone. Mix them with a crack
  ([quiet, voice breaking]).
- Keep the team's default stability (decision log). If a take still sounds flat, re-record that line once with
  stronger tags before any video is made (a take costs cents; a flat clip costs a regeneration).
- `python3 "<this skill's folder>/scripts/emotion_check.py"` from the ad folder lists every hit with its tags and the
  answer's tags and warns where the pain is not audible. Run it before el_dialogue.py.

## 4. Stage 6: the prompt shows it
- PERFORMANCE: keep the team sentence and add the emotion: "Emotions are strong, fully felt and clearly readable on
  the faces, like real people in this moment; no theatrical crying, no grimaces, no big gestures." Write each
  character's arc with its peak: "Maria goes from tired and hopeful to shocked, then deeply hurt: tears she cannot hold
  back, then a broken, quiet anger."
- Never put restraint words on the hurt character at a hit: does not cry, no crying, without a sound, stoic,
  composed, restrained, controlled, barely moves, expressionless, blank face, unmoved, no reaction (preflight warns).
  "Calm" is fine for the attacker's cold cruelty and for the camera.
- The reaction gets its own row right after the hit line: CU or MCU of the hurt face (85 mm, slightly high angle,
  shot_grammar), 1.5 to 3 s, "the camera holds on her face", with 2 to 4 visible actions in order. A reaction cut
  inside a line stays short (L48); the full reaction comes after the line.
- Physical vocabulary (visible muscle actions, toolbox L32):
| Emotion | Actions to write |
|---|---|
| Hurt by an insult | her eyes widen, then fill with tears; her chin trembles; she presses her lips together and they quiver; she swallows hard; she looks down, then forces her eyes back up to him |
| Betrayal, shock | her mouth falls open; she freezes for a beat; her eyes dart between them; her breath goes fast and shallow; she grips the door frame; she takes a small step back |
| Humiliation | her face burns; she looks away; her shoulders curl in; she pulls her cardigan closed; she blinks fast to hold back tears |
| Anger through pain | her jaw clenches; her nostrils flare; tears stand in her eyes; her voice shakes; she breathes hard through her nose |
| Breaking | a tear runs down her cheek; her face crumples for a second, then she fights it; her hand goes to her mouth |
| The attacker | one corner of the mouth lifts; a slow look down and up; a cold half smile; he looks away, bored |
| Relief, triumph (after) | her eyes shine; a smile breaks through tears; her shoulders drop; she stands taller; she laughs softly |
- Realism words: "real tears, wet eyes with red rims, natural skin", "like a real person, unpolished".
  Avoid filter words (product_and_policy section 5): no "rosy flush", "throws her head back", "sparkling".

## 5. Edit
Hold the reaction (do not cut away when the face breaks); a slow digital push-in on the face and a short sting or a
half-second silence before the line lands (standing step 9, directing_craft section 6). Use the strongest frame of
the reaction for a cold open (L50).

## 6. Check (stage 7, every hit)
Freeze the reaction: is the pain readable in one second with the sound off, and does the voice carry it? A stoic or
flat reaction at a hit is a visual fail ("performance"): first try the edit (hold, push-in, the strongest moment, the
reaction from another take), then regenerate with stronger physical wording (cap 2). A grimace or cartoon crying is
also a fail.
