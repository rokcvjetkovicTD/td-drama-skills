# Checkpoints: where you stop and what you ask the editor

At every stop:
1. Run your own checklist first (`checklists.md`) and fix what fails. Never show the editor something you know is wrong.
2. Show the result: open the files (`open <file>`) and give their paths; the preview player for rough cuts.
3. FIRST write one message listing what to look at, each check with one line on WHY. Keep it short
   and plain; the editor is busy and may not speak English natively.
4. THEN ask with AskUserQuestion: at most 4 questions per call, each with "Approve" first and the most likely changes
   as other options (the editor can always type their own answer). More items than 4 (6 sheets, 5 voices): ask in
   rounds of 4.
5. Wait. Never continue past a stop without the editor's answer.
6. Approved items are locked. Fix only what was not approved, then show the fixed items again at the same stop and
   ask again. The stop is passed when every item is approved.
7. A problem option ("Speech problem", "Picture problem", "Changes") is always followed by one question that pins it
   down (which line, which word, which person or moment), unless the editor already said it in their own words.

Turning feedback into work:
- A clear instruction ("make her older", "the shelf needs 13 tubs"): say in one line what you will change, then do it.
- A question or a problem description ("why does she say gegen?", "something feels off"): explain the cause and the
  options, ask which one, and do nothing until they choose. Regenerations cost credits and time.
- Vague feedback ("not good"): ask one question that narrows it down, offering the likely causes as options.
- A change that touches earlier approved work (a new voice after scenes exist): say what must be redone and what it
  costs, then ask.
- After 2 regenerations for the same reason, stop and ask: try once more with a different prompt, use the word swap
  (speech), or accept it.

## Stop 1: script and cast (after stage 1)
Show: the cast list (script label, name, age, look in one line), the locations in order, the fact list.
Ask: "Are the names and types right?" (Approve / Change a name / Change a type) and "Is the fact list complete?"
(Complete / Something is missing: they type it).
Checks to list:
- Every number and object the script mentions is in the fact list. Why: viewers notice when she says 13 tubs and we show 50.
- Names are easy and fit the country. Why: the team works with these names in every step and file.
- The transforming lead has a Before and an After. Why: the After must be clearly the same person, only younger looking and more attractive.

## Stop 2: character sheets (after the sheets)
Show: every sheet. Ask per sheet: Approve / Older or younger / Different look / Other.
Checks:
- Real everyday faces, not models. Why: drama ads convert because they feel real.
- Same person in every view. Why: Seedance copies whatever it sees; a mixed sheet gives a changing face.
- Before and After are clearly one person. Why: the story is her transformation, not a new woman.

## Stop 3: location stills
Show: one still per location. Ask: Approve / Change the room / Change props or counts.
Checks:
- The objects people use are there (the table by the window, the counter, the wardrobe). Why: every clip of the place copies this layout.
- Counts match the fact list. Why: same reason as the tubs.
- No readable text or logos. Why: garbled lettering looks fake.

## Stop 4: voices
Show: one audition mp3 per character, with the voice name. Ask per character: Approve / Older / Warmer / Other.
Checks:
- Native speaker of the script language; an accent only for someone foreign in the story. Why: viewers hear a wrong accent at once.
- Age and gender fit the sheet. Why: an old woman needs an old woman's voice.
- No two characters sound alike. Why: viewers must know who speaks without looking.

## Stop 5: dialogue takes
Show: one take per location (mp3) and the spoken text with its tags. Ask: Approve / Change the emotion / Change pacing.
Checks:
- It sounds like real people in that situation, with small sighs, breaths and hesitations. Why: these little touches sell the scene.
- Numbers and the brand are spoken in full ("Coffee Two Point Oh"). Why: Seedance and the speech check read the words literally.
- No line is missing or rushed. Why: the whole scene is built on this audio.

## Stop 6: scene plan
Show: a table per clip: lines, length, what happens, the end beat. Ask: Approve / Split differently / Change an end beat.
Checks:
- Clips are cut only between lines and are at most 30 s. Why: Seedance's limit; cutting mid-line breaks the voice.
- End beats happen after the last word (the waiter nods, then walks off). Why: real people never leave mid-sentence.
- No long silent tail before the next scene. Why: dead air loses viewers.

## Stop 7: every clip
The first clip is the benchmark: generate it alone, get it approved, then the second alone, then the rest in batches
of 2 or 3 (this is how the approved ad was made). With the first clip, also send `assets/benchmark/benchmark_scene01_restaurant.mp4`
and ask the editor to compare: the new clip should feel just as real (acting, sound, subtitles). Show: the finished clip (TV sound, subtitles burned in) and the
speech check result in one line. Ask: Approve / Speech problem / Picture problem / Subtitle problem.
Checks:
- Every word is clear and exactly as in the script. Why: only clear, correct speech is allowed; blurred words count as errors.
- The speaker's mouth matches the words, nobody else talks. Why: lip-sync errors break the illusion instantly.
- People behave like real people and positions never swap. Why: viewers watch people, not pixels.
- Facts are right (counts, props, who holds what). Why: the script's logic must hold on screen.
- Subtitles sit just under the speaker's mouth, never on it, and match the voice. Why: Luka's rule for every drama ad.
- In the 4:5 view the speaker's eyes and chin are inside. Why: 4:5 is the second most important placement.
When the editor reports a speech problem: first regenerate with stricter wording; if it stays, swap only that word.
Say this order to the editor before you act.

## Stop 8: rough cut (after every batch)
Show: the rough cut in the preview player (9:16, 4:5, 1:1) plus the separate clips. Ask: Approve / Timing / Sound / A clip.
Checks:
- Cuts feel like a TV drama: on time, no scene too long or too short. Why: the edit decides whether people keep watching.
- Room tone runs under every scene and actions have sound (cups, steps, doors). Why: rich sound makes it feel filmed, not generated.
- Nothing a viewer would find illogical. Why: one wrong detail and the viewer stops believing.
Re-edits and sound changes need no regeneration: offer those first.

## Stop 9: final
Show: the final video, the report and the cost report. Ask: Approve / Changes.
Where "Changes" goes back to: a word or the speech goes to stage 7 for that clip; a person, room or behaviour goes to
stage 7 (visual regeneration) for that clip; timing, cuts or sound go to stage 8 (re-edit, no regeneration); a voice
goes to stage 3 and redoes every clip of that character (say the cost first).
