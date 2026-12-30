# Overrides: every team line this skill replaces

The team's skills (drama-ad, comfy-router) stay untouched. Where we work differently, the team line is quoted here
word for word with what we do instead, who decided it and when. "What wins" at the top of SKILL.md gives this file its
force: on how the ad is made, an entry here wins over the team's text; a replacement without an entry does not count.
The stage card (`scripts/stage.py <stage>`) prints the team's stage text with these lines marked, and
`scripts/lint_skill.py` warns when a quoted line no longer exists in the team's files (a new team version: review the
entry, keep it, change it or drop it).

Format (stage.py and lint read it): `## O<n>. <title> (stage <n> | stages <list>)`, then one `- Team:` line per quoted
team line (the file in backticks, the exact words in double quotes), `- We:` what we do, `- Who:` who decided and
when. `Luka:` says whether the team lead has seen it.

## O1. Video model: HappyWan for every new ad (stage 6)
- Team: `drama-ad/reference/seedance_prompt_template.md` "model: byteplus/dreamina-seedance-2-5-260628"
- Team: `drama-ad/reference/decision_log.md` "Seedance 2.5, omni_reference, draft (480p), 9:16, own audio"
- Team: `comfy-router/SKILL.md` "Defaults: video `seedance_2_5` (Seedance 2.5)"
- We: every new ad is made on HappyWan (wan/happywan) at 480p, except the Muse 2.0 test ad agreed with Maša; an ad
  keeps the model it started on. The prompt is still written in the template's blocks (R42, process.md 10, models.md).
- Who: editor 2026-12-14 (L281) and 2026-12-16 (L286); the start text's HAPPYWAN DIALOGUE; the Muse 2.0 test: Maša
  2026-12-21, adopted by the editor (L492). Luka: not recorded.

## O2. What the Command Center route makes (stages 0 and 6)
- Team: `drama-ad/SKILL.md` "silent clips from image references and 9:16 images only"
- Team: `drama-ad/reference/router_generation.md` "Clips have no sound and take image references only."
- Team: `comfy-router/SKILL.md` "A spoken, lip-synced drama clip cannot be made this way: say so to the user, do not work around it."
- We: the task's house comfy.py makes clips with sound and spoken clips in lip sync from a job's "audio"; a body it
  cannot express goes through the same address with scripts/cc_comfy.py (R42, process.md 10).
- Who: the start text (COMFY); L338 (2026-12-15). Luka: not recorded.

## O3. Images in other sizes (stage 2)
- Team: `drama-ad/reference/router_generation.md` "Images are 9:16 only"
- Team: `drama-ad/reference/router_generation.md` "The 16:9 character sheet layout (2560x1440) is not available"
- We: a landscape sheet, the 16:9 master (3840x2160) or any other size goes through the address directly with
  scripts/cc_comfy.py (R10, R42, L469).
- Who: the start text ("A landscape image or character sheet, another size or any input the model takes"). Luka: not
  recorded.

## O4. Locations: a Blender set, one or two wides, a background per setup (stages 2, 5 and 6)
- Team: `drama-ad/reference/decision_log.md` "One establishing still per location (2K since the Router move), then frames from the approved clips"
- Team: `drama-ad/SKILL.md` "Locations: one establishing still per location (2K, the image model's highest allowed)"
- Team: `drama-ad/reference/checklists.md` "One establishing still per location: photoreal, empty of people, no readable text."
- Team: `drama-ad/SKILL.md` "After the first approved clip of a location, use a wide frame from that clip instead of the still."
- Team: `drama-ad/reference/router_generation.md` "use it instead of the still for the later clips of that location"
- We: a Blender set and an empty photoreal wide per location, outdoors one per direction (R9, R10); every setup gets its
  own background, cut from the wide where the set says it lies (ref_crops.py), or its own still where the wide does not
  show it (R23); a close single's start frame comes from the person's sheet and the plate behind, never from
  the wide master (start text, process.md 3; test T12 closed); a later clip passes the end of the clip before it
  (R23).
- Who: editor (R9, R10; R23 2026-12-18); the start text. Luka: not recorded.

## O5. The after look (stage 2)
- Team: `drama-ad/reference/decision_log.md` "After younger and more attractive, clearly the same person"
- Team: `drama-ad/reference/character_sheet_prompt.md` "After (younger looking and more attractive, but clearly the same person"
- Team: `drama-ad/reference/checklists.md` "faces look like real people, not models"
- We: the after sheet is a striking 10 out of 10 for her age, clearly the same person, made from a tight face crop of
  the before sheet and a fresh prompt; the rivals are gorgeous too and the after lead outshines them; every other face
  stays everyday (R6, R7, craft.md 2).
