# Seedance prompt template (approved, rough cut v4)

Fill every {PLACEHOLDER}. Keep the section order and the fixed wording. The full approved prompts are in
`approved_examples/` (scenes 2 to 5 are the exact text of the template below, filled in).

## Call parameters (body for Comfy Router, see `router_generation.md`)

```
model: byteplus/dreamina-seedance-2-5-260628   # or the video_model in the settings
resolution: 480p                 # mandatory, never higher
ratio: 9:16
generate_audio: true             # Seedance's own voice and room sound are kept
watermark: false
duration: {SCENE_AUDIO_SECONDS}  # whole seconds, from scene_cut.py
content (in this order):
  text: the prompt below
  reference_image: one character sheet per person in the scene (@image1, @image2, ...)
  reference_image: the location reference image (after the sheets; the product image, if any, comes after it)
  reference_audio: the scene audio from scene_cut.py (@audio1)
```

Several scenes at once: one body per clip in a batch file, run with `router.py batch` (at most 3 at a time).

## Prompt

```
DURATION: {N} SECONDS

FORMAT: Vertical 9:16, exactly {N} seconds. One continuous scene from a photorealistic {COUNTRY_ADJ} TV drama, cut like a real film scene: a new shot on every change of speaker or strong reaction, every shot a different angle{, a held shot at the end}. All characters are {ETHNICITY_FROM_SCRIPT} and speak {LANGUAGE}.

REFERENCES: @image1 {and @image2 ...} are character reference sheets, used for face, hair and body only{, never for layout or poses}. @image{L} is the LOCATION and the costumes: this exact {LOCATION, with 3 to 5 concrete visible details from the location image} and {LEAD}'s {OUTFIT OF THIS DAY}. @audio1 is the finished dialogue track.

LAYOUT (MANDATORY, SAME IN EVERY SHOT): {where everyone stands or sits and what is between them; identical text in every clip of this location}
   (only when people stand in a fixed arrangement)

KEY PROP (MANDATORY, MATCHES THE DIALOGUE): {exact count, colour, place of every object the dialogue mentions; "Never more than ..."}
   (only when the dialogue names a count, colour or object)

CHARACTERS AND FIXED POSITIONS:
- {NAME} (@image1): looks about {AGE}, {skin}, {face}, {eyes}, {hair}. {figure}. {outfit of this day} (as in @image{L}{, not the outfit from the sheet}). {position: LEFT / RIGHT, sitting or standing, what they hold}.
- {NAME} (@image2): ...
{- Who has just left / who is not in the scene, when it matters for continuity.}

LOOK: Photorealistic, cinematic, shot on 35mm. {light of this location and time of day}, gentle contrast, shallow depth of field, slightly desaturated warm grade. Calm camera{ with slight natural drift}, no zooms.

FRAMING: Classic TV drama framing for a vertical frame, comfortable headroom. Shot sizes: medium wide, medium and medium close-up (head and shoulders); no extreme close-ups.

DIALOGUE AND LIP-SYNC (STRICT): @audio1 is the exact and only dialogue. Every word in @audio1 is spoken completely, clearly and unchanged, exactly as pronounced in @audio1; never shorten, slur, swap or replace a word, never cut off the end of a word. The speaker is on screen while speaking, mouth matching @audio1 exactly{; PHONE OR OFF-SCREEN VOICE: the lines of {NAME} come from the phone / from off screen, nobody on screen moves their mouth during them}; everyone else keeps their mouth closed. {Breaths, sighs, small laughs ...} in @audio1 belong to the speaker and are visible. Keep the pauses as real silences. Background: {quiet room sound of this place, 2 to 3 concrete sounds}, no music.

PERFORMANCE: {who these people are to each other}. {each character's emotional arc in one sentence}. No grimaces, no big gestures.

STORYBOARD (exactly {N}.00 seconds):
{SS.SS-SS.SS | SHOT SIZE + who, what they do (small human action). At {start time from scene_cut.py} {NAME} says, {how}: "{exact script words}"}
... one row per shot; a new shot on every change of speaker; end with the silent beat ("Only after she has spoken, ...")

RULES: {positions never swap}. {props / layout rule}. Only the named speaker moves their mouth. No readable text {on any ...}, captions, subtitles or logos. No music.

FINAL INSTRUCTION: {one sentence: what happens in this scene, from the viewer's point of view}.
```

## Filling rules

- Storyboard times come from `scene_cut.py` (line start times inside the scene audio). One row per shot, cuts on speaker changes.
- Write the words in the storyboard exactly as in `lines.json` "text", but with numbers written out as spoken ("dreißigsten").
- Every concrete fact from the scene plan's fact list (counts, colours, objects, who holds what) appears in KEY PROP or CHARACTERS.
- Every clip of the same location uses the same location reference image, the same LAYOUT line and the same outfits.
- A clip that continues a location starts where the previous one ended (who stands, who sits, what is in whose hand).
- Behaviour beats at the end of a scene happen only after the last word: "Only after she has spoken, ...".
- Never ask for a face position, a square or a safe zone: the 1:1 rule is dropped. Framing is classic TV framing.
- The transforming lead: use the sheet that `plan.json` names for this location (`look`: before or after), never both.
- The product: when a scene shows the product, add the product image (`assets/product/` or the ad's `refs/`) as one more
  image reference and write in KEY PROP: "the coffee bag exactly as in @imageN, label facing away or out of focus".
- Phone or off-screen voices: use the optional PHONE OR OFF-SCREEN VOICE sentence in DIALOGUE AND LIP-SYNC.

## Stricter wording for a speech regeneration

Add to DIALOGUE AND LIP-SYNC, naming the words that failed:
`The words "{WORD1}" and "{WORD2}" must be spoken slowly and fully, every syllable, exactly as in @audio1.`
