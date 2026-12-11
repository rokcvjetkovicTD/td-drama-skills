# Pass or fail checklists (run them before every stop, or approve on Luka's behalf in automatic mode)

Every item must pass. A failed item is fixed before the next stage. Record the result in progress.json
(`progress.py stage <stage> done "<checklist: all pass / what was fixed>"`).

## 1. Script analysis
- [ ] Language detected; `project.json` has `lang` (ISO code) and `ad_code` (`<CODE>_<LANG>_<YYYY-MM-DD>`).
- [ ] Every speaker label maps to one named character; every line is in lines.json and `parse_script.py show` reads right.
- [ ] Locations listed in story order, each with its line range, cast, time of day and the lead's outfit for that day.
- [ ] Fact list written (`facts.md`): every count, colour, object, who holds what, who is where, who has left.
  Each fact names the scene where it must be visible.
- [ ] Phone or off-screen voices marked.

## 2. Characters
- [ ] One sheet per character in the layout of `assets/layout/character_sheet_layout_reference.png`.
- [ ] Age, gender, nationality and body type match the script; faces look like real people, not models.
- [ ] Same person in all views of a sheet (face, hair, outfit).
- [ ] Transforming lead: Before and After are clearly the same person; After looks younger and more attractive.
- [ ] Saved in `sheets/` as `<Name>[_before|_after].png`, listed in plan.json.

## 3. Locations
- [ ] One establishing still per location: photoreal, empty of people, no readable text.
- [ ] Shows the LAYOUT objects and the KEY PROPS with the exact counts from the fact list.

## 4. Voices
- [ ] Native speakers of the script language; accents only for characters who are foreign in the story.
- [ ] Age and gender fit the sheet; no two characters share a voice.
- [ ] Audition line is clear (the speech recogniser reads it back correctly).

## 5. Dialogue takes and scene plan
- [ ] One take per location, eleven_v3; every line aligned (cov near 1.00, none 0).
- [ ] Emotional tags fit the scene; small human reactions present (sighs, breaths, hesitations).
- [ ] Numbers and brand spoken in full ("Coffee Two Point Oh").
- [ ] Clips cut only between lines; each clip at most 30 s; split long locations at a natural turn
  (a new question, a change of topic).
- [ ] Each clip's audio has a lead-in (0.3 to 0.6 s) and a tail long enough for its behaviour beat.

## 6. Each clip (after generation)
Speech (`qa_gate.py`; up to 2 speech regenerations, then word swaps):
- [ ] SPEECH OK: every word as in the script, clear, nothing added, nothing missing.
- [ ] No blurred or run-together words. When the gate is unsure, transcribe that moment on its own.

Picture (up to 2 visual regenerations, then report):
- [ ] Same people as the sheets; positions never swap (left stays left).
- [ ] The speaker's mouth moves with the words; nobody else talks.
- [ ] Outfits, room and LAYOUT identical to the other clips of this location; the clip starts where the previous
  clip of this location ended.
- [ ] Every fact from the fact list for this scene is visible and correct (counts, colours, props).
- [ ] People behave like real people:
  - they finish actions;
  - nobody leaves mid-line;
  - staff never touch customers;
  - reactions are small and believable.
- [ ] 4:5 check (`crop_check.py`): no SPEAKER has eyes or chin cut in the 4:5 crop. A cut non-speaker goes in the report.
- [ ] No readable text, logos or garbled lettering on props in close-up.

Subtitles:
- [ ] Words exactly from the script.
- [ ] Shown while spoken.
- [ ] Never on a mouth; just under the speaker's mouth.
- [ ] Max 2 lines of 42 characters.

## 7. Rough cut and final cut
- [ ] Cuts follow the editing rules: no same-person-to-same-person cuts, no dead air, held emotional ends.
- [ ] Room tone continuous inside a location; the next location's sound leads its picture cut.
- [ ] Every action that makes a sound has its effect.
- [ ] Loudness about -16 LUFS; no clicks at joins.
- [ ] Watched start to end as a viewer: the story is clear, nothing illogical, nothing a viewer would notice.
- [ ] Standing rules hold in every on-screen text and report (no em dashes, no urgency wording).

## R. Reference (remix mode only)
- [ ] `ref/breakdown.md` lists every reference scene, place and person type; no facial details, no actor names,
  no brand, product, logo or on-screen text noted for use.
- [ ] `ref_map.py check` says MAP OK: every script line is follow or own, every follow line names a reference scene.
- [ ] No reference frame of a person was passed to any generation; location stills are new rooms in a similar style,
  not copies, with no text or logos.
- [ ] Own scenes: same characters, outfits, voices and visual style as the follow scenes; the place and time make sense
  after the previous scene.