- Who: editor (L62; L276 2026-12-15); kept against the start text's "an edit of the approved sheet" (L359,
  2026-12-16). Luka: not recorded.

## O6. Voices: HappyWan gives them, nothing is cast (stage 3)
- Team: `drama-ad/reference/voices_and_dialogue.md` "Audition each candidate with one of the character's most emotional lines"
- Team: `drama-ad/reference/checklists.md` "Audition line is clear (the speech recogniser reads it back correctly)."
- Team: `drama-ad/reference/checkpoints.md` "Show: one audition mp3 per character, with the voice name."
- Team: `drama-ad/SKILL.md` "search, audition, write `voices.json`"
- Team: `drama-ad/reference/decision_log.md` "ElevenLabs library, native speakers, matched to age, gender, nationality"
- We: no voice is cast, auditioned or recorded: HappyWan gives each character its voice from the description in
  CHARACTERS, the editor approves it by ear on the character's first speaking clip, and a clean sample of that clip
  carries it on (R14, process.md 7). An ad already made with takes keeps them to its end.
- Who: the start text (VOICE SELECTION: "Never generate an audition"); editor 2026-12-16 (R14) and 2026-12-28 (L610,
  L640). Luka: not recorded.

## O7. Dialogue: no takes, the lines in the prompt (stages 3 to 6)
- Team: `drama-ad/reference/decision_log.md` "One dialogue-mode take per location, eleven_v3"
- Team: `drama-ad/reference/voices_and_dialogue.md` "One take per location (all its lines in one emotional performance)"
- Team: `drama-ad/SKILL.md` "Write the spoken text with audio tags and small human reactions for every line"
- Team: `drama-ad/SKILL.md` "One take per location, take id = location id"
- Team: `drama-ad/SKILL.md` "`python3 "$SKILL/scripts/scene_cut.py" takes/<take>.mp3 <first> <last> <lead 0.3-0.6> <tail> scenes/<clip_id>.mp3`"
- Team: `drama-ad/reference/seedance_prompt_template.md` "@audio1 is the finished dialogue track."
- Team: `drama-ad/reference/seedance_prompt_template.md` "@audio1 is the exact and only dialogue."
- We: no take is recorded and no scene audio is cut: every line stands in its storyboard row with its time and how it is
  said (R15, R16), the clip's times are planned from the words (models.md 2), and the DIALOGUE block names each speaker
  and that speaker's sample instead of @audio1. The start text's ElevenLabs workflow is replaced by the editor's
  decision; its own words allow it ("Without ElevenLabs, ... agree on a local timing guide": the rows' times).
- Who: editor 2026-12-28 (L610, L640); before that the start text (one take per line, AICC lesson 1). Luka: not
  recorded.

## O8. Clip length (stage 5)
- Team: `drama-ad/SKILL.md` "aim for 18 to 28 s"
- We: the start text holds: a speaking clip about 15 s and 4 lines unless the editor's proven setup runs longer, a key
  line its own 4 to 6 s clip, 0.5 to 1 s of silence after the last word.
- Who: the start text (AICC lesson 3). Luka: not recorded.

## O9. A steady, intentional camera (stage 6)
- Team: `drama-ad/reference/seedance_prompt_template.md` "Calm camera{ with slight natural drift}, no zooms."
- We: "the frame perfectly steady" replaces the drift; the camera is locked off unless a move adds meaning to the beat
  (R44, craft.md 3).
- Who: editor (L156, 2026-12-08; R44, 2026-12-14); Maša and the editor 2026-12-21 (L489). Luka: not recorded.

## O10. Emotion at hits as in real life (stages 6 and 7)
- Team: `drama-ad/reference/checklists.md` "reactions are small and believable."
- We: reactions stay small and real, and at every hit they read on the face in one second with the sound off (the
  eyes, the mouth, the jaw, the breath); tears only at the ad's one or two tear peaks, on a man almost never (R21, R26,
  craft.md 5). The template's "No grimaces, no big gestures" stays.
- Who: editor (L87, 2026-12-04); Maša and the editor 2026-12-21 (L490). Luka: not recorded.

