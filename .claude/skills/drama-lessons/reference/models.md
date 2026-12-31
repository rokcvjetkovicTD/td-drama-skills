# Video models: which one, how its call looks, how it behaves

The model of an ad is in plan.json "video_model" (section 1). General craft lives in craft.md; this file holds only
what depends on the model: its call, its limits, how it behaves and what it costs.

## 1. Which model
- HappyWan makes the whole scene natively: the picture, every voice and the sound of the place and of what happens in
  it. One generation that carries the whole scene understands its context best, so nothing of a scene is ordered from
  another tool by default. ElevenLabs is an exception the editor agrees to item by item, so far a voice-over when we
  judge it better for that ad (editor 2026-12-30, R42, L701).
- The speech too is HappyWan's: the lines stand in the prompt and the model gives each character its voice, with no
  ElevenLabs take or voice sample (editor 2026-12-28, R14, R16, L640).
- Every new ad since 2026-12-14 is made with HappyWan (`wan/happywan`) at 480p; Seedance 2.5 makes no new clips. Images
  stay on Seedream 5.5 for every ad (process.md 1 and 3). The team's Seedance defaults are replaced in overrides.md O1.
  [L281]
- Muse 2.0 is tested on a whole drama only on an ad agreed with Maša, who names the test master (from 2026-12-21);
  every other new ad stays on HappyWan (section 4, L492).
- An ad keeps the model it started on: an ad with approved clips on one model is finished on that model, even when
  another model is the rule for new ads. Voices, timing, faces and grade differ a little between models, and the
  editor wants one look in one ad. A new model starts with a new ad. [L286]
- How to tell: plan.json "video_model" says it ("wan/happywan", "happywan" or "seedance_2_5"); write it when plan.json
  is made, because stage.py leaves the other model's lessons off the stage card by that value. Without the field the
  approved clips decide: the model column of costs.csv, or a
  tmp/<clip>_t<k>.wan.json body for HappyWan. Ask the editor when it is still unclear. [stage.py, L286]
- A task's generation text can still name Seedance 2.5 (no generated sound, cuts on the voice-over): ask the editor
  before stage 1. [L281]
- Each generation step is still asked as R42 says: lip sync or voice-over, which model, the price. Asked in the middle
  of an ad, the editor kept the model the ad started on. [L177, L286]

## 2. HappyWan

### The call
- Model `wan/happywan`, 480P, 9:16, sound on. `wan/happywan-prime` exists and has not been used. `wan/wan2.7-i2v`
  is the one Wan model on the route that plays our audio untouched and makes the lips for it (driving_audio, 2 to 15 s,
  one first frame, 720P or 1080P only, the audio at a public URL); it is not HappyWan and not 480p, so it needs the
  team's yes. [L281, L315, start text]
- The house route: the task's comfy.py, with a job that has "sound": true and as its "audio" the voice samples of the
  returning speakers, no Audio 1 since 2026-12-28 (L640; an ad still made with takes: Audio 1 first, then up to two
  samples; at most 3 MP3 or WAV files of 2 to 45 s each, 45 s in total; it needs ffprobe). Plan the dialogue
  with `python3 comfy.py --dialogue plan.json` before the job, and read the usage text of `python3 comfy.py` first:
  what it takes changes with Command Center (R42, process.md 10). [L338, start text]
- Its dialogue block (seen 2026-12-17) gives one cue per line, keeps the quoted words out of the storyboard rows and,
  for a speaker without a sample, tells the model that Audio 1 is not voice identity; with it every word came and the
  cuts held. [L284, L303]
