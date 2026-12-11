# Decision log (approved by Luka, 18 Oct 2026)

Final values only. The source is what produced rough cut v4 of the Coffee 2.0 "Lachs" drama (German).

| Area | Final | Luka's words |
|---|---|---|
| Language | Any; voices and subtitles in the script's language; no English reference step | "when the script is in hungarian ... source hungarian voices" |
| Characters | One sheet per person in the layout reference, image model from the settings (Seedream 5.5 since the Router move; was gpt_image_2_5), saved in sheets/, easy names | "generate all characters as images, in this style" |
| Transforming lead | Before and After; After younger and more attractive, clearly the same person | "a bit younger looking and more attracitve, but still her" |
| Outfits | Sheets give face, hair, body; outfit per day in the prompt; identical within a location | (shop continuity fix) |
| Voices | ElevenLabs library, native speakers, matched to age, gender, nationality | "if its an old woman, choose an old woman voice" |
| Dialogue | One dialogue-mode take per location, eleven_v3, default stability, emotional tags, small reactions, numbers and brand spoken | "lets go with the dialogue option in EL" / "add these little touches always" |
| Scene length | As long as it needs to look real; max 30 s per clip (Seedance); no dead silence before the next scene | "dont restrict yourself to 20 seconds" |
| Behaviour | Real behaviour; beats happen after the line (the waiter nods, then leaves) | "the bartender would probably nod and then slowly walk off" |
| Video | Seedance 2.5, omni_reference, draft (480p), 9:16, own audio; sheets + location image + scene audio | "480p quality is mandatory because i want to save on credits" |
| Placements | 9:16 first, 4:5 second; the 1:1 rule is dropped | "most converting impressions are 9:16 and then second place 4:5" |
| 4:5 | Regenerate when the SPEAKER's eyes or chin are cut in the 4:5 crop; other cuts are reported | (popup answer) |
| Locations | One establishing still per location (2K since the Router move), then frames from the approved clips | (popup answer) |
| Voice in the final | Seedance's own voice; never the ElevenLabs track over it | "the seedance one is better" |
| Speech check | Every word checked; blurred, run-together or wrong words are errors | "only allow clear correct speech" |
| Speech repair | Regenerate with a stricter prompt; if it still fails, swap only that word (or the run-together words) with ElevenLabs | "first regenerate with a more strict prompt. if that doesnt work, replace that word" |
| Regeneration cap | 2 per reason per scene (speech 2, visual 2), then swap (speech) or stop and report | (popup answer) |
| TV treatment | Exact values in sound_and_edit.md, room tail 5 percent | "reduce the reverb/echo a little bit" |
| Sound order | TV treatment on the voices, then effects layered clean | (popup answer) |
| Sound design | Room tone per location, spot effects, sound leads the cut | "more sound effects, background noises" |
| Editing | Professional TV drama editing rules (sound_and_edit.md) | "edit this like youre a professional tv drama editor" |
| Scene ends | A visible ending beat only where the script implies one | (popup answer) |
| Subtitles | Script words, timed to the voice, TV style, just under the mouth, never on it | "a bit higher up, but still under the mouth" |
| Rough cut | After every batch, all scenes so far, opened in the preview player | "after each generated scene also give me a rough cut" |
| Final resolution | 480p only, no finalizing or upscaling (team rule, Router move) | (popup answer) |
| ElevenLabs key | Shared team key file `config/elevenlabs.key` | (popup answer) |
| Naming | `<YYYY-MM-DD>_<CODE>_<LANG>` folders under Documents/Oglasi/drama | (popup answer) |
| Notifications | Mac notification with sound when each stage finishes | "make a sound notification everythime an operation is complete" |
| Talk first | Questions about problems are discussed before any redo | "do not automatically regenerate the whole thing. lets talk about it first" |

## Guided mode (drama-ad-guide, approved by Luka, 18 Oct 2026)

| Area | Final | Luka's words |
|---|---|---|
| Purpose | Guide the editor through the same path Luka and Claude took; the editor approves every step | "simply guides the editor with questions and requests ... you need to guide them" |
| Who generates | Claude runs every tool; the editor reviews and decides | (popup answer) |
| Stops | Every step: script and cast, sheets, stills, voices, takes, scene plan, every clip, every rough cut, final | (popup answer) |
| Teaching | Every check comes with one line on why it matters | (popup answer) |
| Reference videos | Script only; references go through drama-ad-remix | (popup answer) |

## Reference ads (drama-ad-remix, approved by Luka, 18 Oct 2026)

| Area | Final | Luka's words |
|---|---|---|
| Purpose | Our own version of a reference ad from the editor's script, not a copy | "we are NOT copying the inspo video, we are making our own version" |
| Look | People and places of a similar type and feel, made fresh; no time spent matching | "the people and places should look similar but dont waste time on matching" |
| Diverging script | Where the script goes its own way, new scenes that fit its context, same characters and voices, no break in the story | "fills in perfect scenes that fit my version of the script" |
| Faces | Reference people described as a type in words; never a frame as a face input, never a likeness | (operator rule, shown in the plan) |
| Locations | A reference frame is a loose style input for the location still (places only); text and logos removed | (popup answer) |
| Pacing | Our editing rules only; the reference's shot rhythm is not copied | (popup answer) |
| New scenes | Reuse reference places when logical; new places only when the script needs them | (popup answer) |
| Packaging | Standalone skill with all tools inside | (popup answer) |