## O11. Repairing a wrong word (stage 7)
- Team: `drama-ad/reference/decision_log.md` "Regenerate with a stricter prompt; if it still fails, swap only that word (or the run-together words) with ElevenLabs"
- Team: `drama-ad/SKILL.md` "automatic mode swaps only the failed words from the best take"
- Team: `drama-ad/reference/checkpoints.md` "When the editor reports a speech problem: first regenerate with stricter wording; if it stays, swap only that word."
- Team: `drama-ad/SKILL.md` "ElevenLabs words are only for single-word or short-phrase swaps."
- Team: `drama-ad/reference/checklists.md` "up to 2 speech regenerations, then word swaps"
- We: repair before regenerating, in the start text's order: a cut; the word rebuilt from the speaker's own sounds in
  the same clip; a silent insert; a patch clip; a rewritten line once the editor approves it; a whole take last.
  Never ElevenLabs or take audio over a generated mouth; the team's wordpatch.py only for speech whose mouth is not on
  screen (R27, process.md 8).
- Who: editor (L59; L363, 2026-12-16); the start text (AICC lessons 7 and 19). Luka: L59 waits for his agreement.

## O12. The voice chain (stages 7 and 8)
- Team: `drama-ad/reference/sound_and_edit.md` "never change the values"
- Team: `drama-ad/reference/decision_log.md` "Exact values in sound_and_edit.md, room tail 5 percent"
- Team: `drama-ad/reference/sound_and_edit.md` "TV dialogue treatment on Seedance's own audio"
- Team: `drama-ad/SKILL.md` "(TV treatment, subtitles under the mouth, trim, 4:5 check, final speech check, contact sheet)"
- We: one voice chain per ad. Every ad starts on "restore": the clip's own voice brought back from its raw sound
  (voice_restore.py), without a compressor and without the TV treatment. Only the editor's ear changes it for an ad, to voice
  isolation and then one of clean_voice.py, close_mic.py or the team's TV treatment. The scene's bed is laid clean afterwards;
  finish_wan.sh does it (R45).
- Why: the TV treatment and close_mic.py both carry a compressor, and that lowered the voice of 12 of 12 kitchen clips
  (L604); on 25 clips the restored voice reads 7.8, the treated one 6.8, the ElevenLabs take 7.4.
- Who: editor (2026-12-28: 'Potrdi glas B' on C20_GIFTTAG_EN, also as the start of every ad, and 'Glasovi B' on
  C20_NEIGHBOUR_EN; "clean" chosen by ear on C20_OMA_DE, L611; before that 2026-12-16 and 2026-12-17: isolation, then one
  treatment, L351, L453). Luka: not recorded.

## O13. The product faces the camera (stage 6)
- Team: `drama-ad/reference/seedance_prompt_template.md` "label facing away or out of focus"
- We: every product exactly as its reference, the front side and whole label to the camera, at its real size (R24,
  R37, product_and_policy.md 3).
- Who: editor (R24); the start text (AICC lesson 17). Luka: not recorded.

## O14. Only the silver cup (stage 6)
- Team: `comfy-router/SKILL.md` "`@TUMBLER`"
- We: the black tumbler is retired; the only cup is the brushed silver, egg-shaped, handle-free Tasty Dose cup with
  its lock line (R24, product_and_policy.md 3). The start text's white mug does not apply (L362).
- Who: editor 2026-12-08 and 2026-12-16 (L362). Luka: not recorded.

## O15. No end card and no CTA (stages 8 and 10)
- Team: `drama-ad/SKILL.md` "End card (final cut only, only if the script has one)"
- Team: `drama-ad/reference/standing_rules.md` "a CTA in capital letters (end card)"
- We: no CTA video and no end card; the ad ends on its last clip (R32).
- Who: editor 2026-12-09. Luka: not recorded.

## O16. Rough cuts (stages 8 and 9)
- Team: `drama-ad/SKILL.md` "Preview player: first batch copy"
- Team: `drama-ad/reference/decision_log.md` "After every batch, all scenes so far, opened in the preview player"
- Team: `drama-ad/reference/checkpoints.md` "Show: the rough cut in the preview player (9:16, 4:5, 1:1) plus the separate clips."
- We: every rough cut is built with roughcut.py and reviewed as its labelled copy; the three placement views only when
  the editor asks; after every batch the scene goes out in sequence; in automatic mode a rough cut only at a milestone
  (R33, standing step 8, L382).
- Who: editor 2026-12-09 (R33). Luka: not recorded.

## O17. Automatic mode (stage 0)
- Team: `drama-ad/SKILL.md` "If the editor did not say, ask with AskUserQuestion (one question)"
- We: work in automatic mode without creative approvals; the price is still asked before every generation (R34).
- Who: editor (L88). Luka: not recorded.