- Our own body, for what the house job cannot hold (a negative_prompt): the prompt and body are written in the team
  template's blocks as for any clip (overrides.md O1; preflight.py reads them), `wan_body.py tmp/<clip>_t<k>.json
  [--negative "..."] [--silent]` turns them into tmp/<clip>_t<k>.wan.json, and cc_comfy.py sends it
  ({"model": "wan/happywan", "body": ...}, TD_TASK=<task id> in front; its run notes are in tools.md). [L281, R42]
- The body: input.prompt (at most 25,000 characters), input.media (reference_image, up to 50; reference_audio, up to 10
  clips of 2 to 45 s, 45 s in total; inline data URLs allowed), input.negative_prompt (at most 500 characters), and
  parameters: resolution "480P", ratio "9:16", duration 2 to 45 whole seconds, audio true or false, watermark false.
  The schema also takes a first and a last frame, but not together with reference images. The full schema:
  GET .../v2/models/<model>/openapi.json through Command Center. [L281, L277, wan_body.py, start text]
- A spoken shot cannot start on an exact frame: extend (reference_task_type extend) refuses any reference_audio although the
  schema lists it, and a first or last frame goes with no reference media. To go on from the last frame before a cut, lay
  a silent 2 s first/last-frame bridge in a pause, then the new take (tools.md, Edit lists and joins). [L520]
- Limits on top of the schema: at most 10 reference images a job (process.md 3); references as JPEG about 1920 px
  wide, since 4K PNGs failed; a clip split at a natural cut above two speakers or 45 s of audio. A speaking clip is
  about 15 s and 4 lines unless the editor's proven setup runs longer (overrides.md O8); clips of 18 to 44 s with up to
  12 lines spoke every line. [start text, L284]
- Before the first paid call, check that the job really sends sound on and an approved voice sample where there is
  one (Audio 1 too in an ad still made with takes): whole silent runs were paid for and thrown away. [start text]
- negative_prompt was used for look-alike products and for touching hands; it did not keep generated music out (Sound
  below). [L354, L422, L297]

### How the prompt names the references
- The media are named "Image N" and "Audio N" in the prompt, each type counted on its own in the order of input.media.
  Our prompt files keep the template's @imageN and @audioN; wan_body.py rewrites them and stops on a tag left over or
  on an image number the body does not have. With the house comfy.py, name them as its usage text says.
  [L281, wan_body.py]
- Since 2026-12-28 there is no Audio 1: every line stands in its row with its time and how it is said, and the voice
  samples are the only audio, one per returning speaker, each named in the prompt with that speaker; a first
  appearance has none and gets its voice from CHARACTERS (R14, R16; Timing below). In an ad still made with takes,
  Audio 1 is the timed dialogue and the samples follow it. [start text, L610, L640]
- A patch given the original shot's first frame as a reference opened on that frame and replaced the shot between the
  original cuts; the wording that binds a clip to a frame is in process.md 6 ("the shot opens exactly on ...").
  [L405, L463, L296]

### What it does with the audio and the voice samples
- HappyWan does not play Audio 1, it performs it again: the words, pauses, rhythm and emotion come from Audio 1, the
  sound of the voice from the model (close to the take, and to the sample where there is one). A voice sample sets
  timbre, pitch and accent only. The take is never laid over the mouths. Which samples an ad uses and how the clip's
  own voice is finished: R45 and process.md 7 (Voice chain). [start text, L277, L284, L315]
- Without a sample the model invents the speaker's voice, age and accent; the cast voice in Audio 1 then drives only
  words, timing and emotion, and a sample cut from such a clip carries the invented voice into every later clip. With
  the cast voice's sample from the first shot, the accent came out as cast. [L428, L407]
- A voice-over line in Audio 1 was lip-synced onto the person in frame, whatever the prompt said. Voice-over is made
  as its own voice clip and laid under silent pictures (process.md 7, Voice chain; L641). [L369]
- A numeral in the quoted line is read in the sentence's language ("Coffee 2.0" became "Coffee zwei Punkt null" though
  the take said "two point oh"): the quote is written as spoken (craft.md 6), and the name is checked by its sound,
  because the speech check reads both as "2.0" (product_and_policy.md 3). [L405, L398]
- It can double what the take has once: a breath or laugh tag before a line, or the first word of a crying line ("You,
  you helped me"). The speech check passes both: name each to the editor and mute the extra in the isolated voice,
  never by cutting frames (process.md 7, Voice chain). [L395, L336]
- It can drop a word ending or get a syllable wrong ("apologise" heard as "apology", "zuzukriegt" for "zugekriegt"),
  and two lines of one speaker can run together without the written pause. [L284]
- Long stammer pauses get squeezed: a 6.5 s line with long pauses was spoken in 4.4 s, and the lips stopped following.
  Keep stammer pauses short in Audio 1; the line "speaks at exactly the pace of Audio 1, with every pause" is
  untested. [L448]
- Its raw voice is rougher than the take (30 to 45 percent more shimmer), and lines can come out rushed (0.65 to 0.78
  of the take's length) or flatter. Quiet two-person scenes were judged robotic although words and pitch passed. Those
  verdicts came with narrator voices, crying tags or raw unfinished sound; natural conversational voices with the
  finished chain passed (R14, R45), and which of the changes made the difference is not separated.
  [L453, L303, L313, L402, L407]
- Where the rush comes from (C20_NEIGHBOUR_EN S08 to S11, finished clips against Audio 1): a line after the first one
  of its clip starts 0.6 to 1.1 s after its Audio 1 start but ends within 0.1 to 0.4 s of its written end, so a short
  line late in a clip loses that lag ('He's always on the ladder.' 1.93 to 1.14 s, 'Unfortunately, that's me.' x0.66),
  while the first line of a clip and long lines keep their pace (x0.89 to 0.94). A row starting well before the line
  did not help (S10 line 39 still started 1.1 s late). Untested: put a short hit line first in its clip.
  The editor heard both rushed lines (x0.59, x0.66) on the finished chain and kept them (2026-12-21).
- Spoken lines stayed within 4 to 9 percent of the take's pitch. [L284, L365, L303]
- The voice of a clip is the voice of its take, also when Audio 2 is a clean sample of another voice and the house dialogue block says
  'Audio 1 sets only words, timing, rhythm and emotion, not voice identity' and 'Audio 2 is <Name>'s voice only. Match timbre, pitch, age
  and texture'. Measured on C20_DUBAI_DE I3W3 (2026-12-28, one speaker, 12 s): the take in one library voice at 140 Hz, the sample 6.6 s of the
  live body's voice at 177 Hz; the clip spoke at 148 Hz, and its speaker embedding read 0.96 against the take and 0.71 against the sample
  (the same voice reads 0.9 and more, two different women about 0.7). A sample does not move a clip to another voice: record the take in
  the voice the clip must have.

### Timing
- Cuts land on the storyboard's row times, within about 0.1 s. Speech does not: lines start 0 to about 3 s later than
  written, a second speaker most, and often run shorter than the take. Time the subtitles and cuts on the words the
  clip speaks, and run the speech check on every clip (R22). [L284, L424]
- The second speaker's first word lands about 2.3 to 2.5 s after the cut to him, whatever lead Audio 1 and the row
  give; so does the same speaker's after a silent opening shot, and a one-shot clip that opens on him speaks first at
  about 3 s (2.4 to 4.6 s). Place his line in Audio 1 about 2.2 s after the cut (about 3 s into a one-shot patch); he
  is then heard about 0.4 s late, like the first speaker. End his row about 1 s after the planned last word, which
  leaves about the 0.5 s of R20 after the word as heard, start the reaction row there, and time the clip's later cuts
  on the late line. In the edit the silence before his first word is cut at the shot change, leaving about 1 s. [L424]
- Measured on C20_GIFTTAG_EN L06 (2026-12-22): a second speaker placed 2.2 s after the cut came 0.5 s late (line 34 at
  6.5 s, heard at 7.0 s), as above; the same speaker going on after a cut, his line split at its pause, came 0.5 s early
  when placed 2.0 s after the cut (31b at 6.9 s, heard at 6.4 s), and the other speaker's line after it in the same take
  came 0.4 s early and rushed (x0.72). Three pauses cut to about 0.4 s in Audio 1 came out at 0.1 to 0.6 s on screen
  (Whisper word times): here they did not grow by the 1.2 s above.
- Measured on C20_GIFTTAG_EN L07 (nine kitchen clips, 2026-12-22): a clip's first line placed at 1.0 to 1.2 s came at
  0.5 to 3.0 s (L07g 0.7 s early, L07f 1.8 s late, the mean about 0.6 s late); a speaker's part placed 7.5 s in after a
  cut came 0.8 s early (L07d), and a line written after an action in its row ('picks up her phone ... taps it once')
  came 2.5 s late (L07i, 51). With 2.5 to 3 s after the last placed word every end beat survived.
- Measured on C20_GIFTTAG_EN L04c (2026-12-23): a 22.4 s take with its pauses cut to 0.2 to 0.45 s (17.7 s, no word touched)
  kept that rhythm on screen: each phrase 0.3 to 0.7 s later than placed, the last word 0.9 s early, five cuts within
  0.05 s of the storyboard, six shots in 24 s. Tighten the take, not the clip, to get a faster scene.
- Measured on C20_GIFTTAG_EN L08 (two call clips of 26 and 22 s, one speaker each, who listens and reacts in silence between
  her lines, 2026-12-28): the seven cuts landed within 0.07 s; a clip's first line came on its place (52) or 0.9 s late (53),
  but every line written after a silent beat came early, by 0.3 to 0.75 s (54, 56, 57, 59, 60) and by 1.7 s where a laugh
  stood before it (55: laugh written at 5.5 s, seen at 4.05 s; line written at 7.0 s, heard at 5.3 s). The silent beat in
  front of the line is what gets shorter. Every beat written after a line kept its length: take the reactions of the edit
  from there, and write a wait before a line about 1 s longer than it is needed. [L601]
- Measured on C20_OMA_DE S01 (2026-12-24): one continuous two-shot of 18 s with no cut, two speakers who alternate, both
  with a cast-voice sample from the first clip: the four lines came 0.3, 0.3, 0.3 and 0.9 s after their place in Audio
  1 (gaps of 0.6 s in Audio 1), each within 9 percent of its take's length and within 6 percent of its pitch; the last
  word ended 2.3 s before the end with 3.1 s planned. Without a cut the second speaker does not wait the 2.3 s above.
- Measured on C20_OMA_DE S03 and S04 (2026-12-24, single shots B, G, B, T and C, F, C): every line ended within 0.4 s
  of the end of its row, whatever its place in Audio 1. With 1 s between the planned last word and the cut (S03) the
  second speaker, who had four silent actions written before her line, began 1.8 s late (3.9 s after the cut) and her
  last word ended on the cut; the first speaker, back after that cut, began 1.3 s early (0.9 s after it) and her pauses
  of 0.4 s in Audio 1 came out at 1.2 to 1.9 s, the last word again on the cut. With 1.4 to 2 s between the planned
  last word and the cut, pauses cut to 0.3 s in Audio 1, and each row ending 'By <t> she has finished; from <t> to
  <cut> her lips are closed' (S04), the lines ended 0.3 and 0.75 s before their cuts, the second speaker began 0.8 s
  late, pauses came out at about 0.8 s and tempo stayed within x0.96 to x1.11 of the takes.
- A pause inside a line grows by about 1.2 s (0.7 s in Audio 1 came out as 1.5 to 2.5 s): cut it to about 0.7 s in
  Audio 1 when about 2 s is wanted on screen. [L424]
- Without Audio 1, the lines only in the prompt and voice samples as the only audio (L610): measured on another
  editor's finished ad (UK2.5 S2, three clips of 13 to 19 s, Whisper word times; C20_DANCE_EN 2026-12-28), a line began
  0.6 to 1.1 s after the start of its row (1.9 s where the row lists actions before the line), ran at 3.5 to 4.7 words a
  second in prompts that asked for a fast cut, and ended from 0.3 s before to 0.3 s after the end of its row: rows of
  2 to 3.4 s for 4 to 10 words were overrun. The woman with a voice sample ran 180 to 239 Hz across her lines; the man,
  described in words only, 108 to 161 Hz. Plan a row as 1 s, the line at about 3 words a second, then 1 s.
- Our first clip made that way (C20_DANCE_EN S01b, 2026-12-28: one shot of 6 s, one speaker, her sample as the only audio):
  every word came once; the line planned at 1.2 to 4.5 s was spoken from 1.32 to 5.54 s, because the two pauses the row
  asked for as brief came out at 1.1 and 0.7 s, so the last word ended 0.5 s before the clip did and the written end
  beat had no room. Her three phrases ran about 206, 211 and 179 Hz against the sample's 202 Hz and the body's 180 to
  239 Hz. Give a line with pauses 1.5 s more than its words need, or write the pauses' lengths.
- Two speakers in one continuous two-shot, made the same way (C20_DANCE_EN S01a_t2, 7 s, a man and a woman, a sample
  each as Audio 1 and Audio 2, the rows' 'At 00.50 James says' as the only timing): the three lines began at 0.25, 3.70
  and 5.14 s against 0.5, 3.4 and 4.9 s planned, every word once, each in the right mouth and the right voice (about
  100 Hz and 214 Hz), the last word 1.3 s before the end.
- The man's voice came out under his sample when the row asked for a low or soft delivery (C20_DANCE_EN, Praat on the
  voice stems, 2026-12-28): sample 108 Hz; 'warm and playful' 94 Hz, 'tender and low' 90 Hz, 'soft and sure' in his own
  clip 78 Hz and 7 LU quieter than his other lines. The woman stayed within 5 percent of her sample (205 Hz) on all her
  lines. Until a clip shows otherwise, leave 'low' and 'soft' out of a man's delivery and name the feeling only.
- Five more clips made that way, one speaker each (C20_DANCE_EN batch 2, 2026-12-28): every word came once; the lines
  began 0.4 s before to 0.7 s after the row's 'At <t> ... says' and ended 0.3 to 0.6 s later than planned, because each
  'pauses briefly' came out at 0.5 to 0.9 s. With 1.2 to 2.8 s planned after the line no word reached the end of its
  clip. 'Firm and warm' gave the man 97 Hz (sample 108); the younger woman ran 182 and 187 Hz on her spoken lines and
  283 Hz on the line she laughs through (sample 204). None of the five was refused, the two insult lines included.
- Four clips made without Audio 1 in one wave (C20_DUBAI_DE R1, 2026-12-28; each line quoted once in its row at 'At mm.ss' with the delivery
  right before the quote, 'about two and a half words a second' in DIALOGUE, the speaker's sample from the finished ad as the only audio): every
  first line began from 0.06 s before to 0.8 s after its written time; a second line after a written listening pause began 2.1 s late (written
  4.6, spoken 6.7 s; the tail shrank to 0.9 s), so give a clip with a second line a second more and write that line earlier; the pace was 2.8 to
  4.1 words a second, the shortest line the fastest, never the 2.5 asked for; one word ending was swallowed ('weinen' heard as 'Wein' by three
  recognisers, its nasal 0.10 s against 0.16 s in a clean reading); 'says through his teeth, cold and cutting' gave a hissed voice a fifth under
  the man's sample (about 89 Hz against 106, HNR 3.9 dB). Against the pooled lines of the same speaker in the finished ad the voices read 0.79 to
  0.85 (clips of the same speakers made with takes 0.75 to 0.83; that speaker's own lines 0.90, the other woman 0.82). Two clips of one speaker
  from the same sample read 0.85 to each other but 0.70 to 0.75 to her clip made with a take: one route per character in an ad.
- A second line without Audio 1 is squeezed into the time that is left before its written end (C20_DUBAI_DE R1, 2026-12-28): 'At 04.20 Husband
  ... says ...: "Dann gib mir etwas anderes zu sehen." ... By 07.20 he has finished' began 1.6 s late and still ended at 6.94 s, seven words in
  1.1 s (6 words a second, half the length of a clean reading); 'Zweimal?' after a listening pause began 2.1 s late and ran x0.58. The first
  line of each of seven clips kept a natural pace (2.8 to 4.1 words a second). So a hit line stands first in a clip of its own; where two lines
  must share a clip, write the second one's end 2 s later than its words need and leave the clip that much longer.
- Two more made without Audio 1 in an ad otherwise made with takes (C20_OMA_DE, 2026-12-30, the editor's order after naming two voices
  as poor): a man's first appearance without a sample, three lines over three rows of a 20 s clip, and a one-word shout with the speaker's
  sample in a 5 s clip. Every word came once. The first line began 1.7 s after its written time (written 01.00, heard 2.69), the second
  and third 0.15 and 0.3 s after theirs, with their written ends 2 s later than the words need, and none was squeezed (3.7, 2.5 and 4.3
  words a second); the shout written at 01.20 was heard at 1.74. The man's lines read PQ 7.5 to 7.9 line by line after the restoration
  (the same character made after his recorded take: 6.95 to 7.17). His pitch came out at 85 Hz although CHARACTERS asked for 'a clear,
  bright, friendly baritone': the words did not set the pitch, so the editor hears a first native clip before its sample is cut (R14).
  The shout came higher and rougher than the one made after a take (357 Hz against 248, HNR 11.4 against 14.1 dB), which is what a
  shout is; P808 reads both at 2.7 to 2.9 and cannot tell them apart.
- A speaker seen from afar (a wide and a medium wide) whose voice came muffled and roomy when made after a take, made again without
  one (C20_OMA_DE S41, 2026-12-31): CHARACTERS asked for 'a clear, bright, lively and warm voice, firm and full ... close and dry ...
  with a microphone right in front of her, equally close in both shots' and DIALOGUE repeated 'recorded close and dry in both shots'.
  The raw sound scored as before (PQ 6.6), but the restoration made far more of it: her lines 7.7 and 7.9 against 6.7 and 7.6, and
  8.07 as laid in the film. So a voice is judged after the restoration, line by line, not on the raw clip. The first line of the
  clip came 1.4 s after its written time, the second line 0.4 s after, all words once.
- An opening still that is tighter than the row's action needs is not kept (C20_DUBAI_DE I1WR, 2026-12-29): with a head-and-shoulders still
  (face 29 % of the frame height) and a row in which a hand lifts a glass in front of her, the clip opened wider (face 23 %, first frame
  correlation 0.36 with the still, 0.9 and more on clips that keep their still), with a table edge, a glass and three tall candles at the edge:
  the LIGHT line's source 'the candles on the table at camera right' was drawn. The face stayed the still's. Frame the still as wide as the
  action needs, and name in a light line's source only what the place shows.
- A pronunciation note for a swallowed ending helped only in part: 'the word weinen is spoken whole, in two clear syllables, wei-nen' lengthened
  the ending from 0.15 to 0.23 s (a clean reading 0.27 s), but three recognisers still heard 'Wein' or 'wahr ein' and the speech gate kept its
  REAL ERROR. The next step is the repair ladder (process.md 8), not a third take with the same line.
  When the scene was made again for another reason (I1Sz, 2026-12-29: the same note, the line said after a held look, nothing else
  moving while she speaks), the word came whole: two of three recognisers heard 'weinen' and the speech gate passed. With the note: whole
  in 1 of 2 takes; without it: 0 of 1. In that clip the first line, written at 1.2 s after a look up and a tipped glass, began at 2.34 s and
  the second, written at 3.2, at 4.16: an action before a line costs about a second, so write the line's time after the action's end.
- The same clip made both ways (test T19, C20_DUBAI_DE I3W2, 9 s, one speaker, two short lines, 2026-12-28): with the take as Audio 1 and the
  body's voice sample as Audio 2 the lines began 0.3 and 1.6 s late and ran x0.95 and x0.85 of the take; with the lines only in the prompt (cue lines
  with times, the rows without the words) and the sample as the only audio they began 2.1 and 2.4 s late and ran x0.75 and x0.46 (four words in 0.6 s),
  at 181 Hz against 165 Hz. Against the pooled lines of the same speaker in the body both read 0.85 on the raw sound (the body's own lines read 0.80 to
  0.91 against each other, the other woman 0.78); against the other woman of the body the take clip read 0.82, the sample clip 0.73. So the sample-only
  clip is the more distinct voice and the worse speech; a pace written into the block is the next thing to try. Measure a finished (restored) voice
  only against a body voice cleaned the same way: the restoration alone moved these figures by 0.04 to 0.07.
- One-shot clips with silent action before or between the lines (C20_DUBAI_DE batch 1, 2026-12-28): a line placed after 4 s of listening came 2.4 s
  early, right after the action that opened the shot (I1W: placed 4.6 s, spoken from 2.2 s); lines placed after an action in the middle (a drink)
  came 2.6 and 2.8 s late (I3W1: placed 9.0 and 11.6 s, spoken from 11.6 and 14.4 s); a line after 1.4 s of listening came 1.6 s late (I3W2). Every
  word came. Give such a clip 3 s more than the plan needs and take the listening pieces for the edit from wherever the mouth is closed.
- A row with no face in frame (an insert) absorbs the drift. A reaction row squeezed into a 0.7 s gap is overrun by the
  next line; 1.5 to 2.2 s of silence after the hit lines in Audio 1 gave every hit its row (R21). [L284, L328]
- Room after a line: rows with 0.6 s and with 1 s after each line lost no word to a cut. After a clip's last line plan
  about 3 s in Audio 1 and the rows: with 1.7 s planned, the last word began 0.24 s before the clip ended. The tail the
  finished clip keeps is set by R22, checked on the clip's own word times. [L284]
- When a cut comes before a trailing line has ended, the next shot can open on glitch frames (a mouth with distorted
  teeth). Cut those frames with their sound, frame exact with a 30 ms audio crossfade, so the answer interrupts the
  line, and run the speech check again: it costs nothing. [L327]
- A regeneration with the same Audio 1 and times is a new performance: lines land 0.2 to 0.5 s off the old clip on
  many words (121 of 266 in one ad), so a voice cleaned on the old clip does not fit the new lips. Lock the picture of
  lip-synced clips before their voices go out for outside cleaning. One shot made again under a voice that is already approved: the voice
  stays, the picture is laid under it (lips_to_voice.py, tools.md Lip-sync). [L452, L438]

### Picture
- It does a written action literally: "counts on the fingers of one hand under the tray" brought the hand out under
  the tray (craft.md 5); "takes one sip" came out as the cup held upright under her nose, read as smelling, while
  "raises the cup to her mouth, tips it towards her and drinks one small sip: her lips on the rim" drank; the
  receiver's hands under a box with the giver's on its sides came out as clasped hands in 2 of 2 takes, and the box
  changed size. Write what the camera must see. [L449, L463, L422]
- A walk takes the shortest way. A long path in one row (down the ladder, over the lawn, through the gate, along the
  pavement) sent a man straight over the low garden wall towards the camera, also with the gate wide open, the wall named
  as one nobody steps over and the path called his only way out. End the shot before the person reaches the wall, or in
  the open gateway when the way to it is short; the next shot picks them up on the pavement. [L484]
- A push-in on a person who stands in place was read as the person walking towards the other: write it as a camera
  move only, the person's feet still (process.md 6). [L468]
- With the location master and a whole-room description attached, it rebuilt the wide from the master, even with an
  approved frame of the spot passed too: a later clip of a spot takes it from a frame of the approved clip only
  (process.md 6). [L296]
- Long clips hold: a 28 s clip with six lines and seven references kept three people's places, outfits and the set; a
  38 s clip replaced two and left no seam; a chain of clips, each given the frames of the clip before, kept six people
  at a table across three clips (R23, process.md 3). [L284, L296, L365]
- The pouch matched its reference on the first take when attached on its own with the lock line in KEY PROP, its place
  and holder by time, the hold with the five-digit hand line, "below the frame" in every close row, one insert row of
  it alone, and look-alikes (a second pouch, a coffee tin, a jar, a box, a different bag) in the negative prompt (R37).
  A product placed only in KEY PROP was missing from the first wide: name it and its place in every row that shows it.
  [L346, L354]
- What makes a close shot look alive, tested on two clips made twice with the same take (C20_DUBAI_DE, 2026-12-28; face_life.py, the live video as the
  measure). Performance written as a person talking ('her head moves a little with her words, her eyes go to the side and come back, she blinks, her
  lips form every word fully and the corners of her mouth move; real-time speed, natural pace', what she wants, one or two cues) in place of 'eyelids
  and eyebrows relaxed, small unhurried mouth movements, stays still': blinks 1.3 to 3.8 in 10 s (live video 5.5), brow movement 0.015 to 0.032 (0.033),
  head roll 2.2 to 4.8 degrees; the mouth corners rose in one clip (0.026 to 0.041, live video 0.035 to 0.054) and not in the other (0.028 to 0.026).
- Depth of field comes from the opening frame, not from words: a close shot opened on a still with the background far out of focus kept it (fine
  detail of the background 1.29 in the still, 1.16 in the clip; 1.96 in the clip opened on a crop of a wide frame), while 'the guests behind her are
  far out of focus' written for a clip opened on a frame of the live video changed nothing (2.95 before and after; the frame itself 2.1).
- Fine detail on a face is capped by the 480p output, whatever the opening frame holds: an opening still with Laplacian 284 on the inner face gave a
  clip with 39 to 55, a soft crop (29) gave 44, a frame of the live video (94) gave 48 to 50; the live video's own close shots, made larger and scaled
  down, read 66. A mild unsharp mask (5:5:0.35) on the finished clip brings the face to the live video's figure where the background is soft; on a
  shot with a busy background it sharpens that too (measure the three layers before and after).
- A job refused by the content policy is refused at submission, within a minute: the house script prints
  content_policy_violation, its state file has no request id and no credits line (C20_DANCE_EN S01a_t1, 2026-12-28; the
  second job of the same batch, with the same sheets and one of the same voice samples, was made).
- Refusals: HappyWan's content filter is not measured. Keep the words of product_and_policy.md 5 out of every clip
  prompt. The start text names refused jobs for an accent named by a nationality or a negation, and for a face made
  outside our Comfy account. [start text]
- One measurement of that filter, from another editor's finished ad (UK2.5 S2, 21 HappyWan jobs on 2026-12-17, the
  prompts read from their `.json` on Drive; C20_DANCE_EN): every job was made although its prompt had "belly" (21 of
  21), "waist" (20), "bodies" (21), "hips" (8), "legs" (5), "chest" (3), "from behind" (2) or "bed" (1), most of them in
  the outfit and AVOID lines ("a big round belly at the waist", "a bare belly"). So these words did not refuse a
  HappyWan job; the Meta rules on what the picture may show stay as they are (product_and_policy.md 4).

- A turn under a partner's arm takes the camera with it: the frame arcs round the pair although the setup line says
  locked off (C20_DANCE_EN: 133 px in 3 s in a wide, 312 px in 6 s in a medium two-shot; float_check.py), and after the
  turn it keeps swaying with the dancers (2.5 px of jitter). The finished ad's own dance shots, made by a colleague on
  the same model, do the same (105 to 260 px, 1.7 to 4.2 px). Plan a dance turn as a moving shot and smooth only the
  held part after it (steady_shots.py, the move kept), or keep the turn out of a shot that must hold.
  What holds the camera through a turn (C20_DANCE_EN, 2026-12-29, two of two): the shot made between one and the same
  first and last frame (tools.md, a held insert on HappyWan: no reference images, no sound, through cc_comfy.py), the
  frame taken from the settled end of the take that moved, the prompt saying what happens in between and that the shot
  ends exactly as it began. A medium two-shot with a full turn under his arm: 272 px before, 3.9 px as made; a wide
  with a turn that fails: 103 px before, 0.5 px. The people, the clothes and the hall came from the frame alone (5 s
  and 3 s, 0.25 and 0.15 USD); a fitted dress flared out during the turn and was fitted again at the end. It suits a
  silent shot only: such a clip takes no voice sample.
- A sideways move asked for in a row is made (the finished ad behind C20_DANCE_EN, another editor's prompts, measured
  2026-12-30: 19 rows asked for one, 16 came out; craft.md 3, Sideways moves, has the rules; L700). Her rows read: the start
  framing, the action, then one short camera sentence, then the line; one such row among the six to ten of a clip.
  - A slow arc: 6 of 8. "smooth arc to the right" from a medium single over the listener's shoulder, "smooth arc
    around the table to the right" and "smooth arc to the right, moving in on <Name>" from a two-shot over the table,
    "smooth arc around her to the right" on one woman at the hob under a voice-over: each ran for its whole row (3.4
    to 4.6 s, one line of ten or eleven words) at 0.1 to 0.25 frame widths a second, 0.5 to 0.8 of a frame width in
    all (one swung at 0.8 a second in its middle and travelled 1.4), started in the first frame and was still moving
    at the cut. The sides of the two people held and nobody was added, except the husband of the next row, who walked
    in before his row began. Came back held: "quick arc around her" with no direction and no end, on one woman who drinks
    from the cup (25 px).
  - A fast arc round a pair that turns or embraces ("fast arc around them", "arc around them, pushing in"): 3 of 3,
    about one frame width a second for 2.4 to 3 s, in and out on the move; nobody speaks in them, one runs under a
    voice-over.
  - A whip pan ("whip pan across their faces", "along the faces", "following him", "to the right following them"): 4
    of 4, rows of 1.2 to 1.6 s with "No one speaks"; 2 to 3 frame widths a second at the peak, about two frame widths;
    one landed and held its last half second, one was still moving at the cut.
  - With a walk ("fast dolly following them", "fast tracking shot with her"): 2 of 2; the walker stays in the frame
    and spoke a three-word line in one.
  - A pan to a hand or a thing and back inside one row: 1 of 2 (the hand that points at a chair came out, two bursts
    of 2 frame widths a second within 1.6 s; the pan with the cup across the table came back as a small push-in).
  float_check.py reads the slow arcs as 320 to 380 px of travel with 1.4 to 4.8 px around the smooth path; part of
  that is the near things sliding against the room, so judge an arc's smoothness by eye before smoothing it.
  Our own wording (test T15, 2026-12-30, a held clip and an arc clip of 5 s from one prompt, 52.75 credits each): the
  SETUP line of shot_spec's arc_right with ends_on, the same sentence in the row with its times, 'a single continuous
  shot ... in which the camera travels slowly in one smooth arc' in FORMAT, the end size in FRAMING and the end frame in
  HEADROOM made the arc on the first try: 0.06 to 0.23 frame widths a second for the whole 5 s, 0.67 of a frame width,
  moving in the first and the last quarter second, as even from frame to frame as the other editor's (0.57 px against
  0.54 to 1.17). It went from the medium two-shot to a close over-the-shoulder on the speaker, both on their screen
  sides, the kitchen's own window coming in behind her; the 9 words came whole at 1.3 to 3.4 s (written at 0.4) with
  the lips moving through the move; her eyes stayed at 36 to 38 percent of the frame height while her face grew from
  13 to 27 percent. The held twin spoke the same words at 1.7 to 3.7 s and floated 4.7 px. shake_check.py on the band
  above the heads reads such an arc as 2.7 px of jitter because the band slides and scales: it is no shake figure
  for a move that closes in.
  Tests T21 and T22 (2026-12-30, one silent 4 s clip each, 42.2 credits): the whip pan wording (whip_pan_right with
  ends_on) travelled 1.9 frame widths along four seated faces in their written order, 1.5 frame widths a second at the
  peak, from 0.25 to 2.0 s where 0.8 to 1.8 was written, and held 1.8 s on the named face (her eyes at 33 percent);
  two villagers without a sheet came from their two lines of description. The orbit wording (orbit_right) ran at one
  even speed of 0.22 to 0.34 for the whole shot, 1.06 frame widths in 4 s, both faces, the joined hands and the fitted
  dress whole; the pair's own turn showed the lead's back for 1.7 s. Both are steadier from frame to frame than the
  other editor's (1.5 and 0.3 px against 2.8 to 5.6 and 2.3 to 3.7) and slower: her wording said 'whip' and 'fast'.
- A frame of the clip before, passed as an @image for the look, carries that clip's inventions on: a ring the model
  put on her hand in the dance clip came back in the push-in made with its frame (C20_DANCE_EN S04a and S04d take 2).
  Look at the frame for such details before it is passed, and name the state in CHARACTERS ('plain bare hands').
- A glowing after in a close shot: 'a slow, radiant, knowing smile that opens into a soft laugh, her head stays level
  and her lips part only a little' gave a closed-lip smile, then a natural laugh with the head level; 'she laughs out of
  pure joy' had given a wide-open mouth with the head thrown back, which no face survives (C20_DANCE_EN S04d).
- The team's 16:9 sheet (2560x1440, sent 1920 wide) works as @image1 beside 9:16 sheets of the other characters: the
  face of its large portrait, make-up and hair included, came back in both clips on the first take.
### Sound
- With sound on, it makes the sound of what is in the picture, on the frame: the room, steps, a chair pushed back,
  someone sitting down, paper torn, a pour, a scoop and a stir. That sound comes first: voice isolation keeps only the
  words, and own_sound.py (run at the end of finish_wan.sh) lays the clip's own sound back under the finished voice,
  the model's steady hiss taken out first (dehiss.py). The bed of every place is built from the clips' own
  background, never ordered as an ElevenLabs room tone (editor 2026-12-22 for a quiet room, 2026-12-30 for every place;
  tools.md, Room tone and footsteps). [L368, L526, L701]
- It also adds what nobody asked for: a tonal bed, swells, stings and music-like notes, also under silent reaction rows
  and when the prompt and the negative prompt say no music, and a steady hiss (over -52 dB against the speech it is
  heard as static). The music-like parts are not kept: the ad's music is one bed laid in the edit, its source asked (R31). [L297, L323, L609]
- A sound the prompt asks for comes back quietly in a clip made silent with a silence file as its only audio
  (C20_DANCE_EN, 2026-12-28): the four wordless clips sat at -34 to -45 dB against -26 dB for the speaking ones, and
  'Background: the laughter of the villagers around her' gave a snicker of a few people at -41 dB (sound_tags.py), not
  a hall laughing. A crowd sound the story needs (the brief's 'Everybody laughs') is planned for the edit from stage 1,
  with its source named in plan.json "sound".
- What it cannot make on purpose (the designed effects of the edit: a sting on a hit, a whoosh on a transition, a boom,
  placed on the cut frames; the sound of something that is not in the picture: a door in another room, a phone off
  screen) is first written into the clip that needs it, then taken from another clip's own sound or from drama-ad's sfx
  library; an ElevenLabs sound effect (el_sfx.py) only on the editor's yes for that item (R31, editor 2026-12-30).
  [L498, L701]
- Its commercial licence is unconfirmed, and its own sound already goes into finished clips: ask whoever holds the
  Comfy contract. The clip's own voice is kept and finished by the ad's voice chain (R45). [L297, L284]

### Price and time
- Billed 10.55 Comfy credits a second at 480P, every clip exactly its seconds times 10.55: 6 s 0.30 USD, 20 s 211
  credits, 44 s 464.2 credits. The same with sound or silent, with or without voice samples, through the house
  comfy.py or cc_comfy.py. At 211 credits to the USD that is about 0.050 USD a second, 48 percent of Seedance.
  [L277, L445, L407, L405, L284]
- Measured: 480P, 6 to 44 s, 5 to 7 reference images, Audio 1 alone or with two samples, and silent clips. Not
  measured: clips of 2 to 5 s or of 45 s, more than 7 images, Prime (Command Center's estimate only: about 0.068 to
  0.071 USD a second, as in cc_comfy.py), 720P (never used: 480p only), and whether a refused job is billed. Command
  Center's free estimate gives 0.10 to 2.35 USD whatever the length: price from the seconds instead. [L277, L281]
- A clip is billed for every second, silent rows included: the 2.2 s before a second speaker and the 3 s after the
  last line (Timing above) are in the price, and silent inserts and flashbacks cost the same per second as spoken
  clips. [L445, L424, L284]
- Time: a clip took about 4 to 20 minutes, but queue times swing within a day (a 13 s clip took 35 minutes while its
  status stayed IN_PROGRESS). Run batches in the background, check the status before assuming a fault, and never
  resubmit: that pays twice. cc_comfy.py makes the clips of one run one after another; about six runs side by side,
  balanced by seconds, made 18 clips (466 s) in about 35 minutes. [L284, L347, L371]
- The result sits on a host a cloud session cannot reach; cc_comfy.py fetches it through Command Center's file address
  (process.md 10). [L277]
- Clip length (editor, C20_MUSEUM_DE, L702): clips as long as the model allows, up to 45 s. One clip carries a whole stretch of a scene at one
  place with its shots as rows; a new clip starts only at a new place, at the length limit or where the references change.
- Lips along a long clip (L746): over about 20 s measure the lips against the voice in every shot (lip_env.py), the last ones above all, because
  their lead can grow. When every shot leads by more than the ad's approved clips, the clip's own sound goes earlier by the difference (free, one
  to two frames) and the captions run again.

## 3. Seedance 2.5 (ads started on it)
Everything here was measured on Seedance and is unproven on HappyWan until a HappyWan clip shows it (section 2). [L281]

### The call
- The team's template is the call: `drama-ad/reference/seedance_prompt_template.md`
  (byteplus/dreamina-seedance-2-5-260628, 480p, 9:16, generate_audio true, watermark false, whole seconds; the sheets,
  the location and the product as reference images, the scene audio as @audio1). A clip runs 4 to 30 s.
  [seedance_prompt_template.md, comfy-router]
- Our rules for every prompt hold here too (R17 to R24, R37, R40, R44), and every template line we replace is in
  overrides.md. [overrides.md]
- A TIMING line in every spoken clip: "every line starts at the time the STORYBOARD names, no line later than written"
  (Timing below). [L153]
- Reference images are between 0.4 and 2.5 wide to high: a narrower crop is refused as invalid_input, and nothing is
  billed. [L181]
- A reference_audio is at least 1.8 s long: a shorter one is refused before billing, so a short insert gets its line
  with a lead-in and tail. [test_bench.py; formerly process.md 3]
- Routes: the house comfy.py takes audio references for Seedance since 2026-12-15 and names the images "reference image
  N" in the order of its refs; cc_comfy.py sends the template body as it is, with @imageN and @audio1 in the prompt
  (R42, process.md 10). [L338, comfy-router]
- Higgsfield runs the same model (seedance_2_5, mode omni_reference, 480p, 9:16, bitrate_mode high, whole seconds, 4 to
  30 s; 3 credits a second, an image 1.5 credits), only on the editor's explicit decision: it has been out of use since
  2026-12-09, and the team's comfy-router forbids it for team work. The prompt names "image reference N" and "audio
  reference 1" in upload order (hf_prompt.py converts a prompt, hf_put.py uploads); quote with estimate_video_cost and
  send its quote_ref; note the cost with td_aicc_cost (R42). Like-for-like pilots matched the picture, the format and
  the voices within the take's own variation. [L137, L140, L139]
- Price: about 0.105 USD a second at 480p (the team's table: 0.1028 to 0.1086), 3.15 USD for a 30 s clip; in Comfy
  credits about 21.8 a second (a 6 s clip 131.05 credits, 23 s about 500). Estimate = spoken minutes x 60 x 0.105, plus
  10 to 15 percent for tails and lead-ins, before regenerations. [L4, L177, L277]

### Timing and speech
- Seedance starts speech late and squeezes the rest: first words about 2 s late in long clips (2 to 3 s seen in the
  engagement cut), 1.3 s late even in a 4 s single-line clip, so line ends run over the next person's shot. With the
  TIMING line it kept the take's times and even ran 3 to 5 percent early, while cuts came 0.4 to 1.2 s before the row
  times: keep the line and, where the next shot shows another person, end the row 1.0 s after the last word. Silence
  padded at the head of the audio for an establishing beat became a longer silent look: make that beat its own silent
  shot or clip. A late start in a cold-open hook is trimmed in the edit (from about 0.3 s before the first word), not
  regenerated (R30). [L153, L111]
- In a 30 s clip with ten or more rows the lines ran later and later, and the last short line was dropped without an
  error: keep at least 2.5 s free after the last line, or give a short closing line to a speaker whose back is to the
  camera, so the take can be laid in for free (R27). [L298]
- It can stretch a short patch's speech (0.75 s late after the first word), so a picture-only splice cannot find the
  shift: compare the patch's word times with its audio first, and when they differ use the patch with its own sound
  as its own edit-list entry, finished like any clip. [L251]
- It voiced again a sound that leaked from the take into the next scene's audio (the s of the last word): check the
  first 0.3 s of every clip and start its edit entry after such a burst. [L254]
- A soft laugh or breath tag at the start of a line can come back as a spoken extra word ("just just"), which the
  recogniser does not report: when two bursts sit before a line's first word, mute the first in the voice and start the
  shot just before the real word (process.md 7, Voice chain). [L321]

### Voices
- Crying lines come out far above the take in pitch: 25 to 44 percent for one lead whose spoken and shouted lines
  stayed within 12 percent, and 60 to 95 percent on a shouted, crying hit line, also with "at the same pitch" in the
  prompt. A regeneration does not change it: tell the editor once and let them listen; a line that sounds like another
  voice is repaired as R27 says. [L114, L128]
- A transformed lead's voice can drift far from the cast voice in the after clips (21 and 36 percent higher, where it
  was 19 percent lower before): run voice_check.py on every clip and ask the editor to listen; a voice that drifts too
  far is fixed by a priced regeneration of that shot, never by laying the take over the mouth (R27). [L269]
- It follows the take's register: a patch made from the same audio repeated a voice change exactly. When the editor
  hears a voice change inside a clip, compare each phrase with the same phrase in the take first; when the take itself
  changes register, re-record that line, let the editor hear old against new, then regenerate. [L278]
- Voices can turn dull towards the end of a clip (the last lines 7 to 10 dB darker above 4 kHz than the speaker's first
  line), and a retake was dull at the same lines. Compare each line's bands with the speaker's first line; the chain
  "restore" matches the tone to the take by itself (process.md 7, Voice chain). [L271]
- A colleague's prompt-writer says Seedance 2.5 ties the voice to the character sheet it sees, so the very same sheet
  file (same path, never a re-saved copy) is passed for a character in every clip; untested for us (test bench,
  same_sheet_voice). [formerly craft.md 6; test_bench.json]
- In a crying take it barely moved the lips, so a one-take of an emotional change read as voice-over; a silent bridging
  beat between two shots worked (process.md 6). [L256]

### Picture and staging
- When a speaker "looks at" another person it may show what she looks at instead of her: write that she is on screen,
  face visible, while she speaks, and that the POV comes only after her line. [L21]
- In an over-the-shoulder shot with the speaker's face at the frame edge it moved the listener's lips to the speaker's
  words: stage a whispered or close line as a close profile two-shot with both faces visible, then over-the-shoulder
  shots, and write that the listener's lips stay closed. [L250]
- In one of four over-the-shoulder shots longer than about 3 s it drew the shoulder as a third body and showed the
  speaker from behind (craft.md 3: over-the-shoulder only for lines up to about 3 s). [L158]
- In a voice-over clip a close shot where she looks straight into the camera came back lip-synced in 1 of 2 uses: keep
  her eyes off the lens when the line must stay voice-over, or plan it as spoken to camera. [L169]
- A listener's "laughs softly", "laughs through a wince" or "caught out" in a two-shot during an explanation became a
  broad open laugh with sound: write listener reactions small and closed-mouthed (a slow nod, a small knowing smile,
  her lips stay closed); a laugh belongs only to a line whose tag asks for it. [L324]
- It added unasked push-ins to held rows; "one held shot, the camera locked off and perfectly still from the first to
  the last frame" stopped them (craft.md 3). [L263]
- With only the 16:9 master it cropped off what a person stands at or leans on and left a stray piece (one step
  without stairs): the wide gets its own 9:16 reference with the whole element (process.md 3). [L120]
- It can stand a seated person up in the wide: check posture between a clip's wide and its close shots, and cover the
  stretch with the same setup's wide from a sibling clip of the place (faces too small for lips), sound kept, when that
  part is not used elsewhere in the cut (the start text uses each shot once). [L245]
- It sometimes cuts inside a clip from a person to the same person in nearly the same framing, a jump no check
  catches: read the frames on both sides of every shot change it made, and cover the jump with a 1.3 to 1.6 s insert
  not used elsewhere while the sound runs on (R27). The lesson's other fix, a punch-in of 120 percent, is over the 115
  percent limit of craft.md 3. [L244]
- A line that points at the body ("right here, on my belly") made it put both hands on the belly in an MCU whatever the
  row said (Meta body focus): frame that phrase shoulders up with the hands below the frame; in a finished clip crop in
  on the un-subtitled _TV file and burn the subtitles again. [L237]
- A heavy lead who sits in an armchair or a visitor's chair came back framed to the waist with the belly in the middle
  of the frame; at a desk it stayed hidden: keep a desk or table edge in the lower third and write it in the row
  (speaker sizes: R25). [L240]

### Props and product
- After a beat takes a ring off, it put the wedding band back in later clips although KEY PROP said "a bare ring
  finger": keep his hands below the frame in close shots after the removal, check every clip's hands, fix a ring in a
  finished clip with a crop-in above the hands, and check each insert of a later part of the story for the state it
  shows. [L268]
- Two silver cups standing on a table between two seated people came out as steel mugs with handles despite the lock
  line and the reference, while one cup held in a close shot was right; a prop named only in words was replaced by
  what the approved clips showed, and a location still with another day's props brought them back. One Seedream still
  of the dressed table, an edit of the people-free location still, passed as the location reference, fixed both.
  [L299, L298]
- Raised glasses came out oversized in wides; editing the first frame with Seedream and generating from it fixed it
  (product_and_policy.md 3). [L258]

### Policy and refusals
- The words of product_and_policy.md 5 come from BytePlus Seedance's content policy, which refuses them even when
  negated; Seedream accepted the body wording of a character sheet. [product_and_policy.md 5, L92]
- Jobs with photoreal sheets were refused (content_policy_violation, not billed) with an old Comfy key and accepted
  with a key with updated permissions (tools.md, cc_comfy.py section). [L19]

### Pilots that held
- A single-shot cold open: frame one described in the row ("from the first frame her eyes are full of tears, her jaw
  is clenched"), the partner only as a soft edge (his shoulder and raised wine glass at the right edge), the key prop
  named softly out of focus behind her, and the beat after the line as visible actions ("her chin trembles, her eyes
  overflow"). "Close-up" came back as a medium close-up. [L112]
- A 3D animated pilot: the full template in animated words (FORMAT "a stylised 3D animated British feature film", LOOK
  "exactly as the character sheets and @image4"), the story prop as its own reference with its hand-over times in KEY
  PROP, a hit reaction CU in the pause after the line, and a two-shot in depth for a hit answered without a pause.
  [L232]

## 4. Muse 2.0 (the agreed test, from 2026-12-21)
- Only on the ad agreed with Maša as the Muse 2.0 test; that ad stays on Muse to its end (section 1). [L492, L286]
- Nothing is measured yet: before the first job, check that the task's comfy.py lists the model (`python3 comfy.py`)
  and read its fields and price through Command Center (GET .../v2/models/<model>/openapi.json, POST .../estimate, free;
  R42). Write what the test teaches here: the call, the limits, the timing, the voices and the price, each with its
  lesson.
- First impression from the team's comparison (Luka, 2026-12-18): HappyWan reads like a Hollywood blockbuster, Muse
  more like a telenovela; the target is a TV series scene (craft.md 9). [L491]
