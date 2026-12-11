# Voices and dialogue (ElevenLabs)

Key: the environment variable `ELEVENLABS_API_KEY` (each editor's own key from the company ElevenLabs workspace, set in ~/.claude/settings.json). Never print it, never copy it into an ad folder.

## Casting (stage 3)
- `python3 scripts/el_voices.py search --gender female --age old --text "warm tired" --n 15` (language = project language).
  Ages: young, middle_aged, old. Search words describe the voice, not the person.
- Native speakers of the script language for everyone who lives there. A foreigner in the story (a Paris waiter in a
  German ad) gets a voice with that accent that speaks the script language.
- Audition each candidate with one of the character's most emotional lines:
  `python3 scripts/el_voices.py audition <voice_id> "[quiet, hurt] <line>" tmp/aud_<name>.mp3`, then listen-check by
  transcribing it (speech must be clear, the age and gender must fit the sheet).
- Write `voices.json`: `{"Sabine": "<voice_id>", ...}`. Two characters never share a voice.

## The spoken text (stage 4)
For every line write `spoken` (via `python3 scripts/parse_script.py spoken spoken.json`):
- Audio tags in square brackets from the emotional context: how a real person would say these words in this moment.
  Example: `[shaky breath] [quiet, controlled, years of hurt] Du hast mich kein einziges Mal angesehen. [pause] Nicht, als ich runterkam. Nicht im Auto. [voice catching] Nicht jetzt.`
- Always add small human reactions where a real person would make them: sighs, breaths, exhales, a small laugh,
  a scoff, a hesitation, clearing the throat, swallowing. Example: the husband sighs after his wife insists.
- Numbers and the brand written out as spoken: "dreißigsten", "zweitausendeinundzwanzig", "Coffee Two Point Oh".
- The words themselves never change; `text` (script words) stays exactly as written.
- The full approved example for 59 lines is `approved_examples/lines_example_de.json`.

## Takes (stage 4)
- One take per location (all its lines in one emotional performance): `python3 scripts/el_dialogue.py <take_id> <first> <last>`.
  Model eleven_v3, default stability. Never use the "creative" setting (it dropped a line).
- Align it: `python3 scripts/take_align.py takes/<take_id>.mp3 <first> <last>` (every line must show cov=1.00 or close;
  a line with cov=0 means it was not spoken: regenerate the take).
- Characters heard only through a phone: `python3 scripts/phone_filter.py takes/<id>.mp3 takes/<id>.mp3.align.json "<Name>" takes/<id>.mp3`
  then align again. (Planned for phone calls, not yet tested in a finished scene: check it like any clip.)