## O18. Faces and subtitles inside 1:1 (stage 7)
- Team: `drama-ad/reference/decision_log.md` "9:16 first, 4:5 second; the 1:1 rule is dropped"
- Team: `drama-ad/reference/decision_log.md` "Script words, timed to the voice, TV style, just under the mouth, never on it"
- We: every speaker's face and every subtitle fits the 1:1 crop, checked after every clip; subtitles never on a
  mouth; prompts still carry no square or safe-zone words (R25).
- Who: editor 2026-12-14 (L238); the start text (AICC lesson 21). Luka: not recorded.

## O19. Urgency already in the script (stage 1)
- Team: `drama-ad/reference/standing_rules.md` "Never write urgency or scarcity phrasing"
- We: we never add urgency; urgency already in the Command Center script stays word for word and is flagged (R1).
- Who: editor (L28). Luka: not recorded.

## O20. The market's currency (stage 1)
- Team: `drama-ad/reference/standing_rules.md` "Prices with the € sign"
- We: prices in the market's own currency, as the script has them (R1).
- Who: editor (L78). Luka: not recorded.

## O22. How closely a remix follows the reference (stages 0 and 1)
- Team: `drama-ad/reference/decision_log.md` "Our own version of a reference ad from the editor's script, not a copy"
- Team: `drama-ad/reference/decision_log.md` "Our editing rules only; the reference's shot rhythm is not copied"
- We: how closely the shots follow the reference (the hook shot by shot, or more) is the editor's choice, asked once at
  stage 0 when the brief asks to follow the original; a reference person's frame or likeness, the actors' names and
  the reference's brand, product, logos and text are never taken (process.md 5, drama-ad Never).
- Who: editor 2026-12-17 (UK 2.5 S1, the hook shot by shot), 2026-12-18 (L379) and 2026-12-22 (PACK 34.75 S8: the
  reference's first three shots shot by shot, with its smashed glass, the rest our own version). Luka: not recorded.

## O23. The look line: a TV series, not cinematic (stage 6)
- Team: `drama-ad/reference/seedance_prompt_template.md` "Photorealistic, cinematic, shot on 35mm."
- We: LOOK opens "Photorealistic, like a scene from a TV series filmed on location, shot on 35mm."; the rest of the
  line stays, with "the frame perfectly steady" for the drift (O9). "Cinematic" is never written (craft.md 9).
- Who: Maša and the editor 2026-12-21 (L491). Luka: not recorded.

## O24. Sound at a cut between places (stage 8)
- Team: `drama-ad/reference/sound_and_edit.md` "the next location's sound starting 0.7 s before its picture cut, as in TV"
- We: a new place at the same time starts its sound on the picture cut; only a time jump or a change of act leads, by
  0.3 to 2.5 s (R48, craft.md 7, benchmark.md).
- Who: the editor 2026-12-21, the reference dramas as the benchmark (L500). Luka: not recorded.

## O25. In and out points at a change of speaker (stage 8)
- Team: `drama-ad/reference/sound_and_edit.md` "Mid-location clips end about 1 s after the last word."
- Team: `drama-ad/reference/sound_and_edit.md` "A continuing scene of the same location starts about 1 s before its first word, or right on its first breath."
- We: where the next clip opens on another speaker, the cut sits 0.05 to 0.3 s after the last word and the next line
  starts 0.1 to 0.4 s after the cut; a held end beat, the wordless beat of a turn (2 to 5 s) and a new location's
  establishing beat keep their length (R49, craft.md 7, process.md 7, benchmark.md).
- Who: the editor 2026-12-21, the reference dramas as the benchmark (L501). Luka: not recorded.

## O26. A scene's sound is HappyWan's own (stages 6 to 9)
- Team: `drama-ad/SKILL.md` "Room tone and spot effects for every location (`reference/sound_and_edit.md`): `assets/sfx_library` first, otherwise `el_sfx.py`."
- We: HappyWan makes the whole scene natively, its voices and its sound included, because one generation that carries the
  whole scene understands its context best. A place's bed and its foley are built from the clips' own sound, a designed
  accent comes from the clips or from the team's sfx library, and el_sfx.py (ElevenLabs) is used only when the editor
  has agreed to it for that item, like an ElevenLabs voice-over or ElevenLabs Music (R14, R31, R42, R45; models.md 2,
  Sound).
- Who: editor 2026-12-30 (L701). Luka: not recorded.
