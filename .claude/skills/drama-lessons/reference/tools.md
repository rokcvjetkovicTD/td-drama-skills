# Tool notes by script
Notes on our tools and the team's, moved out of the lessons store and process.md 8 on 2026-12-18: read a tool's section
before running it and when it fails.
Rules live in SKILL.md, not here.

## Voice library and voice_studio.py
- Shortlist from the pool, not with 'search' (it mixes in high_quality and foreign-accent voices): page shared-voices by
  language, accent, gender and age, page_size 100; keep category professional and the exact accent [L384]
- The pool query by language still returns voices whose own language is another (their accent can also read
  'standard'), and it stops at 1,200 rows a pool: keep language == the market's code and the exact accent on our side.
  German, 2026-12-22: 206 professional previews with acting, conversational or social tags, 66 without a defect, about
  25 of those not sold as agent, sales, announcer or narrator voices (8 women of middle age, 1 older woman)
  (C20_OMA_DE)
- Drop service and regional voices by their descriptions, then measure every preview with voice_studio.py. An older
  woman: read the descriptions (older, mature, senior); age 'old' held almost no professional British women [L384]
- In a cloud session a preview_url on api.us.elevenlabs.io is refused: fetch the same path from api.elevenlabs.io with
  an xi-api-key header (the proxy fills it); storage.googleapis.com previews download directly [L349]
- A picked voice must be in the workspace before any take: GET /v1/voices/<id> answers 400 voice_not_found when it is
  not. Keep public_owner_id from the shared-voices answer when shortlisting [L392]
- After the editor's yes: POST /v1/voices/add/<public_owner_id>/<voice_id> with a new_name (free, same voice id). It
  changes the company's shared workspace: ask once, with the first take's credits [L392]

## Whose voice is it: speaker embeddings
- Pitch alone does not say whether two recordings are one voice. A speaker embedding does, well enough to rank: `pip install --target <scratch>/pyx
  --no-deps resemblyzer webrtcvad-wheels` (its checkpoint needs torch.load(..., weights_only=False)), sound at 16 kHz mono through preprocess_wav,
  embed_utterance on 5 s or more, the dot product of two embeddings. Read on C20_DUBAI_DE (2026-12-28): one voice against itself 0.91 to 0.98
  (two halves of its lines; a clip against its guide take 0.96), a library preview against the same voice's own takes 0.80 to 0.87, two
  different women or men 0.61 to 0.77. Lines under 3 s rank unsteadily: pool every line of a speaker.
- Clips of one video model sit close together, so the scale above does not carry over to them unchanged (C20_DANCE_EN, 2026-12-29, lines cut by
  their times from a Demucs voice stem; a line cut a little wide would add to it): in a finished HappyWan ad the lead's lines in the hall read
  0.92 against the rival's lines of the same clips, two different women, and 0.89 against the lead's own voice-over from another clip; in our
  new clip the lead read 0.70 against the other woman of that clip, 0.81 to 0.83 against the lead's lines in the finished ad, and 0.77 to 0.81
  against the 2 to 3 s samples she was made from. Use the figure to rank candidates and to spot a clear miss (under about 0.75), never as proof
  that two clips share a voice: give the editor the times to listen to.
- Finding the voices of a finished video in the workspace: `GET /v2/voices?page_size=100` with next_page_token (1,792 voices, 18 pages), every
  preview_url fetched (api.us.elevenlabs.io rewritten to api.elevenlabs.io; 257 MB in 45 s), one embedding per preview (about 4 minutes for
  1,742), ranked against each character's pooled lines. A top match at 0.86 to 0.87 with several entries of one actress beside it is a
  likely source; a flat top at 0.80 to 0.81 says only 'nearest'. The surest source stays the first maker's voices.json.

- `voice_who.py <voices layer> <phrases.json>` ranks every line and half line of a cut against the pooled voices of all speakers: on the film a reviewer sent back
  (C20_OMA_DE, two women, 2026-12-31) it named both swapped sentences (0.70 against 0.90) and nothing else but labels cut_layers.py had given the wrong
  speaker (a line that opens on the listener's name). `voice_to.py` gives such a sentence its own speaker's timbre back, free, performance and lips kept.
  A sentence of about a second can stay between the two voices after that (0.77 against 0.77): genuine stretches of 1.3 s read 0.07 to 0.19 nearer to their own
  speaker in this ad, so measure those first and hold the repair to them. What got there: the same voice_to.py on the speaker's own ElevenLabs take of the line (the
  guide HappyWan followed: 0.92 s against 0.94 s), stretched word by word onto the clip's words (Praat, pitch-synchronous; plain atempo cost naturalness,
  P808 3.2 against 3.8). Then let large-v3 read the last word: 'ihm' came out as 'ihnen' in three of the versions.

## Takes: take_align.py, take_squeak.py, take_pitch.py
- One take per line (O7) with the team script unchanged: `el_dialogue.py N<nnn> <n> <n>` (take id N001 for line 1),
  four at a time with xargs -P 4 and no retry; 79 takes took 67 s. Then one take_squeak.py run per speaker with that
  voice's library preview as --ref (three runs at a time, about 25 min for 9 min of takes) (C20_OMA_DE, 2026-12-23)
- take_squeak.py's own tracker reads creaky and hissing frames at its shortest lag (668 Hz): a p90 near 600 Hz with
  no squeak listed is that, not a squeal (runs under 0.2 s, 11 to 22 percent of a woman's voiced frames). Its pitch
  FAIL compares with the preview, which can sit far from the same voice's takes (L556): judge pitch with take_pitch.py
  against the speaker's own median (C20_OMA_DE)
- A [pause] tag in a German eleven_v3 line measured 1.2 to 2.6 s of digital silence (20 lines): plan it as clip
  seconds or shorten it in Audio 1. A one-word line ending in an ellipsis came out with an open last vowel
  ('Sabine …' heard as 'Sabina'): write a full stop instead (C20_OMA_DE)
- Lay, cut and measure speech by its times in the sound (10 ms energy, words stretched to their loud run), never by
  align.json or ElevenLabs segment marks, nor by subtitle rows alone [L204, L242, L249, L273, L342, L375, L378]
- align.json drifts later in a long take: a voice-over laid by it lost word ends (line 82 aligned to end at 42.14 s,
  speech ran to 43.55 s), and take_pitch.py on drifted times read the wrong stretch [L273]
- To patch a take with a better line from another recording, cut both files at a silent point (the quietest 60 ms near
  the middle of a pause, from word times), never at ElevenLabs segment times [L342]
- Add a last line to the end of the file; then run take_align.py, transcribe every join and rebuild takes/<id>.json from
  the alignment so take_pitch.py still works [L342]
- After every take run take_squeak.py takes/<name>.mp3:<line> ... --ref <a calm sample of the same voice>: it flags a
  whispered line (under 45 percent voiced), a squeak and a pitch over 20 percent from the ref [L393]
- A pitch FAIL from take_squeak.py on a pleading man's line (154 Hz against his calm sample's 108) came from its tracker
  counting breathy and strained frames: take_pitch.py measured the same line at 97 Hz, his usual. Check a pitch FAIL with
  take_pitch.py before re-recording (C20_GIFTTAG_EN line 31, 2026-12-22)
- ElevenLabs voice segments can end before a line's last syllable ('anniversary' ran past its mark into the next
  speaker's segment): find each line's onset after the previous line's sound has ended, and its end back from the next
  line's onset, keeping the word's own decay (at most 0.3 s, never the other speaker's next breath), then run
  line_edges.py and Whisper on every file (C20_GIFTTAG_EN take N3134)
- Excited tags move a woman's pitch as much as crying tags: [amazed], [stunned, then excited], [eager], [proud] and
  [playful] put Charlotte at 300 Hz in one take against 180 Hz in her calm takes (+65 %, another person by the 20 percent
  rule); [softly, to herself] and [quiet, realising] gave Sarah whispers at 83 to 90 Hz. Measure every take with
  take_pitch.py per speaker before any clip and re-record with plain tags (C20_GIFTTAG_EN L07, 2026-12-22)
- Two lines that touch in a dialogue take (no pause between them) leave line_edges.py flags on both cuts: move the cut
  to the quietest 5 ms within about 0.4 s after the ElevenLabs mark (C20_GIFTTAG_EN N3542 at 5.39 s, N4451 at 22.62 s)
- A squeak is 0.25 s or more of periodic sound above 300 Hz (man) or 400 Hz (woman); never judge it from a pitch
  tracker's peaks, which sit at the tracker's upper limit on breaths and whispers [L393]
- Tags like 'panicked, desperate, under his breath' give a whispered line on eleven_v3; re-record with plain tags that
  still carry the emotion ('low, hurt, voice tight', 'quiet, stunned'; R15) [L393]
- take_align.py can miss the last short line of a take (cov=0): transcribe the tail with the medium model and set the
  line's times in `<take>.mp3.align.json` by hand instead of re-recording.
- take_align.py can also start a line late when its first word is a shout or a number the recogniser writes as digits
  ('Oliver!' 0.5 s; '22 Christmases' 0.76 s, so takes/lines/040 began on '-two' and Whisper heard 'Two'/'few
  Christmases'). When the Whisper check of Audio 1 changes or drops a line's first word, find the take's energy onset
  before the aligned start (the loud run that holds the word) and cut the line again from takes/<loc>_iso.mp3 with
  ffmpeg -ss <onset - 0.02>; the old file was a plain cut of that take (C20_NEIGHBOUR_EN line 40, 2026-12-21)
- `line_edges.py [<first> [<last>]]` lists the line files whose first or last 50 ms is nearly as loud as their speech:
  cut inside a sound. Run it before each batch on the lines the batch uses and re-cut a flagged word from its source
  take to the energy boundary (C20_NEIGHBOUR_EN: 20 of lines 41 to 113 flagged; line 53 'Coffee?' had lost its rising
  end, the source still loud 0.25 s past the cut). A breath at the edge is harmless: listen before re-cutting
- `take_breaks.py <file>[@start+seconds]` names the places where a loud vowel loses its period for 25 to 250 ms and comes back:
  SKIP = two within 0.35 s (the ear hears a skip, the model copies it), LISTEN = one place (a cry, a hard start, a glottal t
  read the same: the editor's ear decides). `--clip <id>` reads the guide lines of a clip, `--compare` ranks several recordings
  of one line. take_squeak.py and preflight.py run it by themselves. C20_GIFTTAG_EN L07j (2026-12-24): the take of 'You will
  think I'm crazy.' fell from 207 to 100 Hz twice (50 and 90 ms); the paid clip had both breaks at the same words. Of the ad's
  34 line takes only this one is marked SKIP. The second recording of the line, already paid for, was clean. With no
  clean recording: ask for three new ones of that line alone in one go (about 0.5 credit a character each) and run --compare on them:
  of five recordings of 'I thought you had surgery.' one was clean at 'thought you', of four of line 49 three.
  An ad made with takes: the model copies a fault of the guide take at the same words, and a word standing alone after half a
  second of silence is swallowed; so before a clip is priced its guide lines are read, every recording of the line that is
  already paid for is compared, and the editor gets the clip's exact guide audio with the price (editor, L591).
  A single LISTEN where a word ends in t and the next begins with a vowel is a British glottal t, not a fault: 'what I'm' (130 ms
  rough) in a take, and 'accident in', 'different about', 'that is' (60 to 100 ms) in three clips the editor had approved
  (C20_GIFTTAG_EN, 2026-12-28). No new recording for it: name the second in the guide mp3 and let the editor hear it.
  In a line of one to three words a LISTEN counts more: with a second, unmarked recording at hand take that one. 'How many?' marked at 0.43 s, its
  pitch up 4 and down 11 semitones within a quarter of a second, was 'very robotic' to the editor; the unmarked one, one even fall of 6 semitones,
  was chosen (C20_GIFTTAG_EN, 2026-12-30).
- A word that stands alone after half a second of silence ('... Christmas, | and | he gave it') was swallowed by the model; in
  the recording where it follows at once Whisper is sure of it (0.85 against 0.55). Compare that number between recordings.
- Before the price: join the clip's guide lines as the model gets them (pauses shortened to 0.6 s) into one mp3 and send it.
- About one single-line eleven_v3 take in four ends inside its last sound (the file stops while the last vowel or nasal is still at speech level:
  12 of 40 takes on C20_DUBAI_DE, 2026-12-24), so line_edges.py flags the cleaned line although every word is there. A raised-cosine fade over
  the last 130 ms plus 50 ms of silence gives the word a natural release and passes the check (70 ms did not); keep the unfaded file aside and
  transcribe the last word again. Tags did not change a voice's speed: three recordings of a 16-word line ran 6.2 to 6.6 s of speech.
- A trailing ' [pause]' in the spoken text can let a single-line take run out instead of stopping inside its last word: line 20 fell from -5 to
  -28 dB in its last 50 ms, but a second line still stopped at -8 dB, and one recording with it came back 12 s long and 20 percent higher. Worth one
  try on a line whose last syllable the fade would eat ('deiner' read as 'dein...' after the 130 ms fade); check the end and the pitch again
  (C20_DUBAI_DE, 2026-12-28).
- preflight's WARN level wants Audio 1 at -16 LUFS: level the guide lines per speaker (one gain for all lines of a speaker, from the loudness of the
  lines in a row), keep the unlevelled files aside, then run comfy.py --dialogue again. A new voice came at -21.3 LUFS, the two others at -16 and -17.
- Voice isolation bills a sound under 4.6 s as the 5.3 s it is padded to: clean the short takes of one speaker in one file (the takes in a
  row with 0.6 s of silence between them, cut apart again by their known offsets) and pay for the real seconds (C20_DUBAI_DE: 16 takes, 64.6 s).
  A measurement cannot hear; the editor can, before anything is paid.

## previs.py: the moving storyboard
- It reads each setup's "cam", "aim" and "lens" from the setups file itself, not from blocking/<Lxx>_cameras.json: a setup that
  blender_set.py placed on its own stops it with KeyError 'cam', and a hand-placed one without "lens" with KeyError 'lens'. After the
  last blender_set.py run copy the three values of every setup from <Lxx>_cameras.json into the setups file, run shot_spec.py again, then
  previs.py (C20_DESSERT_EN L05, 2026-12-30). An INSERT row shows an empty grey frame unless the previs file gives it a prop that someone holds.
- Since 2026-12-24 it seats everyone the setups file marks "sitting" (0.40 m lower, as blender_set.py builds them): before, every mannequin
  stood, and at a dinner table the close setups showed a torso or a frame filled by the foreground person's back (C20_DUBAI_DE L01). A "z"
  in a position still wins.
- A line that runs on over the next shot is split at a pause into two entries of the same file ("from", "to"), one per row. Footage that
  already exists (the body of an intros-only iteration) is joined after the storyboard with ffmpeg concat at 540x960, 24 fps, 48 kHz.

## cc_comfy.py and Command Center jobs
- A Seedream body without reference pictures leaves the key "image" out: an empty list passes the free estimate and is then refused with HTTP 422
  ("value doesn't match any schema"), nothing billed (C20_CURTAIN_EN, two jobs, 2026-12-31).
- A retake gets its own clip name in the batch ("clip": "S10_t2"): the job is remembered per name in tmp/<clip>.cc.json, so a new
  body under the old name is not sent; the old file is fetched again and the run says ok within seconds, nothing billed (C20_DRIVEWAY_EN).
- Read the house script's usage by running it without arguments (python3 comfy.py), never with cat or sed: the file carries
  the task's token, and its first 60 lines print it into the session
- HappyWan "edit": true changes a supplied clip and bills its source seconds as well (a 4 s shot costs 8 s). Not tried with a
  line in Audio 1 yet: a test first, priced and asked (R39)
- router.py batch in the old format (`{"model", "body", "clip"}`): a body's `@file:` paths are passed on as written, and comfy.py
  runs in the kit folder, so a path relative to the ad folder is answered 'refs are at most 10 image files that are there'
  (nothing is sent or billed; seen 2026-12-29 on a still, with '.' and with the full ad folder as the project). Write the
  full path after `@file:`, or use the new jobs format, whose refs are made absolute. `estimate` does not catch it.
- router.py batch in the new jobs format: give the project as its full path, never `.`. With `.` a bare `out` becomes
  `./images/<name>`, comfy.py resolves it in the kit folder and stops on 'No such file or directory:
  ./images/<name>.comfy.json.part' before anything is sent (nothing billed; costs.csv gets a failed row without a request
  id). The same batch with the full ad folder ran at once (C20_MUSEUM_DE, 2026-12-30).
- HappyWan (wan/happywan): 2 to 45 s, 480p, image references, first and last frame, audio at the same price. What the
  task's comfy.py takes changes: read its usage first (process.md 10) [L277]
- HappyWan billed 0.050 USD a second at 480P on every job so far (about 10.55 credits a second); Command Center's free
  estimate ignores the length (0.10 to 2.35 USD at 480P): price from the billed figure [L277]
- HappyWan extend (reference_task_type extend, video only, L520) bills the reference video's seconds as well, at about
  the same rate. C20 B14_p2: 6 s out + 3 s in = 94.95 credits, about 0.45 USD. cc_comfy's estimate counts only the output
  ($0.30-0.32), so add the input seconds yourself in the price table. Keep the reference to the 2-3 s the motion needs.
- A held insert on HappyWan (with a hand or a person in it; of things only it comes back as a photo, and small print smears at 480p: a free
  move over the still is better, still_move.py, L693): a body with media [{"type": "first_frame", "url": "@file:tmp/<frame>.png"}, {"type": "last_frame",
  the same file}], parameters 480P, 9:16, duration 2, audio false, no reference_task_type (auto) and no reference_* media;
  cc_comfy.py sends it, 21.1 credits. With both ends on one frame the state of that frame holds and the shot sways a
  little (C20_DANCE_EN S01d_t4, 2026-12-28: a gap between two hands that three text takes had closed, L618). The frame is
  taken from the clip without re-encoding: `ffmpeg -i raw/<clip>.mp4 -vf "select=eq(n\,0)" -frames:v 1 tmp/<frame>.png`.
- A body written by hand for a first or last frame holds "input" and "parameters" only: a "model" key beside them is refused at once
  (invalid_input, no reason given, no clip made); the model stands in the batch file (C20_DADBOD_EN S10a to S10c, 2026-12-31). Two different
  pictures as first and last frame make a change of state in one held shot (a battery that empties or fills, 8 s, sound on, 84.4 credits,
  the second picture an edit of the first): the change is smooth, but things that must become fewer fade out in place in the middle
  (trucks, 5.1 to 6.4 s); cut that stretch out, or show the end state in a closer crop.
- A first-frame body refused with invalid_input and `upstream_detail: unsupported public request fields: ['audio', 'prompt', 'ratio', ...]` is right
  as it is: part of the provider's servers did not take that form for a while (C20_DADBOD_EN S16a to S16d, 2026-12-31: 10 refusals in seven
  minutes, none billed, with and without negative_prompt; each clip went through at the first to sixth send). Read the reason with a GET on
  `<address>/v2/models/<model>/requests/<id>`, then send the same job again one at a time with a minute between, six times at most.
- A first frame alone (no last_frame) makes a whole silent shot from a still (C20_DUBAI_DE I1Wt, 2026-12-29): media [{"type": "first_frame",
  "url": "@file:<the still at 480x854, PNG, full path>"}], parameters 480P, 9:16, duration 5, audio false, a prompt of about 1,200 characters
  (who she is, what she does and when, what stays as in the first frame) and a negative prompt; cc_comfy.py sends it, 52.75 credits (0.25 USD),
  139 s. The clip opened on the still (correlation 0.999, mean difference 2 of 255) and held its framing, its face and its sharpness for
  the 5 s; no once-a-second double step (skip_smooth: 20 % of 5). The file comes without a sound track: give it a silent one
  (`-f lavfi -i anullsrc=r=48000:cl=stereo -c:v copy -c:a aac -shortest`) before finish_wan.sh and intercut.py.
  With audio true and the line in its row the same body makes a spoken shot (I1Sf, 7 s, 73.85 credits): it speaks in the model's own
  voice, lips with the words. That clip had two double-step patterns, every 24 and every 20 frames: run skip_smooth.py again on
  the `_smooth` file when finish_wan.sh still prints WARN jumps (the WARN turn of the first pass was gone after the second).
  preflight.py prints 'no Audio 1' and 'no sheet passed' for such a body: both stay, said with the price.
  Two speakers in one such clip work too (I1Df, 16 s, 168.8 credits, first take: a man rises and toasts, his wife answers, he
  answers and sits; 26 words right, each from its own mouth, his two lines in one voice). The lines came up to 0.6 s off their
  written seconds and faster than written (3.4 to 5.8 words a second). 'The quiet murmur of a few dinner guests' in the prompt
  came as short voiced sounds between the lines, 11 to 15 dB under the words: voice_restore.py prints LOST and intercut.py
  WARN pressed for them. Measure their pitch and run a recogniser there; without words they are the room and stay in the
  clip's own sound.
- HappyWan and HappyWan Prime take audio only as reference_audio and speak the lines again. Only wan/wan2.7-i2v with
  driving_audio plays our audio untouched: 2 to 15 s, one first frame [L315]
- wan2.7-i2v makes only 720P or 1080P and needs the audio as a public URL: it is not 480p, so it is used only with the
  team's yes [L315]
- Comfy results expire 24 h after the generation (HTTP 410 result_expired): run a stopped cc_comfy.py batch again the
  same day. An expired job is paid and lost, and cc_comfy.py stops the whole batch on it [L233]
- Take expired jobs out of the batch file (their tmp/<clip>.cc.json holds an id without done) and ask before submitting
  them again [L233]
- cc_comfy.py fetches results with the token in comfy-<task>/comfy.py, which lasts 24 h, and run refuses a file older
  than 22 h: download comfy.py again (process.md 10), then run the batch [L329]
- A run that still ends in '401 Unauthorized' at the download: refresh comfy.py and run the same batch again; the job
  resumes by its request id and is fetched, not billed twice [L329]
- A HappyWan batch through cc_comfy.py runs fastest as about six runs started side by side, balanced by seconds: one run
  makes its clips one after another, 10 to 20 min each (18 clips, 466 s, in 35 min) [L371]. A batch file started as
  one run can still be split: stop its python process (the wrapper shell alone leaves it running), then start one
  batch file per clip; the clip already sent resumes from tmp/<clip>.cc.json by its request id, nothing is sent twice,
  and each result is fetched by one run only (C20_OMA_DE S19 to S23)
- HappyWan queue times vary within a day (22 s in 8 min in the morning, 13 s in 35 min in the afternoon, status
  IN_PROGRESS): run batches in the background, check the status address before calling a job hung [L347]
- Cancelling or resubmitting a slow job pays twice; keep the free work (finishing, rough cut, next prompts) for the wait
  [L347]
- A Seedream 5.5 body carries only prompt, image, size, watermark and output_format; sequential_image_generation is
  refused (invalid_input). After a refusal move tmp/<clip>.cc.json aside, or a resend refetches the failure [L413]
- A 2560x1440 character sheet can come back with a blue-grey vertical stripe about 50 px wide between the walking view and
  the large portrait (C20_JACKET_EN, 2026-12-30: 5 of 9 sheets, at x 1437 to 1520). Before a sheet goes into sheets/, look
  for columns between x 1300 and 1700 that are bluish over the whole height (blue minus red over 22) and fill them from the
  two columns beside them: a local fix (R13), the untouched file stays in images/.
- Print a td_task answer only through a filter that replaces every link (re.sub on https?://...) and hides the comfy
  part: its file, package and script addresses carry the task token. Walk the JSON by key names [L391]
- When jobs with photoreal sheets are refused (content_policy_violation, not billed), check the key with the team
  first: an old key once lacked the permissions (models.md 3) [L19]
- Wait for a background router batch on its PID (`$!`) or the "Project total so far" log line, never `pgrep -f` on
  the batch file name (the loop matches itself).
- `comfy.py --dialogue` refuses a line whose file is longer than its end minus its start ('The line by X at 4.3s
  overruns its shot'): set end = start + the file's length rounded up, plus 0.01 s; rounding to the nearest 0.01 s
  can leave it a few samples short (C20_NEIGHBOUR_EN S18, 2026-12-21)
- kit_check.py reads a job's files from the folder it is run in, the kit from its own folder: write refs and audio relative to
  comfy-<task>/ ("../tmp/refs_jpg/...") and run `cd comfy-<task> && python3 <scripts>/kit_check.py jobs_<clip>.json`; run from the ad folder
  it answers 'refs are at most 10 image files that are there' (C20_DUBAI_DE, 2026-12-24).
- Before a price goes to the editor: `kit_check.py comfy-<task>/jobs_<clip>.json ...` asks the task's own kit whether it takes
  each job (free, nothing is sent). One refused job stops the whole batch, and the words of a spoken line count: "three free
  gifts" without our three gifts among the images was refused after 14 clips had been priced and approved
  (C20_NEIGHBOUR_EN S37, 2026-12-24). Never word a line round the check.
- The task's kit of 2026-12-21 refuses a HappyWan job without audio, a silent clip too ('manjka Audio 1 za HappyWan';
  nothing is sent or paid). Give the silent clip its own length of digital silence as Audio 1, with "sound": true, and
  say in its DIALOGUE block that @audio1 is silence and everyone keeps their lips closed. Same price; the clip came back
  with closed lips and only its own quiet room sounds, about -43 LUFS (C20_GIFTTAG_EN L05a, 6 s)
- Another market of the same drama in the same chat: `td_aicc_market` with the drama's task id and the market (curl
  API, the editor names the market). From then on `td_task` for that task returns that market's translation, file
  names, csWarnings and creativeRoles (PRED, CS), and every generation on the task counts for that market; the original
  market switches it back. Keep the first market's td_task answer before switching (C20_DUBAI_DE: t_nico2qwf from UK
  to DE, 2026-12-24)

## Higgsfield batches and hf_put.py
- Long prompts go to Higgsfield without retyping: one requests JSON ({requests:[{index, params}]}) with the exact prompt
  files and media ids, uploaded with media_upload (type file) and hf_put.py, then media_confirm [L148, L151]
- Fetch it into the sandbox with curl (sandbox_exec) and check it (jq, sha256 against the local file) [L148, L151]
- Then quote with params {ref: 'sandbox:~/<dir>/<f>.json#/requests/N/params'} and send all with generate_video_batch,
  requests {ref: 'sandbox:~/<dir>/<f>.json#/requests'} [L148, L151]
- A prompt typed into a call is checked afterwards: references_read sha256 equals the sha256 of the params' compact JSON
  with sorted keys [L151]
- A media_upload result for about ten files or more is saved to a tool-results file: pass that file to hf_put.py instead
  of the transcript [L171]

## voice_iso.py: isolation and mutes
- `--raw a-b` keeps the clip's own raw sound for those seconds instead of the isolated voice (30 ms crossfades): for a
  word the isolation blurred although the raw clip says it clearly. C20_OMA_DE S08: 'benehmen', said with a small
  break after its first syllable as in the take, came back from the isolation as 'binden nehmen' for two of three
  Whisper models; `finish_wan.sh S08 raw/S08_t1.mp4 18 19 full -- --raw 3.40-4.80` gave SPEECH OK. Check a REAL ERROR
  of the final speech check on the raw clip first: when the raw is clean, the fault came from the cleaning
- A BLURRED flag on a word the recogniser can spell two ways ('und' or 'Und' after a sentence pause, 'morgen' or
  'Morgen') can be a false alarm: its score is split between the two spellings, in the cleaned take too. Compare the
  word's score in the take (takes/lines/<nnn>_<Name>.wav), the raw clip and the finished clip, and ask the large-v3
  model: the same low score in all three and a clear word for large-v3 mean nothing is blurred, and `--raw` changes
  nothing (C20_OMA_DE S17: 'und' 0.14, 0.89, 0.12 and 'Morgen' 0.62, 0.44, 0.53 with medium; 0.97 and 0.94 in the
  finished clip with large-v3)
- The service refuses sound under 4.6 s (HTTP 400 audio_too_short): voice_iso.py now sends a short clip with silence behind it
  and cuts the answer back to the clip (C20_NEIGHBOUR_EN S29pW, 4.05 s)
- voice_iso.py caches the isolation per clip by a hash of the clip's sound, so a second finish costs nothing. After
  finishing a new take, check that tmp/iso/<id>_voice.wav correlates near 1 with the raw clip's envelope [L366, L440]
- A word the model says twice ('You, you helped me'): mute the first in the isolated voice (finish_wan.sh ... -- --mute
  a-b, 20 ms fades, the gap found on the voice's level), never by cutting frames [L336]
- The speech check accepts a doubled or stammered word: name every one in a clip to the editor [L336]
- Extra syllables at a word's end (Fettverbrenner-renner): when the word's first pass is complete, mute only the extra
  part (--mute), look at its mouth frames (fine when the lips barely move or smile), transcribe again [L150]

## finish_wan.sh and re-finishing an ad
- Storyboard rows written 'SS.SS-SS.SS | SETUP C. From the first frame ...' (a full stop after the letter) and prompts
  that keep the quoted lines in the DIALOGUE block are read too (2026-12-24): people_check.py took only 'SETUP C:'
  and counted nothing, and scene_check.py clip called a spoken clip silent because no row held a quote, so
  speech_natural.py did not run (C20_OMA_DE S07). A clip is spoken when plan.json gives it lines
- Re-finishing a whole ad the R45 way, one case per script. A dialogue clip: finish_wan.sh <clip> <raw> <first> <last>
  full, with tmp/<clip>_headroom.json for shots whose eyes sit above 22.5 percent [L366]
- A voice-over clip: the picture with the narrator's cleaned voice only (since 2026-12-28 the sound of the narrator's
  voice clip, L641; the VO wav padded to the picture's length, never -shortest on a shorter wav), then finish_clip.sh
  and subs_tv.py --fresh [L366]
- A voice-over line over a dialogue clip: voice_iso.py first, mix the line into raw/<clip>_clean.mp4, then
  finish_clip.sh with the wider line range and subs_tv.py [L366]
- A patch shot in a HappyWan clip: generate it with the clip's own voice of the line as Audio 1, lay its picture into
  the raw with `splice_raw.py <raw> <patch> <f0> <f1> raw/<clip>_<v>p.mp4 --speech <a> <b>` (aligned on that line, the raw
  sound untouched), then finish_wan.sh on the new raw: the isolation comes from the cache. Align on the sound envelope,
  never on Whisper's word starts (0.3 to 0.5 s early in both S01 patches), and do not trust lip_offset.py on a medium
  wide shot (r under 0.4 even on approved clips). The script prints a DTW of the two lines: when the patch pauses where
  the clip does not (S01p_v2: 3.87 s offset for 'whoa, whoa, whoa', 3.72 s for 'don't move'), pass the offsets as
  --warp anchors with a ramp of at least 0.6 s where nobody moves much (C20_NEIGHBOUR_EN S01p, 2026-12-21)
- A silent clip (first line 0) made before 2026-12-21 carries a 58 ms jump in its sound's time stamps (loudnorm) and a
  96 kHz AAC: scene_check.py seq then played every later clip 58 ms ahead of its picture. Finish it again: the script
  now rebuilds the time stamps (asetpts) and writes 48 kHz. Look for the jump with ffprobe frame=pts_time,nb_samples
  (C20_GIFTTAG_EN L05a)
- Before re-finishing a clip the editor has seen, copy its out/<clip>_review.mp4 aside (finish_wan.sh overwrites it).
  After the fix, `scripts/old_vs_new.py <old review> <new review> <send folder>/<AD>_<clip>` writes the old and the new
  one after the other with OLD and NEW labels, and side by side with the new one's sound, the shorter one held on its
  last frame (editor, C20_NEIGHBOUR_EN S20, 2026-12-22) [L532]
- A review sequence of several finished clips: `scripts/review_seq.py <out.mp4> <clip ids...>` cuts each clip's sound to
  exactly its picture (frames / 24 s), adds its own sound (own_sound.py's stem) and the location's bed, and prints each
  clip's sync in the joined file (+0 ms). Never ffmpeg-concat review copies: their sound is 66 to 104 ms shorter than the
  picture and every later voice ran 30 to 70 ms ahead of the mouths (C20 L03, editor: 'zamujajo usta za glasom') [L536]
  A silent clip (no line_times in plan.json) brings no sound from clips/: finish_wan.sh gives it its bed at -30 LUFS, 20 dB
  and more above the bed under the dialogue clips, so in a sequence the room tone jumped up (C20 S28, S29); its raw's own
  sound goes in instead, when it has one. `--lay <file>@<clip>+<s>[,<dB>]` lays a line that belongs in the edit (a phone
  voice: C20 James's 84, 85, 87, band-passed 350 to 3400 Hz) at the level of the dialogue; burn its captions on the clip
  (tmp/<id>_TV.mp4 + tmp/<id>_tv.ass, subs_tv.py --burn) and note where it lies in plan.json (phone_lines) [L541]
- A new shot laid into a finished clip with its own length (S20 v3: two calm inserts of 3 and 4 s for a rushed 3.4 s
  one) changes the clip's sound too: build the new raw from the old raw's sound up to the cut, the new shots' own sound
  (foley, levelled to the raw's room tone) with the off-screen line laid in from the Demucs vocals of the old raw, and
  the old raw's sound from the next shot on, so every on-screen line stays on its lips; then finish_wan.sh on it
- A clip entry in plan.json written by a clip script needs `first`, `last` and `line_times` ({line: [start, end]} in the
  scene audio): voice_check.py reads line_times and speech_natural.py first/last. Without them (C20 L07b to L07i) both
  passed silently; voice_check now prints VOICE NOT CHECKED and scene_check clip warns when speech_natural.py did not run
- A long line split over several clips (C20 line 43, a 64 s explanation in five parts over L07d to L07g): the team's
  finish_clip.sh subtitles and qa_gate.py read the whole line from lines.json. For each clip's finish, set that line's
  text (and spoken) in lines.json to the clip's part, run finish_wan.sh, then put lines.json back (a backup and a
  trap on exit). Finish such clips one after another, never two at once, since both read and change lines.json.
  Left undone, the clip gets the whole line's captions, the rest squeezed at its start or end with end times before their
  starts, and the position check passes them (C20_OMA_DE S21 to S27: two review files went out like that). scene_check.py
  clip now prints WARN caption for every caption whose words are not said in the clip or whose time is not in it, and
  speech_natural.py takes the clip's own cue files (scenes/<clip>/dialogue_plan.json) as the take for such a line

- speech_natural.py reads the ad's language from project.json "lang" (2026-12-24): with its old English model a German
  clip gave 'line not found' for every line and one false RUSHED x0.77 (C20_OMA_DE S03: the line was x1.05). Its take
  files are takes/lines/<nnn>_<Name>.wav: write there the line as the model got it (pauses already cut for Audio 1),
  so tempo is compared like with like. Numbers are compared as words ('30 Jahre' is 'Dreißig Jahre')
- A long line cut into cues over several clips (2026-12-24): speech_natural.py looked for the whole line of lines.json
  and printed 'line not found' for a clip that holds only some of its sentences, and takes/lines/<nnn> held the part
  of whichever clip was built last (C20_OMA_DE S21, S23). It now reads scenes/<clip>/dialogue_plan.json (the house
  dialogue tool's input: each cue with its own file and text), compares the words and files this clip got, and marks
  the row '(the part of the line in this clip)'. Keep one file per cue in that plan, as the house tool asks

## clean_voice.py without ElevenLabs: the voice stem as its input
- `local_voice.py <clip> <raw.mp4> <sample.wav> [<second sample.wav>]` does these steps for one clip (2026-12-28): voice
  stem, clean_voice.py --file, the clip's own room sound low-passed under it, -16 LUFS, and it prints the hiss before and
  after and the lag; the mix is tmp/local/<clip>_mix.wav. A clip made with audio off has nothing to clean.
- When ElevenLabs is dropped for an ad (L610), the chain runs locally and free: Demucs (`python3 -m demucs --two-stems=vocals
  -n htdemucs`) gives the voice stem, and `clean_voice.py --file <stem as 48 kHz mono wav> <the speaker's voice sample>
  <out.wav>` takes the hiss out and sets the tone to the sample. C20_DANCE_EN S01b (2026-12-28): the clip as made had its
  room sound 27 dB under the speech (the prompt had asked for 'the soft rustle of cloth'); the stem's pauses were at -60
  and -53 dB, after clean_voice.py -66 dB under the speech, lag 0.0 ms. A candidate until the editor's ear says yes: both
  versions went to the editor at one loudness, the cleaned one with the clip's own room sound low-passed at 700 Hz.

## Voice-over: picture_fit.py --vo and vo_block.py
- picture_fit.py --vo lays the take on a clip with no mouth on screen (R27) and takes each line from its spoken words
  out to the silence, not from ElevenLabs segment marks; NOTE or WARN shows where they disagree [L378]
- Check a laid voice-over line against the script words (transcribe the finished clip), never against scene audio cut
  from the same take: a line cut the same wrong way passes as SPEECH OK [L378]
- A narration line ends at least 0.4 s before the picture does: finish_clip.sh fades the last 0.15 s. When --vo warns
  that the voice fills the picture, lay it again with --lead=0.1 --gap=0.12 (defaults 0.3, 0.25) [L388]
- vo_block.py tmp/vo_edl.json builds a narrator block: silent shots cut frame-exact to the narrator's voice length, that
  voice alone as sound (its "take": the cleaned sound of the voice clip since 2026-12-28, L641), TV subtitles from its
  word times [L375]
- A person shot under a voice-over keeps its lips closed: measure the lip gap / face height with face landmarks over the
  whole shot (closed about 0.01 or less, speech about 0.06). Pick a replacement from `scripts/usage_map.py <master>
  --skip A-B`, never from memory: it lists the stretches of every raw clip that are not in the cut yet [L536]
  The map shows what is unused, not what is good: before an unused stretch goes into a plan or lowers a price, read why it was
  left out (plan.json `review_<take>` and `status` of that clip) and look at it large. C20_GIFTTAG_EN: two "free" stretches
  for the ending had been replaced for a brand mark on a stopwatch and printed packs; the price had to go back up.
- vo_block.py times its captions sentence by sentence since 2026-12-29: the script's letters and the spoken letters differ where a
  number or a name is written out ("500.000" against "fünfhunderttausend", "2.0" against "Two Point Oh"), so a share of the whole line
  put the next sentence's caption into the sentence before it, further off the longer the pause between them (C20_OMA_DE line 79: 1.6 s
  early after the sentences were laid on their pictures). Both wordings need the same number of sentences; otherwise the old way runs.
- A narrator's take laid sentence by sentence on its pictures: cut the take in the middle of the silences between its sentences,
  move each sentence so its first SOUND starts at its second, move the take's character times the same way (the captions follow), and let
  vo_block.py build picture and captions from that fitted take. The block's sound is then the fitted voice as it is (no compressor on a
  restored voice) plus each picture's own sound (tmp/<clip>_own.wav, 60 Hz high-pass, +2 dB, as own_sound.py lays it). A dip after the
  block (R48) is faded into the block's last 6 frames with 2 black frames added, the sound with it.
- finish_clip.sh's TV treatment puts a room on every voice, voice-over included. vo_block.py gives the narrator's voice
  a high-pass at 70 Hz, +1.5 dB at 3 kHz, light compression and -16 LUFS [L275]

## Subtitles: subs_tv.py, subs_fix.py, caption_sync.py
- On the voice chain "raw" every caption started at the end of the line before it, up to 4 s before its own words (C20_MUSEUM_DE
  S01 to S03, 2026-12-30): the level threshold (26 dB under the loud frames) lay inside the room HappyWan made, 15 to 20 dB under
  the voice, so every frame read as voice and each start walked back through the whole pause. Since then the threshold never lies
  inside the clip's own floor (the 30th percentile plus 8 dB); a clip with a silent floor is read as before. After any change of
  chain run `subs_tv.py <id>` again and read its printed starts against the line times.
- drama-ad's subs.py rows can sit seconds off the speech (a row at 0.10 to 7.10 s for speech at 5.9 to 10.9 s): never
  time captions or cuts by the rows alone; subs_tv.py and subs_bold.py retime them to the words [L249]
- After a bold re-burn run caption_sync.py <clips>: it lists captions more than 0.35 s from their first spoken word
  (tmp/words/<clip>.json) [L249]
- subs_tv.py fits each line to 840 px of the 1080 frame, measured with Inter Medium; a long sentence becomes captions of
  at most two lines, each timed on its own words; 2.0 or 500,000 is never split [L305]
- A character count per line is not enough: with WrapStyle 2 an unwrappable caption runs out on both sides. After
  burning, look at the widest caption of every clip [L305]
- subs_tv.py ends a caption two frames before a picture cut it would cross by up to 0.6 s (cuts found on the
  un-subtitled file); still look at the first frame after every cut on the contact sheet [L356]
- subs_tv.py keeps a line with a pause before its hit word in one caption, so the hit word shows before it is spoken:
  split it into one caption per part in tmp/<id>_tv.ass, then subs_tv.py <id> --burn [L426]
- subs_tv.py --burn gives the clip its approved voice chain back (plan.json "voice_chain": every chain but "tv"; until 2026-12-24 it
  left the TV chain in the clip: five clips changed their voice with a caption).
- After a correction by hand in tmp/<id>_tv.ass burn with subs_tv.py <id> --burn: a plain run writes the .ass again from
  the subs.py rows and drops the correction [L198]
- After any re-burn compare a frame of every shot with the old clip outside the changed area: a wrong .ass puts lines
  back over the product [L198]
- subs_fix.py <clip> [<final s>] moves subtitles below the 1:1 crop up to y 1467, splits a two-line one at the spoken
  break and burns again; subs_tv.py does the move itself [L150]
- First subtitle stretched because the recogniser missed a short opening word ("Aber?"): fix the times in the .ass,
  re-burn on `tmp/<id>_TV.mp4` with the team font dir, trim to the same length.
- The recogniser drops a word that starts within about half a second of the start of the FILE (C20_DANCE_EN intro 3:
  'Who' at 0.46 s of the cut's voice track came back as 'is that woman', with or without a longer lead of the line).
  For word times of a whole cut put one second of silence before the track for the transcript only and take the second
  off every time (scripts/examples/intro_join_example.py does).
- The recogniser can place a short first word after a pause late (C20_NEIGHBOUR_EN S09 'No.': heard at 1.12 s with
  probability 0.07, the voice ran 0.53 to 1.12 s, so the caption came as the word ended) or stretch a word back over the
  pause before it ('What did you do?' captioned 0.57 s early). Since 2026-12-21 subs_tv.py starts such a caption where
  the voice starts: walked back when the sound is already loud before the recogniser's start, forward to the first loud
  frame when that start is in silence. `subs_tv.py <id> --dry` prints the new times without writing; on nine earlier
  clips the changed starts sit 0.06 s (once 0.22 s) before the voice
- A clip cut in two around a new take (S02 to 7.04 s, the one-take reveal, S03 from 6.17 s): a burned subtitle of a
  line the new take now speaks can hang into the kept part (S03's line 12 ran 0.7 s over Emma). Burn the kept part again
  from its raw with its .ass minus the moved lines (ffmpeg ass=, the same style and PlayRes), the finished clip's sound
  copied; check first that the finished picture is the raw plus subtitles only (mean difference about 1) (C20_NEIGHBOUR_EN)

## Lip-sync: lip_closures.py, lip_offset.py and mouth_sheet.py
- lip_closures.py <clip.mp4> <cleaned voice.wav> tmp/words/<clip>.json decides: at every m, b and p the lips must be
  shut, and all of them together give the lag between lips and voice. Finishing runs it by itself ("== lips"). Our
  HappyWan clips read -46 to -88 ms (the lips a little ahead, as in life). A voice moved on purpose by 0.15 s and more
  was found in all four clips tried; with fewer than 4 such sounds it gives no verdict: look at the mouth sheet.
- lip_closures.py with two people in the picture: one run per speaker, --face left|right and the seconds they speak (0 1.7 3.6 5.1);
  without it the larger face is measured and there is no verdict. "Not shut there" can also be a word time that is 0.1 to 0.3 s
  off: put the speaker's mouth beside the voice level frame by frame (mouth_sheet.py, step 0.042) before anything is
  repaired. C20_NEIGHBOUR_EN's Christmas scene: three clips flagged, all three right on the sheet.
- Check the lip-sync of every spoken clip before it is shown and again in the joined scene: lip_offset.py <clip>
  <cleaned voice> <spans>; clips the editor approved read r 0.5 to 0.76 [L448]
- At r 0.3 or less look frame by frame: mouth_sheet.py <clip> <voice> <t0> <t1> <out.jpg> 0.083. Does the mouth open on
  each word onset and close in each pause? [L448]
- The per-span lag of short emotional lines scatters up to 600 ms with a right picture: never read it alone. Finishing
  moves the voice 0 to 5 ms, a join more: measure clip by clip in the joined file (scene_check.py seq) [L448]
- The proof on short lines is the closed sounds: on m, b, p, f and v the lips must be shut in the frames where the voice
  drops (b, p, f) or hums (m). mouth_sheet.py with step 0.042 around five or six such words shows it. C20_GIFTTAG_EN L07j
  read -333 and -542 ms (r 0.36 to 0.74) and was exact on all six: the correlation had locked on the neighbouring syllable.

### lips_to_voice.py: a new picture under a voice that stays (free)
- When: a spoken shot is generated again (place, prop, light, face) and the editor has already approved the voice in the film. HappyWan
  speaks the line in another rhythm (L452), the approved voice is never cut or stretched, so the picture follows it. picture_fit.py is for a
  whole clip under a studio take (it stretches phrases and repeats frames); this one is for one shot, and nothing in a phrase is touched.
- `python3 lips_to_voice.py raw/<clip>.mp4 <approved voice or stem .wav> <second of the shot's first frame in it> <frames> <out.mp4> --dry`
  prints every phrase with its offset in whole frames (1 s), without `--dry` it writes the shot (15 s): the clip's own frames while he
  speaks, made frames only in the lead-in and in the pauses, exactly the asked length, no sound, no captions. Give it the voice alone (the
  dialogue or phone stem), not the mix with music.
- The proof of the lips is in that print: "spread" under half a frame means that both readings run alike inside the phrase, so the lips sit
  as in the raw clip, where they belong to their own voice. lip_offset.py jumps on such short lines (also on the approved old shot) and three
  closed sounds give lip_closures.py no verdict: look at mouth_sheet.py instead.
- Order the clip at least a second longer than the shot and let the line begin early in it: 9 to 10 frames before the first word had to
  carry 12 to 20 frames of film; with 20 or more no frame is made there. `--sway 2.4` keeps the face alive on the cut when there are too few.
- No approved example yet: the editor turned down the film with these two shots (2026-12-29, reason not named) and kept the version before.
- C20_NEIGHBOUR_EN 6:27 and 6:33 (2026-12-29): the new shots spoke 0.64 and 0.56 s too early; offsets -10, -7, -3 and -3, -13 frames, the
  same as found by hand in half an hour; tried on two clips whose offset was known (+5, +10) and on a voice with changed pauses (-7, -12, -9).

## The same person as in the approved scene: face_compare.py
- face_compare.py <out.jpg> "label|clip|second" ... lays one person's face from several clips side by side at the same
  face size, neck and shoulders included, and prints skin tone and light. Run it on every pilot against the approved
  scene of the same evening, neck and shoulders in the crop, compare the neck, the jaw and the light on the skin, and send the
  picture with the pilot: the face alone passes a clip in which she looks heavier than an hour before (editor) [L589] [L590]
- `scripts/same_face.py <before portrait> <picture>...` (a crop as `file@x0,y0,x1,y1`): is the after still her? Seven
  distances between eyes, nose and mouth over the distance of the outer eye corners, each picture against the first,
  in percent. Only for faces that look at the camera with a closed, unsmiling mouth; a smiling or turned face is marked
  not comparable (the same sheet: 3.2 on its neutral portrait, 5.3 on its smiling one; her own clips at a
  three-quarter turn: 10 to 20). C20_DANCE_EN: the new after 2.5 to 3.2, the plain old after 1.2, the ad's other women
  7.1 to 9.7. Show the number to the editor beside the pictures (R6: 'clearly the same person').

## Voice tone across clips: voice_balance.py and EQ
- Measure a HappyWan voice's tone on vowel frames with voice_balance.py against the clips the editor approved: on all
  frames s and sh sounds read 10 to 20 dB brighter, and a shelf chosen from that is harsh [L425]
- Move a speaker's span with one shelf (ffmpeg treble, enable='between(t,a,b)') only when the vowels differ by 5 dB or
  more; keep the ad's vowel values in plan.json [L425]
- A muffled line, only when the editor asks us to fix it ourselves (R45: propose Auphonic first and wait): rule out an
  earlier EQ of ours, then add air, not a mid boost: a 1 to 3.5 kHz lift on a dull line sounds like a phone [L313]
- Compare the bands (1 to 3.5, 3.5 to 8, 8 to 16 kHz against the total) with the speaker's good line; a high shelf from
  3.5 or 8 kHz plus a little aexciter, mids untouched; the pauses above 6 kHz must not rise [L313]
- `scripts/voice_tone.py --takes` (guide takes) or `--clips <ids>` prints every voice's bands and names a MUFFLED one, 8 dB
  or more under the others at 3.5 to 9 kHz; preflight.py runs it on the clip's speakers (WARN tone). HappyWan keeps the
  tone of Audio 1 within 1 to 3 dB up to 6 kHz and is darker above it.
- `scripts/voice_score.py <clip> [<clip> ...]` scores how good the voice sounds at every stage (guide, Wan raw, isolated,
  finished, restored) with two public listening models at one loudness, about 4 s per stage after the start; WARN under
  7.0 and where a step of ours lowered it. `--files <name>=<file>@<from>-<to>` for a cut or a reference drama. First run
  416 MB from huggingface.co. Restarting many downloads there is refused for a minute (rate limit): it tries again.
- `scripts/voice_restore.py <clip> [<clip> ...]` is the voice chain every ad starts on since 2026-12-28 (process.md 7, Voice chain;
  finish_wan.sh runs it): tmp/voice_new/<clip>.wav, 4 to 7 s a clip when given together; three runs side by side take TD_THREADS=1
  each on 4 cores. It prints LOST and LAG where a laugh, a last consonant or the timing did not come through (against the raw
  sound with its room a step or a door reads as LOST too: the Demucs vocals stem in tmp/stems/htdemucs/<clip>_src/ decides).
  First run 1 GB (setup.sh fetches it). Model: Sidon v0.1 (MIT licence). The NISQA quality models are for non-commercial use
  only: not for our ads. The model writes a click as loud as the voice into the last 10 ms of what it is given: the script cuts it
  off since 2026-12-28; a voice restored before that is run again before its last 20 ms are used anywhere (C20_GIFTTAG_EN: the
  click stood at the end of a voice-over take, in the finished cut). It also brings back what the isolation took away (an
  inhale before the first word of S32): check the head of each clip's voice against the isolated one.
  With no "take" in plan.json it finds the take in use from the team's record (progress.json "best": t<k>) as
  raw/<id>_t<k>_smooth.mp4, else raw/<id>_t<k>.mp4. In a cloud session with torch 2.16 it stopped at "module 'torch.jit'
  has no attribute 'load'": the loader is taken from torch.jit._serialization when the short name is gone (C20_OMA_DE,
  2026-12-25).
  INVENTED (2026-12-28): the restoration can also make sound where the clip has none. C20_DUBAI_DE I1WN (a 1.2 s line, then 7 s of a silent face):
  the restored voice held pulses of unvoiced hiss at the level of the words from 3.0 to 5.5 s and at 7.2 to 7.9 s, where the raw sound has only its
  room 25 dB under the words; the speech check passed (no word), voice_score.py read it as 5.8 s of speech in a clip with 1.2 s, and the review copy
  carried it. The script now prints INVENTED with the stretch (restored voice within 18 dB of its loudest words, raw sound 14 dB or more under it,
  0.15 s or longer); silence it with `--mute a-b a-b` (every stretch after ONE --mute: a second --mute replaces the first), then finish the clip
  again. The pulses differ from run to run, so mute the whole silent stretch, clear of the words beside it. A quick hand check on any finished clip:
  the share of 'dead air' in finish_wan.sh's report against the silent seconds the clip should have (I1WN: 38 percent in place of 76).
  It cleans ElevenLabs takes too, free, before they become Audio 1 or a voice-over (R16): all lines of one speaker in one
  file with 0.6 s of silence between them, the untouched takes as the guide, then cut apart again. C20_GIFTTAG_EN, 18 lines
  on voice_score.py's scale: the two actresses rose from a middle value of 6.7 to 7.35 (eight of nine lines better, a
  1 s line lost 0.4), the narrator (clean from the start) by about 0.1; every word came through. A guide cleaned
  this way did not make a better raw HappyWan voice in the first clip with it (L10s, one line of 1.8 s: guide 7.1, raw 6.0,
  finished 7.2; three kitchen clips with voice_iso.py guides: 7.0 to 7.6, raw 6.5 to 6.6, finished 7.6 to 7.9): the gain comes
  from the chain after Wan. On more speech it did: the call clips L08s and L08c (nine
  lines, 2026-12-28, guides cleaned the same way, 7.8 both) gave the best raw HappyWan voices of the ad, 7.0 for Sarah and
  7.7 for Charlotte against 6.0 to 6.6 in the clips before, and 7.6 and 7.9 finished: clean every guide and sample.
- `scripts/voice_polish.py <clip> ...` (2026-12-29, C20_OMA_DE; the editor's verdict on it is still open): the dialogue polish after the
  restoration, for an ad whose restored voices the editor calls unpolished ('Glas še ni spoliran ... po studijskih standardih') although every
  check passes (PQ 7.8 like the takes, no hiss, every line within 1.5 LU, no MUFFLED line). What the measurements showed: the restored
  voices carry their guide takes' tone to within 1.4 dB a band, and a take is a raw close recording. Against the dialogue of the ad's
  reference film (`voice_polish.py --measure <file>`; Demucs changes a voice's bands by 0.1 dB, measured on our own cut) ours had +6 to +9 dB
  at 80 to 160 Hz, +3.5 at 160 to 315 Hz, the same level from 315 Hz to 3 kHz, +5 at 5 to 8 kHz and +8 to +12 at 8 to 12 kHz, and s sounds at
  -9 dB against the vowels where the film's lay at -11.4. The narrator's six takes were the worst and each had another tone (8 to 12 kHz from
  -6.6 to -18 dB, s from -3.6 to -9.9): restored with their own take as the guide they kept it. The tool cuts the lows (high-pass 80 Hz, -5 dB at
  100 Hz to 0 at 500), the air (-2 dB at 8 kHz to -5 at 16; the vowels' bands at 2 to 6 kHz stay), and every s frame over -10 dB loses its
  excess (at most 6 dB); the narrator's lines are then matched to their common middle (voice_restore.match, at most 4 dB a band) so the
  narrator sounds the same in every block. PQ, P808 and CPPS do not hear any of it (under 0.1 for six variants on eleven clips; 7.85 > 7.82
  over the ad), so only a listening file decides: the same passages as heard, polished, and polished without the air cut.
  Two faults of the first version, both silent in every check: it turned a whole file down when the equaliser lifted a peak over the
  ceiling (57 of 59 voices came out 1 to 3.4 LU quieter, each by another amount: hold the peaks with the limiter and keep the loudness), and
  a second pass of the plain limiter put the voice 3 ms late (`alimiter ... latency=1` keeps it on the sample; cut_hiss.py then read the
  polished cut with the unpolished voice file and found 7 entries in place of 67: it now takes the voice file that fits the stem).
  The editor heard the three versions and kept the polish (C20_OMA_DE, 2026-12-30: 'B ostane', over the version without the air cut and
  over the unpolished one). `voice_polish.py --lay <clips>` lays it into the clips; plan.json "voice_polish" makes finish_wan.sh apply it to
  every clip it finishes.
- voice_polish.py AND voice_even.py on one ad: "never both" holds where voice_even.py alone reaches the mark of L401 (8 to 12 kHz at -19 dB
  or lower in the middle, no line over -14). C20_OMA_DE's voices started brighter than C20_GIFTTAG_EN's (-15.4 dB in the middle, 89 of 215
  lines over -14, against -17.5): voice_even.py alone left -20.8 and 17 lines over (its pull stops at -5 dB above 8 kHz), voice_polish.py
  alone -18.9 and 47 lines. The polish on the clips and then `voice_even.py --knee -16` on the cut's voices layer: -22.4, no line over,
  the strongest s -17.5 (reference -17.9), 5 to 8 kHz 0.7 dB over the reference film's and 8 to 12 kHz level with it
  (`voice_polish.py --measure`), PQ 7.92 > 7.89 on fourteen stretches, lag 0, no click, every script word. So: measure first; the polish
  when the voices start over about -16.5, voice_even.py last in either case, and the editor hears before and after.
  The target, measured first as voice_even.py asks (`--tone`): this ad's own reference film lies within 1.5 to 3 dB of the house reference
  above 5 kHz (and holds 7 dB more at 90 Hz). Led towards it (`--ref`), 9 of 215 lines stayed over -14 dB; led towards the house reference
  none did, so the house one was taken. A layer evened with the script as it stood on 2026-12-29 is evened again: that version could lift a
  row over the layer's own ceiling (its peak came out 2.4 dB higher, and the film's last gain 1.2 dB) and jump its gain inside a word.
- 'Clearer and more pronounced' after the polish and the evening (C20_OMA_DE, the editor on hearing B against the evened D,
  2026-12-30): beside the reference film's voices the polished layer was not duller (1 to 4 kHz level with it, 2 to 5 kHz against
  0.3 to 1 kHz 2.4 dB over) but looser: the loud vowels stood 8.9 dB over a line's middle (reference 7.6), and the film was 1.9 LU
  quieter than the reference film (-16.3 against -14.4 LUFS; -16 is the team's mark). A clearer layer for the ear, built on the
  polished one: a 2.5:1 compressor whose threshold lies 5 dB under the loud vowels (attack 8 ms, release 140 ms, the speech band's
  loudness kept, the layer's ceiling held; 8.9 > 6.4 dB), then `voice_even.py --ref <tone.json>` with a hand-made target that asks for
  less at 130 to 320 Hz and more at 1.25 to 3 kHz and keeps the house values from 9 kHz up: 1.25 to 5 kHz came out 1.6 to 2.7 dB
  stronger, 8 to 12 kHz -21.7 dB in the middle with no WARN, the strongest s -15.7, PQ 7.92 > 7.85, the floor between the words
  -76 > -72 dB, lag 0, no click. The compressor goes first: the evening tool then holds the s sounds the compressor lifted. With a
  target that was softer only by 2 dB at 9 kHz, 12 lines stayed over -14 dB. It went out as B / E / W (W: the clips' raw sound from
  the Demucs stems of the raw files, the restoration's mutes laid on the voice stem, each part at the loudness of its B part), and
  the editor kept E ('E ostane'). The chain is `voice_clear.py <voices.wav> <phrases.json> <out.wav>` now; plan.json "voice_clear"
  names the approved layer. The layer the editor heard is the one that is laid: voice_even.py was changed by another session between
  the listening file and the cut (it now keeps every line's loudness), and the same command gave a layer in which 18 of 215 lines
  stood more than 1 dB (up to 2.9) apart from the approved one. A layer is built again only when the cut's sound changes, and then
  the editor is told that the tool moved.
- A thing the model put on a plain surface by itself, painted out of held shots (C20_OMA_DE: a smoke detector with a red light on
  the kitchen ceiling, in ten stretches of nine edit files): find every place first with a scan of the whole film for its mark (here
  a small red blob in the top eighth, four frames a second), then per shot one ellipse over the thing AND its shadow, filled in every
  frame with a second-order surface fitted to a ring of the surface around it, a little grain, a soft edge. cv2.inpaint with a mask
  on the disc alone dragged the shadow's edge inwards and left a dark smudge. The frames in which its light is off are filled too
  (the shot's median position). Check with the place enlarged and the contrast tripled, and look at every other shot of the same set
  for the thing without its light. The sound of the edit copies is copied, so the film's sound and music go back on unchanged.
- Four faults of a cut that no check had named (C20_OMA_DE rough cut v7, editor 2026-12-31), each found by a scan of a minute:
  (1) a line without captions: every spoken word of the clips' word files, moved to film time, must lie in a caption row (+-0.35 s);
  subs_tv.py had left out a clip's whole first line; (2) a doubled syllable ('Cortisisol'): list every recognised word that is not in
  the script and read it; the medium model wrote it as spoken, large-v3 corrected it silently, so read the smaller model's word file;
  taking the extra syllable out and lengthening the vowel after it (Praat overlap-add, x3) passed every recogniser and the editor
  still heard a bad word: the pitch track showed two drops to half the pitch in a flat vowel. Read the pitch track of any such
  repair before it goes out; a vowel is not lengthened threefold. The sentence was made again instead (9 s, one held shot, no dialogue
  track, the speaker's sample, 'exactly three syllables, KOR-ti-sol' in DIALOGUE): right on the first try;
  (3) a narrator's take cut inside a word: the take's character times can run half a second ahead after a [pause] tag, so a cut
  between sentences must be proved silent in the sound itself; (4) two breaths in a row over a join: the first clip ends on an
  inhale and the next one opens on one; mute the first, and in both voice layers: cut_layers.py --remix takes the old layer out and
  the new one in, so a sound muted only in the clip and the new layer comes back with its sign turned. Measure on the finished
  film, never on the layer. An insert in an edit copy that reaches the clip's last frame is given one
  frame more than the arithmetic says, and the join is looked at frame by frame: one frame of the old picture stayed twice.
- caps_voice.py's list on a long film (C20_OMA_DE final, 90 places): keep those at -16 dB or louder that no caption row covers in the
  edit list, and let a recogniser hear each with a second around it: 28 were left, two of them words (a caption 0.6 s late on a name, one
  gone 0.4 s before 'zwei Punkt null'), the rest laughs and breaths. A caption moved up over a product is not seen by the tool.
- A film graded with its captions in it (the edit copies carry them): one lut1d per place, chosen by frame with enable='between(n,a,b)' in
  a -filter_script file, whites rolled off to 240, so a caption stays white. 3 min for 11.5 min of film; the sound stream-copied from the
  approved mix (md5 equal).
- A symbol the brief asks for (an alarm that rings louder) made free as an insert of its own: `scripts/examples/beacon_insert_example.py`
  renders one turn of a red warning beacon in the dark in Blender (24 stills, about 25 s each on 4 cores; this build has no denoiser: the
  dome is tinted clear plastic with a scattering part, never real glass, whose caustics are slow and noisy), `beacon_clips_example.py`
  takes the noise off and makes the calm and the faster insert. At most two turns a second: over three red flashes a second can
  harm sensitive viewers.
- Taking a picture insert out of a cut (C20_OMA_DE, the editor took back an insert he had chosen at stage 1): an insert baked into an
  edit copy is picture only, so the copy is built again without it and the film's sound is laid back unchanged (check: the new
  dialogue stem equals the old one sample for sample, the edit list and the starts are the same; then the old sound and the mix with
  music are muxed onto the new picture). Look at what the insert was hiding before it goes: here one covered a pause trimmed inside
  a close shot, which would have shown as a jump; the sentence after it got a 12 percent punch-in from the trim point instead of the
  pause being put back, so the film's length and its music stayed as they were.
- Single clips on the chain "raw" in an ad whose plan says "restore" (C20_OMA_DE 2026-12-30: three native takes replaced clips made
  after takes; the editor on both ways of each: 'wanov zvok zmaga v obeh primerih'). finish_wan.sh reads the chain from plan.json for
  the whole ad, so the plan's chain is switched for those runs and put back in the same script (a trap), and plan.json
  "voice_chain_exceptions" names the clips. subs_tv.py times a row's start on the level of the clip's sound: with the room of a raw
  clip under the words it began rows at 0.00 s, 2.6 s before the line, and stretched the last one over a 4 s pause. Until it reads the
  words for a raw clip: set the rows in tmp/<clip>_tv.ass from tmp/words/<clip>.json (first word -0.05 s, last word +0.25 s; a word
  after a pause is stretched backwards by the recogniser: take its start from the level) and `subs_tv.py <clip> --burn`.
  In the cut such an entry has no voice apart from its sound: the approved voices layer of the cut before is carried over entry by
  entry (same file, in and out: its stretch at the new film time) and a new entry takes the cut's own dialogue stem, so
  `cut_layers.py --remix` leaves the raw clips as they are. Read the room at their joins (film sound 0.3 s before and after each):
  here the raw clip's room stood 13 dB over the next old shot's, said to the editor with its film time before anything is laid.
- The layers of a roughcut.py film: `cut_layers.py <stems> <out>` writes the voices alone (each entry's voice file fitted into the dialogue
  stem), the effects (the clips' own sounds and the rooms) and the phrases with their speakers from the caption rows, and prints the places for
  room_gaps.py; `cut_layers.py --remix <cut> <stems> <old voices> <new voices> <out.mp4> [<new stems>]` makes the film's sound again with
  voice_even.py's layer, the picture copied. A caption row that waits through a silent reaction shot holds no voice: voice_even.py stops on
  it ('no voice at ...'), so such rows are left out. Two voice files that hold the same voice (the wav and the clip's AAC copy of it) fit a
  stem equally well and the AAC one wins by chance in the fourth decimal: take the first that fits.
- room_gaps.py on a film whose rooms were laid low for the hiss rule (C20_OMA_DE: the party murmur at -45, kitchens at -35 on the
  assembler's scale): no place read empty (0 to 1 percent of the pauses under -45 dB), the effects 27 to 40 dB under the speech; in the band
  a phone plays (400 to 4000 Hz) 34 to 40 dB under. The life of a place comes from the clips' own sounds and from the music then, not from
  the bed: read it again with the music layer.
- breaths.py on a cut made by roughcut.py from whole clips: `breaths.py --film edl.json tmp/asm_starts.json <stems>_dia.wav` and `breaths.py
  <every spoken clip>` after the restoration, before the cut is shown. C20_OMA_DE (47 restored clips): four sounds of the people were gone
  and no line of voice_restore.py had been read as one: Maria's second sob before her first line (S04 1.0 s, back with --raw), Thomas's
  exhale as he turns away (--keep, since --raw at the voice's level left it under -40 dB), the kiss itself in the hook (S01 0.5 s, --keep)
  and the breath before a line (S47, --raw). Lines that only look lost: a line in a clip that is mostly silent reads +14 to +20 dB 'beside
  the words' (the reference is the clip's middle level), a cup in the stem, a guest's voice far off.
- An edit point of the engagement cut must not go through a breath: read the voice's 10 ms levels 60 ms inside and 80 ms outside every in
  and out point (both over -32 dB to the speech = a sound is cut) and move the trim to the breath's start or end. C20_OMA_DE: 6 of 126
  entries began in the middle of an inhale after pace_edl.py's 0.3 s rule.
- `scripts/voice_swap_mix.py` changes the voices inside a cut that is already mixed and approved. `--edl <list.json> <voice
  stem.wav> <out.wav>` for a cut of intercut.py: the new layer comes from the cut's own list, after the list has given the
  old stem back on the old voices (C20_GIFTTAG_EN evening: 75 dB under it), and a gain that had made up for the old voice is
  corrected (+5.6 dB stood on one line). `<voice stem.wav> <out.wav>` for a cut without a list: it finds every spoken stretch
  in the clips' own sounds (to the sample), lays the new voice there under the old outline (mutes, cuts and loudness stay)
  and leaves a dry take it finds nowhere alone; at an L-cut it can give up to half a second to the wrong clip. Both end with
  the comparison old against new (--compare on any two layers): GONE, NEW, CLICK, MOVED, LEVEL.
- `scripts/lone_sounds.py <voice.wav>` also names a CLICK: a burst of at most 25 ms with nothing behind it, the end of a
  generated piece. Words, timing and loudness all pass on such a layer.
- `scripts/guide_level.py <file> [<file> ...]` brings Audio 1 and the voice samples to -16 LUFS in place (L605).
- `scripts/clear_voice.py <clip> [<spec.json>]` repairs a muffled clip from its own voice, free, about 40 s: an equaliser,
  a shelf per phrase, and the band over 5.6 kHz written new by an open speech super-resolution model (fetched once,
  440 MB), because above about 7 kHz a muffled voice holds only codec hiss and an equaliser alone lifts that. Then
  close_mic.py as always. Lower the phrases that turn sharp (a word full of s: -6) and the laughs and breaths (-4 to -6),
  measure against the partner's lines, and check pitch, timing and words after it. A second finish_wan.sh undoes it.
  C20_GIFTTAG_EN L05f (2026-12-24): vowels at 4 to 12 kHz from -40 to -29 dB (Sarah -28), pitch and timing unchanged.
  Only for an ad with the older chain "close": "restore" matches the tone to the take by itself.
- A voice can also sound thick because the own-sound stem carries its consonants a second time: see intercut.py's WARN.
- `scripts/clean_voice.py <clip> ...` (chain "clean", or by hand on clips already finished; free, about 10 s a clip): the noise model
  MossFormer2_SE_48K on the isolated voice (never on the raw clip: 3.23 against 3.34 on Microsoft's speech score), one equaliser to the third
  octaves of the clip's own studio take, phrases brought together by 55 percent, inhales eased, compression 1.8:1, one gain.
  C20_NEIGHBOUR_EN L04: hiss between the words -27 to -35 dB -> -58 to -80, lag 0 ms, pitch within 1 to 3 cents, breaths and a laugh kept.
  It prints the hiss before and after, WARN when some stays or the voice moved. The clip before it stays in clips/voice_v1.
- `scripts/voice_swap.py [--lay] <clip> ...`: the new voice (tmp/voice_new) against the voice of the finished clip, GONE and BACK with
  their times; --lay puts it into clips/<clip>.mp4 with the picture copied and keeps the clip before in clips/voice_v1.
- `scripts/air_bed.py <in> <out.wav> [<pole Hz> ...]`: a street or room bed without its hiss band, looped, and how loud it may lie.
  `--check <review copy> <clip | ->` reads what lies under the voice of a review copy against the speech at 1 to 4 kHz, as intercut.py reads
  a cut; finish_wan.sh runs it on every review copy since 2026-12-29 and prints WARN hiss bed over -52 dB. The number a bed FILE prints
  ('free of hiss at N dB under') does not hold for the bed as finish_wan.sh lays it: the script takes the rumble under 80 Hz off before it
  levels the bed, so a bed that is mostly rumble is lifted (C20_OMA_DE: a kitchen bed 'free at 20 under' lay at -42 at 25 under). Read the
  review copy. C20_OMA_DE 2026-12-29: a party murmur (voices behind a wall) 25 dB under lay at -35 in the hallway, bridal suite and
  reception; the editor: 'glas je nesprejemljiv spet ... ni dovolj čist, realističen, posnet od daleč', and the voices alone measured dry
  and clean. With three poles (620, 1000, 2600) at 36 under it reads -55 to -59; the kitchen bed at 31 under -55 to -59, a street at 38
  under -53. A silent clip's bed now lies 'under' dB under a voice at -16 LUFS like its spoken neighbours (it was a fixed -30 LUFS, 6 to
  22 dB louder than beside it) and is read against a voice-over at that level.
- finish_wan.sh printed only the last line of own_sound.py until 2026-12-29, so WARN own (the echo of a voice in the own-sound layer, the
  line above it) never reached a finish log: 'no WARN own' read in a log of before that date says nothing. Run own_sound.py <clip> to see.
- Not Resemble Enhance for on-screen voices: it scored as high, but wiped a laugh and the breaths and moved the pitch 5 to 23 cents.
- `scripts/dehiss.py <in> <out.wav>`: a clip's own sound without the video model's hiss, events kept; intercut.py and own_sound.py do it themselves.
  Read a noise like this at its plateau (70th percentile over time per frequency): it is missing under the words, so its lowest level says nothing.
- A noise is seen best as a picture: speech_look.py on raw, isolated, finished and the studio take, one under the other.

## continuity_pair.py and the scene by numbers
- continuity_pair.py can stop on a clip whose end frame it cannot extract (ffmpeg exit 254): build the pairs by hand,
  ffmpeg -ss (duration - 0.25) for the end frame, -ss 0.1 for the start frame, then hstack [L123]
- Compare every shot with the same setup in the scene's approved clip by numbers too: mean brightness within about 10
  percent and the same colour balance (frame scaled to 96x170: grey mean, RGB shares) [L149]
- Compare each speaker's pitch with the earlier clips of the scene, not only with the cast voice: an outlier in a
  scene's first clip becomes a jump at the cut. Settle it before the scene goes on (rubberband -F, or redo) [L149]

## shake_check.py and slit_scan.py
- A shake_check.py number above the limit is not yet shake: a person, a moving hand or a changing light in the area
  raises it. Before steadying look at slit_scan.py <out.jpg> <clip> '<t0>-<t1>:c85' through the room [L167]
- Straight lines = locked camera, straight slanted lines = a smooth move, wobbly lines = shake (c<x%> shows vertical
  motion, r<y%> horizontal). Steady only the wobble: steadying costs sharpness [L167]
- `scripts/shot_sizes.py <video> [<out/<cut>_list.json> | <from s> <to s>]` answers 'how close is this cut?': the largest
  face of every shot in percent of the frame height (close from 20, medium 12 to 20, wide under 12 or no face) and the
  share of the close shots in the cut's time, WARN over 30 percent. Its last line and float_check.py --edl's go into
  every message that shows a cut (L631). Measured on C20_DANCE_EN: an intro planned by L631 13 percent (2 of 13
  shots), the intro the editor called too close 55 (7 of 12, although it had been counted as 5 by setup names), the
  finished ad it stands in front of 74 in its body and 56 in its ending. A shot list of your own is rows of
  {"t0", "t1", "clip"}. A two-shot with both people in profile reads 'face 0 percent, wide or no face' (the detector
  finds no face from the side; C20_DANCE_EN S11, a medium two-shot by eye): look at such a shot and say its size in
  the message beside the tool's line.
- A lock takes out a shift, not a zoom. Of 15 HappyWan clips written as held (C20_DANCE_EN's ending, 2026-12-29) three
  held as made (1 to 2.4 px), eleven floated 6 to 18 px and locked to 0.5 to 2.6 px (steady_shots.py, 2 to 5.6 percent
  of zoom), and one crept in slowly (a couple on a sofa, 24.5 px): after the lock 6.5 to 7 px stay in any 2.8 s of it.
  steady_shots.py's 'move' mode keeps such a zoom on purpose, and a scale fit on background points did not hold on
  that soft wall (8 to 54 points; chained frame to frame it read 19.6 percent of zoom, fitted straight to the last
  frame 8.0): the clip is made again or goes to the editor as a question, with the pixels.
- `scripts/float_check.py <clip> [<clip id>]` measures every shot without a region drawn by hand, and
  `float_check.py --edl <edl.json>` every shot of a cut on the pictures it uses; scene_check.py clip runs it on every
  clip. It masks the large people (the detector of people_check.py), follows the band above the heads and the strips
  beside them, and prints drift and jitter at 480 px width: WARN float with the ready steady_shots.py line when a held
  shot travels over 4 px (over 40 px: a move nobody asked for, too far to lock), WARN shake over 0.3 px of jitter
  (0.5 px in a row whose prompt asks for a move: a smooth push-in reads 0.3 to 0.4 px because the band scales while it
  is followed), a note for an asked move, for a file that is already locked and keeps up to 8 px (a slow zoom or
  parallax, which a lock cannot take out) and for a close shot it cannot read (people fill the frame: draw a box for
  shake_check.py or judge by eye). On C20_DANCE_EN it read 15.2, 9.1 and 29.7 px on S04a, S04b and S06c where the
  regions drawn by hand gave 13.9, 9.0 and 28.6, and it found the unasked 133 px arc at the start of S05.
- A job sent with TD_TASK=free (for no video) from a cloud session cannot fetch its result the way a task's job does:
  cc_comfy.py's detour through Command Center needs the token of the task's house script, and free has no house
  script (the kit address answers 'No task free of yours'). The clip is made and paid, the run stops at the download
  with the proxy's 403 on the provider's storage host, and the second job of the batch is not sent. The host has to be
  allowed in the cloud environment: say so at the price of a free job, propose the exact host the proxy names when
  the first download stops (the editor allowed HappyWan's on 2026-12-30), then run the same batch again; the request
  is kept and nothing is paid twice (test T15: A fetched 9 minutes after it was made, B sent then).
- `scripts/move_profile.py <clip or film> [<from s> <to s>]` prints how one shot's move runs: the speed of the room round the
  people in frame widths a second for every quarter second, the whole travel, and whether it moves in the first and the
  last quarter second. It is the figure craft.md 3 (Sideways moves) plans by: a slow arc 0.1 to 0.25 for its whole row,
  an orbit about 1, a whip pan 2 to 3 at its peak, a held shot 0.00 (a pair that sways up to 0.05). A zoom moves the room
  too (a push-in reads 0.1 to 0.6), so look at the shot first and read the number only for a move that is sideways.
  Finding the sideways shots of a finished film is still done by eye, five frames a shot: a figure that splits sideways
  travel from zoom missed 2 of that ad's 13 and named 23 other shots (a push-in on a face away from the middle reads as
  travel, an arc that also moves in reads as none; C20_DANCE_EN, 2026-12-30).
- OpenCV's shift measure (cv2.phaseCorrelate) reads half a pixel for two EQUAL pictures on a side it pads to an odd
  length (25, 27, 45, 75, 81, 125, 135, 225, 243, 375, 405, 625 px). Added up frame by frame that is a camera that
  travels: top5 at 480x854 (42 px high, padded to 45) read 68 px over a locked shot, and so did every strip 72 percent
  high (614 px, padded to 625). `camera_motion.py` now takes that reading off every box (`zero()`), so shake_check.py,
  steady_shots.py and float_check.py give the same numbers on every region. A steady_shots.py run from before
  2026-12-28 that printed a move of tens of pixels on a shot that looked still was this error: make that lock again.
- A slow float is the commoner fault with HappyWan: the prompts said "locked off" and five of nine clips still travelled
  7 to 17 px in 5 to 7 s with a jitter of only 0.1 px (C20_DANCE_EN, 2026-12-28; a held shot stays under 2 px). The
  editor reads that as camera moves. Measure every clip, and give a close shot a box of room that no hair or shoulder
  enters (the hood above her: b45,0,100,12; a region two boxes: bX0,Y0,X1,Y1+X0,Y0,X1,Y1, the second without the b). Two
  boxes that disagree (2 px against 40 px) mean the larger one holds the person: the smaller is the camera.
  `steady_shots.py <clip> <out> "<t0>-<t1>:<region>"` locks it at 1.8 to 3.1 percent zoom, down to 0.5 to 2.7 px. Lock a
  setup that returns in the cut as ONE range, so both pieces sit in the same frame, and make the range cover every used
  frame: the zoom starts and ends at its edges.
- steady_shots.py keeps every frame at its own number since 2026-12-28. Before that its "-shortest" dropped the last 2 to 4
  frames of the file: a shot that ran to the end of its clip came up short, every later join of the intercut.py list sat
  those frames early, and intercut's WARN cut named "a hard cut of its own" two frames before two joins. Count the frames
  of a steadied file against its source when a cut made from it is shorter than its list.

## phoneme_fix.py: a word from the speaker's own sounds
- German '-zig' that came out as '-zehn' ('vierzig' heard as 'vierzehn', C20_MUSEUM_DE S01, 2026-12-30): in 10 ms frames the
  stretch after the vowel is voiced and lies under 500 Hz (a nasal) where an ich-sound would be unvoiced with its energy above
  3 kHz. Donor: the ich-sound of the same speaker's 'Durch' in the same sentence (60 ms, centroid about 4 kHz). Of 36 placements
  the best laid it over the nasal and the last 15 ms of the vowel (3.455 to 3.545 s for a nasal at 3.48 to 3.54), no gain: 5 of
  6 readings (small and medium, the word, the phrase, the sentence) heard 'vierzig', the original 1 of 6. Swapping the vowel for
  the speaker's short i as well made most placements worse. A donor shorter than 50 ms stops the script on a long slot.
  The editor heard this repair as a cut at once (the ad runs on the raw chain): the recogniser votes pick the best placement,
  they do not say it is inaudible. Send such a repair as an excerpt beside the original and offer the new take with it.
- Step by step: demucs stems of the raw clip; sound_profile.py on the vocal stem for the wrong word and donor words
  (same clip, same sentence when possible); name the missing or wrong sound [L152]
- A missing ch shows as one unbroken voiced stretch, a glide as a moving centroid. Donors within about 10 percent of the
  spot's pitch: a fricative from a word end, a plain vowel from a stressed syllable [L152]
- Never a donor from a diphthong's start. Make four or five placements with phoneme_fix.py, let the recogniser read each
  in three windows (word, with the word before, sentence), keep the one read right most often [L152]
- A syllable wrong in an emotional line: take the donor from the same morpheme where there is one ('ge' of her 'gelacht'
  for 'zu-ge-kriegt'), found on the vocals stem by energy and zero crossings in 20 ms steps [L301]
- Try a small grid of boundaries and donors and keep the one both recognisers hear as the script word in a tight and a
  wide window [L301]
- Then give the editor a short excerpt around the repaired word to listen to [L152, L301]
- Crying and excited lines run 4 to 6 semitones above the take (f0_low.py): rebuild from own sounds: a vowel from
  another word at the local pitch, a missing ending from a neighbour word [L185]
- An extra syllable: mute it (-70 dB) and put a t closure from another word in front [L185]
- A blurred word the same speaker says in another clip of the same place: take it from that clip's Demucs vocals stem
  (phoneme_fix.py only takes donors from the same clip), speed it up with atempo to the slot between the neighbouring
  words' energy dips, level it to the replaced words, lay it over the clip's own no_vocals stem with 10 ms fades, write a
  new raw with the picture copied and run finish_wan.sh on it (C20 S25 'your body' from S23: 4/4 read right) [L538]

## Take swaps where no mouth is on screen: auto_swap.py, swap_audit.py, insert_word.py
- auto_swap.py <raw> <clip> <first> <last> --run <out> (R27: only where no mouth is on screen) takes qa_gate's REAL
  ERROR list, finds each wrong word and the right one, runs patch_match.py and qa_gate [L155]
- Check fits under x0.75 (widen the slot into the following silence), words at the very start of a clip (whisper
  stretches the first word: set the edges by hand) and near-miss consonants (consonant_patch.py first) [L155]
- Before insert_word.py fills a word qa_gate calls missing, look at the sound profile of the gap and the second before
  the cut: an interjection (Oh, Ach) is often there, said before the speaker's shot [L185]
- Insert only into real silence, and before any take swap compare the speaker's pitch in this clip with the take
  (f0_low.py): an emotional line far above it is rebuilt from own sounds instead [L185]
- After swaps run swap_audit.py <swapped raw> <original raw>: each swap's pitch against the original voice there and the
  words around it; more than about 10 percent off is rebuilt from the speaker's own sounds [L160]
- Prove nothing of the old word is left: separate the swapped clip, subtract the new words, read the window in 40 ms
  steps at room level. Old sound hides in consonants ('kt', 's') and 60 ms after the fade-out [L400]
- Then rebuild the window from the room stem, the leaked stretch replaced by quiet room sound, plus only the new words,
  up to the next cut; the speech check does not hear the residue [L400]
- A word taken out where no mouth is on screen needs no new recording (C20_NEIGHBOUR_EN: "three free gifts" > "three
  gifts", twice, free): cut from the middle of a vowel to the middle of the same vowel ("three | free", 6 ms crossfade on
  the pitch period, pitch step under 5 percent), or in the silence before the next consonant when the pitch would jump
  there. Shift the shorter sentence so its end stays near the old end, and time its captions again; the picture stays
- A sentence replaced inside a finished mix by taking the old voice off it: first fit the gain at which the mix holds it
  (least squares over the sentence: a stereo voice file averaged to mono sits 3 dB under ffmpeg's -ac 1 of a float mix)
  and demand a rest under -35 dB. Then look at the spectrogram of the finished film: the recogniser wrote the right
  words in three of four readings over an echo of the old sentence 8 dB down [L645]
- A listening shot that replaces a two-shot where the listener laughed leaves the laugh under the speaker's words: mute
  the clip's voice over the phrase and lay the phrase from the take (speaker off screen) [L325]
- Match it to the speaker's clip voice: EQ from the third-octave average spectrum of the same words, then the level;
  check the pitch is within 10 percent first. Muting only the pauses leaves the laugh audible [L325]
- wordpatch.py cannot swap a unit that starts at the first word of the reference audio (empty patch): give the
  reference the previous line too and shift i1 and i2. A word it cannot find at all: `scripts/wordpatch_at.py` with
  times found by hand.

## swap_shot.py: recasting one speaker
- In an ad made with takes a recast is finished only when the old voice is out of reach: the same hour its own files go to takes/dropped/ (a series with several speakers stays for the others), every line of that
  speaker is cut again, phone lines and voice-over too, and voice_source.py says OK (Before a final goes out). From then on a line is cut from the new voice's folder, never from takes/<scene>_iso.mp3.
- A voice-over exchanged in a finished film (free, C20_NEIGHBOUR_EN 8:20): the old one lies in the voices layer as a plain sum, so it is taken out exactly (its place and gain by correlation, -166 dB left); the
  new phrases start where the old ones did, 0.2 to 0.4 s behind the cut of their shot, the last one ends 0.1 s before the closing chord. Jane read the same text in 13 s where Charmion took 17: the picture
  stays, the pauses grow to 0.6 to 1.3 s, the music rises by 2.5 to 4 dB in them and keeps its 15.5 dB under every word; captions on the new words, patch_film.py puts only that ending in.
  A word that has to go ('three free gifts') goes at two places of the same sound, pitch and level: the end of the r in 'three' to the end of the r in 'free', 0.29 s, 268 against 270 Hz.
- When the editor rejects one speaker's voice after clips are finished, patch only that speaker's shots, never whole
  clips: one priced batch of one-shot patches (whole clips cost two to three times more) [L436]
- Each patch opens exactly on a frame of the old shot (from the _TV file after headroom), a mid-shot frame as second
  reference, his line from a new take 1.2 s in, length ceil(5.4 + line length) s [L436]
- Identity sample as the editor chose for the ad (R45). Silence the cleaned patch voice outside his words, their edges
  from the voice's own onset, not the recogniser (its first word came 0.4 to 1.3 s early) [L436]
- swap_shot.py <clip> puts the patch in place of the old shot by frames (pre and post margins), matches his word level,
  splices the approved bed on the same time map and maps the stings; the rest stays [L436]

## Picture fixes on a finished clip: headroom.py and crops
- Crop, push in or retouch shots on the un-subtitled tmp/<id>_TV.mp4 (cut by frame numbers at the cut times, fix those
  segments, concat), then burn the subtitles again (subs_tv.py <id> --burn) [L122]
- A fix on the finished clip also scales and shifts the burned subtitles, which must keep one size and place across
  shots [L122]
- NOT for a video that goes out (editor, 2026-12-21, L493): Command Center's review rejected a final for the blurred
  band on top of a moved shot. A face too high for 1:1 is regenerated with the HEADROOM block (craft.md 3); the two
  lines below describe the old tool, kept for reference frames and tests only.
- headroom.py <in> <out> <px> moves the picture down (90 px of 854 where eyes at 23 percent cut the head top in 1:1) and
  fills the band with the frame's top rows, stretched and blurred [L253]
- Only when the top of the frame is out-of-focus background. In a clip, list the shots in tmp/<clip>_headroom.json and
  finish_wan.sh runs headroom_spans.py; how many px: craft.md 3 [L253]
- face_height.py <clip or still> [every n frames] [from] [to] prints forehead, eyes and chin of every face in percent of the frame
  height: compare it with the Blender view's number before deciding whether a shot is too high (C20_NEIGHBOUR_EN S32e, 2026-12-24)
  Since 2026-12-28 it also says WARN side when the side of the frame cuts the largest face by 8 percent or more for three looks, and
  scene_check.py clip runs it on every clip (C20_NEIGHBOUR_EN S37: 13 to 33 percent of her cheek outside; S33: her step into the frame, no fault)
- Otherwise enlarge that one shot about 12 percent, anchored at the top centre, on the raw file before finishing, then
  crop_check.py 1:1 again (a push-in on a hand-on-middle MS put the eyes at 21 to 22 percent) [L343]

## Retouch: bag_fix.py, match_luma.py, keyed fills
- First R27: a fault in a generated shot's picture is fixed in the reference and the part regenerated, never painted,
  composited or inpainted into the shot. A gatepost copied from the same frame and laid over the shot to hold a
  floating gate was rejected at once ('katastrofa, nestoj prerisovat ... proti vsem pravilom', C20_NEIGHBOUR_EN,
  2026-12-21) [L497]. The notes below are older; use them only for exposure matching or a retouch the editor asks for
  by name.
- A stray prop in a locked-off shot: one Seedream edit of one frame ('remove only the bag, change nothing else', about
  0.04 USD), then bag_fix.py <clip> <plate> <start> <end> ... on tmp/<clip>_TV.mp4 [L252]
- bag_fix.py puts the plate back only where it differs (largest blob and neighbours, soft edge, colour from a ring).
  'Change inside the mask' stays under about 9; part left: lower BAG_TH to 28 (default 45) [L252]
- A patch darker than the shot it replaces and brightening during it (luma 70 rising to 97 against 113): compare mean
  luma per half second, then match_luma.py <in> <out> <target> (per-frame gamma, smoothed) [L270]
- Remove a small object (a ring, a mark) keyed to its position frame by frame, changing pixels only in a small disk
  there; never select by colour over the frame. Never for a label (product_and_policy.md 3) [L331]
- Compare every frame with the original: the changed box lies on the object, nothing changes on a face or body. A sharp
  band across a finger: fill along it from the skin on both sides; a streak: local median [L331]
- A small light the model added beside a prop: follow its bright core from a known frame (brightest pixel in a 6 px
  window) and inpaint a 20 px disc cut off on the prop's side; a colour mask smudges the prop's edge [L426]

## Overlays and inserts in the edit
- An overlay or insert laid with ffmpeg sits on the 24 fps grid: start at a whole frame (k/24), end exactly on the
  clip's own shot change (hold the last frame with tpad clone), then flash_check.py on the clip [L386]
- Every gap between an insert and a cut leaves a 1 to 11 frame flash, found otherwise only after a full rebuild [L386]
- A free insert from a still that is paid already: `scripts/still_move.py <still.png> <out.mp4> --from x,y,width --to x,y,width --frames n` makes a
  real camera move with depth (near things pass faster than the wall, so it is no zoomed photo) at 480x854, 24 fps, with the clips' grain, about
  20 s a shot. For objects, rooms, streets and the product; never for a face or hands. Look at the still at full size first, and at the last frame;
  `WARN fold` names edges that bent. C20_GIFTTAG_EN (2026-12-28): 8 of the ending's 31 shots (18 of 69 s) and two memory inserts of the kitchen
  that had shown act 2's footage again, instead of about 1.10 USD of silent clips; the editor's verdict is still open.
  - Several things that must all stay whole in the frame: a small push-in and `--orbit` (the wall behind slides, the things stay). A big thing right
    in front of others (a cup before a box) needs a wide guard round its edge, or its rim doubles: C20_NEIGHBOUR_EN's three gifts (8:30, L693) with
    `--from 718,1338,1370 --to 702,1434,1256 --orbit -80 --edge 65,16`; the default edge with an orbit of 120 doubled the rim. Look at the first and the last frame.
  - A frozen wisp of steam gives the photo away: take it out of the still first (R13; a grey opening as wide as three wisps, inside a soft mask),
    keep the depth file under the new name.
  - The film's light: put the still into the clip's framing, read one curve per channel (B, G, R) against the clip's graded frame, blur 0.4 px to its
    sharpness; the mean difference went from 11 to 2.5 levels.
  - A paid clip whose camera stood still is a source too: `still_move.py clip.mp4 out.mp4 --start <frame> --frames n --from 240,427,478 --to 236,426,430
    --far .85 --edge 15,6` (480 px: at most 115 percent). No orbit in front of a window: it bent the ladder behind the pouch.
- A clock's ticking on the beat of the music, made free: scripts/examples/mk_tick_example.py (C20_GIFTTAG_EN ending, 2026-12-28).
- Never paint an effect on a person: no glow, highlight, tint or drawn overlay on a face or body to show water under
  the skin or any other mechanism. The editor rejected the light-blue glow cut-ins this file once described (C20,
  2026-12-21: 'to ni realistično serija still, tega se nesme počet'). Show a mechanism with real footage: the speaker
  explaining, the person's own close-up in natural light, a real prop insert [L508, replaces L385]

## Edit lists and joins: assemble_sync.py, roughcut.py, scene_check.py seq, join_match.py, patch_film.py
- `vowel_check.py <clip> t0-t1:label ...` decides a word two recognisers hear differently, before a patch is priced: it reads the vowel's
  formants beside sure words of the same speaker. C20_MUSEUM_DE: S10 "Tesse" for "Tasse" was real (second formant 2100 to 2200 Hz, a front
  vowel; patched), S13 "ihn lieben" heard as "im Leben" in 5 of 6 tight windows was a false alarm (314/2692 Hz, the same as her "sieben").
- `vowel_swap.py` repairs one wrong vowel for free with the speaker's own right one (needs `pip install praat-parselmouth`). C20_MUSEUM_DE S12:
  "Tosse" for "Tasse" stayed wrong in a paid patch with the vowel named in the prompt; the a of "hat" from the same sentence, with the old
  pitch line, read as "Tasse" in 7 of 8 windows, no join in the spectrogram. A vowel from another clip was read wrong in 3 of 8.
- `WARN float` with a jitter of 2 px and more in a shot where a hand is raised to the top edge: the box above the head follows the hand,
  not the wall (C20_MUSEUM_DE S09: 36.8 px read, 1.0 px on the wall beside the hand). Before locking it, run steady_shots.py on a box
  of wall only ("t0-t1:bX0,Y0,X1,Y1"); "moved up to 1 px" means the camera is still and the raw clip stays.
- WARN float with a `top4` line in a close-up whose hair reaches the top of the frame (C20_DADBOD_EN S05d, 2026-12-31): the box held the hair, the
  tool followed the head and wrote the shake INTO a still shot (cabinet edge 1 px up and down in the raw clip, 14 px after steady_shots.py; the
  editor saw 'weird camera shake'). Read one straight edge of the set (a cabinet, a door frame) before and after; when it stands still in the
  raw clip the WARN is false and the clip stays as made, and no steadied file goes into a cut without that second reading.
- `WARN lips` of finish_wan.sh stands at the END of its line ("... shut in time 33% -> WARN lips"): a grep for `^WARN` misses it, and two
  clips went to the editor without a word about it (C20_MUSEUM_DE S05, S06, 2026-12-31). Grep `WARN` without the anchor. Then measure
  with lip_env.py per shot (no word times in it; lip_closures.py leaned on words that ended 0.1 to 0.3 s after the voice).
- One shot of a raw clip made again (a patch clip of that row alone) is laid in before the clip is finished, frame for frame, with
  the clip's own sound kept: the cut frames from `ffmpeg -i raw.mp4 -vf "select='gt(scene,0.12)',showinfo" -f null -` (time x 24),
  then trim=start_frame/end_frame on both files and concat, the patch's frames taken from its middle (never from frame 0), the
  frame count equal before and after. finish_wan.sh then runs on that file (C20_MUSEUM_DE S02, frames 260 to 321, 2026-12-30).
- One shot or one caption changed in an approved film: `scripts/patch_film.py <film> <out> <first>-<last>:<new.mp4>` encodes only that shot and
  copies the rest bit for bit, the sound too, and proves it (25 s for 9 min in place of a full render; every hard cut of our films is a key
  frame). The labelled copy is patched the same way with the shot's labelled version. Change the shot's list as well, or the next full render
  brings the old picture back (C20_GIFTTAG_EN v9, 2026-12-29: two repeated inserts and a caption on two chins). `--sound <new.m4a>` lays the film's new sound
  and lets a new shot be longer or shorter; the film's mix from before the limiter gets the same frames in the same place, and only short windows around the change
  come from the scene's new mix, at the gain measured on its unchanged speech (v14: +12 frames, 213 of 12946 frames changed, no sample outside the windows).
- A cut inside someone's getting up or sitting down: `scripts/people_check.py --moves <film.mp4>` names it (WARN move, about 35 s for 9 min; L530).
- The whole ad from finished parts of intercut.py: join the pictures of the finished files, but build the sound from the parts' own tmp/<NAME>_mix.wav at
  the gain of their finished files (fit it by projection: the finished file runs 239 samples late, the limiter's look-ahead) and limit once, with
  `alimiter=…:latency=1`. Where one theme runs on over a join, fill the cutter's 20 ms fade with the theme itself, or the music dips there. A swell the
  part lacks is added as the same theme at the same place, multiplied by the difference of the two gains: in phase, nothing is rendered again
  (C20_GIFTTAG_EN rough cut v5, 2026-12-28).
- scene_check.py pre reads plan.json in fixed shapes and stops with a traceback on another one: "states" is
  {clip: {"start": {person or "set": "..."}, "end": {...}}}, "props" is {name: {"what", "timeline": [{"clip", "start",
  "end", "action"}]}}, "sound" is {place: {"bed": "sfx/<file>", "under": 22}}, and each entry of "clips" carries "loc".
  It looks for a setup's still as locations/<place>*_set_<setup>.png and for its view with the same wildcard, so a
  variant staging whose id starts with the place's id (L01b beside L01) can be paired with the wrong view: look at
  tmp/<clip>_setups.png and compare the right pair yourself (C20_OMA_DE S01, 2026-12-24)
- A room's "db" in an edit list is not plan.json's "under". "under" is LU under one clip's voice (finish_wan.sh's review copy); "db" is dB
  under the RMS of the loud dialogue samples of the whole cut (assemble_sync.py), so a room laid with the plan's number comes out louder, and
  louder still under a softly spoken line. C20_OMA_DE rough cut v1 (2026-12-29): the review copies read -53 to -60 dB at 1 to 4 kHz, the cut from
  the same clips -45 to -53 (a median of 4 dB up, 10 dB under the softest lines); 13 dB under "under" 36 for the party murmur did not exist in
  any check. roughcut.py now writes the assembler's stems (tmp/<cut name>_dia.wav and _fx.wav) and runs `cut_hiss.py <stems>` on every cut:
  the room of each place against the speech of each of its entries, `WARN hiss cut  room <place> ... Lower its "db" by <n>`. What came out
  clean there: the party murmur at -43 (under 36), the kitchen at -35 (31), the office at -32 (29), the street at -42 (38): the softest entry
  under -52, the median at the review copies' -57 to -60. The clip's own sound is read only where an entry holds a second of pause.
- A picture insert or a reframing goes on the clip WITHOUT captions (raw/<clip>_clean.mp4) and its captions (tmp/<clip>_tv.ass) are burned after
  it: laid over the finished clip, an insert hides the words spoken under it and a zoom moves and enlarges them (C20_OMA_DE: the alarm insert
  hid three caption rows in every review file). A row that starts under an insert of a product gets its own height (\pos y) so it keeps off the
  pack. An overlay stream that ends on its last frame leaves the clip's own picture standing for one frame before the clip's cut: let the
  insert run two frames longer and close it with the overlay's enable window (flash_check.py found the frame).
- roughcut.py runs assemble_sync.py, which re-mixes every entry in mono and normalises it again, and its labelled copy
  uses a Mac font (/System/Library/Fonts/Helvetica.ttc): to join approved stereo act mixes, join the finished files frame-exact,
  make the dip with ffmpeg fades, run flash_check.py and arc_sheet.py, and draw the labels with Inter in the cloud
  (C20_GIFTTAG_EN rough cuts v1 and v2, 2026-12-21). flash_check counts each frame of a white glare as a 1-frame shot.
- roughcut.py now draws its labels with Inter (drama-ad assets) or DejaVu when the Mac font is missing and opens QuickTime
  only on a Mac. assemble_sync.py rooms take an optional "lead" (seconds the place's sound leads the cut, default 0.7;
  0 starts a new place at the same time on the cut, overrides.md O24), and its loop no longer hangs on a room or bed file
  of 1 s or less (a 1 s silent room looped forever: the crossfade was as long as the file; C20 rough cut v1, 2026-12-22).
  An entry's own sound without a bed (tmp/edl/<id>.mov: the clip's frames copied, PCM sound) keeps the approved mix of a
  scene when the beds come from rooms: the voice, the placed foley and the clip's own stem, never a review copy whose bed
  would double the room
- roughcut.py works in parts, half the cores at a time: assemble_sync.py encodes every entry on its own and keeps it in
  tmp/asm_parts under the MD5 of its picture and frames, so the next version of a cut encodes only the entries that changed;
  the labels are drawn on slices and the flash check runs beside them (C20 rough cut v2, 34 entries on 4 cores: 3.6 min for
  the first run instead of about 10, 2.1 min with the parts kept, the same picture to the bit). Parts carry no colour tags and no B-frames, because a mix of tagged and untagged clips
  changes the stream header at a join; unequal parts fall back to the old single pass. Compare a new version with the last
  one outside the changed entries (every frame, and the sound in windows): a bed that runs on under later clips shifts with
  the new length, so only its quiet windows may differ
- assemble_sync.py ends with one fixed gain to -16 LUFS and a peak limiter when plan.json "voice_chain" is "restore" or "clean" (or
  edl.json has "final": "gain"); "final": "loudnorm" keeps the old one-pass loudnorm, which lifts every pause by 2 to 3 dB (L614).
- roughcut.py names a cut that goes through a spoken word (WARN word: the rest of the word is heard alone at the cut) and
  lone_sounds.py on the voice track names every other short sound that stands alone: look at the picture there, many are real.
- Footsteps under a regenerated walk: read the landings off a sheet of every second frame of the feet and place the single
  steps cut from the existing file on them, about 0.9 dB down per step when the person walks away (C20 S05x); the old file's
  own rhythm started a second before her first step
- A dip between two dark pictures: 4 black frames inserted between an 8-frame fade out and a 12-frame fade in measured
  as 9 black frames on arc_sheet's DIP line; with no frames inserted the fades alone measured 4 out, 4 black, 9 in (R48)
- Write edit-list in and out times as math.floor(frames/24*1e5)/1e5, never round(x, 4): round(235/24, 4) = 9.7917 makes
  assemble_sync.py take frame 236, a flash and a 1-frame offset at the join [L243]
  assemble_sync.py and roughcut.py now take a time within 0.01 frame of a frame boundary as that frame, so a rounded
  time no longer adds or skips one (C20 rough cut v1: round(319/24, 6) took S02b's frame 320 and round(343/24, 6) the first
  frame of S12's replaced reaction; caught before the cut went out). Still write them with floor
- In edl.json (roughcut.py, assemble_sync.py) an out time names the last frame that stays: out 297/24 keeps frames 0 to 297, 298 of
  them. To keep n frames write (n - 1)/24. In intercut.py's list the out frame itself is left out, so the same number keeps one frame
  less (C20_NEIGHBOUR_EN S07 before its bridge, 2026-12-28: one frame more than planned, harmless there because she stands still)
- Never join clips with ffmpeg's concat demuxer when their sound differs in rate or channels: a 44.1 kHz part
  (anullsrc=r=44100) among 48 kHz clips shrinks 8 percent and every later clip speaks early [L457]
- In one ffmpeg graph, a picture joined with the concat filter counts in microseconds: a label or picture laid over it with its own clock
  is missing in two frames of three after the first join and blinks. Put `settb=1/24,setpts=N` right behind concat (C20_GIFTTAG_EN,
  2026-12-30: EIGHT WEEKS LATER blinked in the first export; the frame by frame comparison with the former film found it) [L682]
- Join a scene with scene_check.py seq (a trimmed part as <id>=<file.mp4>), a rough cut with roughcut.py. A join of your
  own: every part at -ar 48000, then under 40 ms and 0 frames at every clip [L457]
- HappyWan cut away before a trailing line ended and the next shot opened on glitch frames (distorted teeth): cut those
  frames with their sound (frame-exact, 30 ms audio crossfade), then run the speech check [L327]
- A run of dark frames at a cut inside a clip (brightness under a third of the shots around it) is a model-made dip: cut
  it out in the edit list, as two entries of the clip around it [L160]
- A clip that continues the last shot ('opens exactly on @imageN ... continues the same shot') can open on that moment
  at another framing and push back in (S03: 1.58 times wider): scene_check.py seq prints WARN frame. Repair it free:
  `join_match.py raw/<prev>.mp4 raw/<next>.mp4 raw/<next>_jm.mp4` (the previous raw when it is finished to its end), then
  finish_wan.sh on raw/<next>_jm.mp4 (the cached isolation is reused) and the sequence again; over 1.8 times, or no
  matching view, generate again [L488]
- A small jump counts too: S08 opened at 1.024 of S07's last frame and 12 px off, a visible bump at 480p. join_match.py
  used to leave anything within 3 percent alone while the sequence check warned from 1 percent; since 2026-12-21 both
  use 1 percent of scale and 0.8 percent of the width (S08 after the repair: 0.998, 1.007, 1.001 at frames 3, 8, 16)
- That repair of S08 passed the check and still jumped (editor 2026-12-28: "slika na rezu preskoci"): the people matched, but the
  background sat 39 px further right, because S08 was filmed from another camera position. A re-framing moves both together,
  and the dissolve shows the lamp twice. join_match.py now measures the background apart from the people and stops with WARN
  parallax, scene_check.py seq warns too (S02->S03, repaired and approved: no second group; S07->S08: 120 points, 39 to 42 px).
  Three free optical-flow versions of the move (all, by layers, by cut-out people) left torn hair and scraps of wall round both
  heads: do not spend time on them, go to the bridge (next lines)
- preflight.py reads single-letter setup names only (SETUP W, not W6): name a new setup with a free letter of the
  location, or every row warns 'names no SETUP' (C20_NEIGHBOUR_EN, 2026-12-21)
- preflight.py on a HappyWan clip: pass the house comfy.py's job file as the second argument
  (`preflight.py L05f tmp/L05f_t1.json`): since 2026-12-24 it reads its "refs", "seconds" and "audio" (a missing
  picture, no Audio 1, a person of the clip's rows without a sheet, a wrong length); before that it stopped on
  Seedance's 'content'. A clip of a parallel batch still gets the R23 warning (no last frame of the clip before
  exists yet): say so and attach the stills of its own setups.
- preflight.py on a coverage clip (plan.json clips[] "coverage": true: one camera, one speaker, cut in the edit): since 2026-12-24
  it asks only for the sheets of the people in the clip's "states", reads only the lines in its line_times, and leaves out the
  R23 warning and the reaction after a hit (another clip's shot; the EDL gives it 1.5 to 3 s). Before that 14 clips gave 60
  false WARNs, and the real ones (a negated action, a wrong word in the states) were lost among them
- scene_check.py pre: a cut that jumps in time on purpose is written as plan.json states.<clip>.jump = "a minute later, ..."
- preflight.py's rhythm WARN on a one-take reveal in short lines (R21, L505) stays with that reason, and it counts a
  hit's reaction only by its own words (swallow, jaw clench, looks away, breath catches, eyes shine, a smile breaks,
  laughs...), so write the reaction's actions with those words (C20_GIFTTAG_EN L05, 2026-12-21)
- When join_match is not enough (the editor still sees the jump; C20 5:27: pose and framing 8 percent apart), put a silent
  HappyWan first/last-frame bridge in a pause (L520). Set first_frame to the frame after the last one shown and last_frame
  to the first frame of the next take, with 2 s, audio off, both as data: PNG at 480x854, and ratio 9:16. Then continue
  the take from the frame after its matched one, unscaled.
- C20 B07_br (49 frames): seams within the natural frame step (3.9 and 3.0), aligned to 0.2 px, but 2-3 luma levels
  darker than both neighbours. Lift it in the same ffmpeg chain as the cut, with
  `geq=lum='(lum(X,Y)-16)*(g0+(g1-g0)*N/(n-1))+16':cb='cb(X,Y)':cr='cr(X,Y)'`, where g0 and g1 come from the Y-plane
  means of both seams. An RGB round trip through numpy and libx264 left a -1.8 level offset, even with BT.709 tags.
- Someone who must arrive in a shot of a finished film (C20_NEIGHBOUR_EN 6:21 to 6:49, 2026-12-29: 1 picture and 4 clips, 14 s, 0.75
  USD, all first takes, sound untouched): (1) take the last frame of the shot before; a picture edit adds the person, and only the
  person's region goes back into that frame (same place, light matched); (2) HappyWan first/last frame from the one to the other,
  4 s, audio off: one continuous shot with the shot before (background within 0.15 px), its first frame skipped; (3) the next clip of
  that setup opens on a late, settled frame of it; (4) a shot with a line is ordered in reference mode with the line cut from the
  film's own voice layer as Audio 1; its in-point is where the loudness curve of the clip's own voice lies on the film's (match 0.99,
  lips right to the frame), so the sound stays; (5) one tone curve per shot (these clips came 2 levels too dark), captions burned from
  the same .ass, patch_film.py; then the same frames into the clips of the edit list, and one full render to prove it; (6) he leaves
  on screen too: the first version cut to the wide on the last word of the call, and its window was empty one frame after he had stood
  there. The clip's own tail had it all (he pockets the phone and walks off, she lowers hers and looks up), so the shot runs on to one
  frame before the next line; four calm frames left out (a double step no larger than the steps around it) made it fit.
- bridge_fit.py <prev raw> <first_frame's number> <bridge> <next raw> <last_frame's number> <out> --frames 40 --bg <where only the
  place is seen>: fits a bridge between two takes of one moment filmed from two camera positions (C20_NEIGHBOUR_EN S07br, 2 s, first
  try, 21.10 credits, 1:51 of rough cut v6). The bridge met both pictures to 0.1 px and the camera went one way only, and still
  needed three things, all free: its first and last 3 to 4 frames were 2 to 2.5 levels too dark in the dark and middle tones only
  (one gain cannot match that); the model skipped part of a frame five times (steps of the lamp twice as long, or none); the
  camera ran at full speed into the next take, which stands still. After it: light within 0.2 levels at both seams, the camera
  leaving softly and settling over 8 frames, 49 frames read in 40. bridge_retime.py is for a bridge whose people and place move together.
  - The pictures sent: the last frame of the first take where the head is at rest and the caption is gone (S07 f297 of 313), and
    a frame of the next take before its lips open (S08 f2); both from the raw takes, never from a captioned or re-framed file.
  - The prompt that worked (prompts/S07br.txt): one single continuous shot from the first frame to the last, no cut, no dissolve;
    who holds and looks at what; "her lips close softly and stay closed, she takes one quiet breath and blinks once"; nobody
    speaks; "only the camera moves: it glides slowly and evenly a hand's width to the right ... always in the same direction,
    never back, and settles gently"; the lantern, the wall and the street slide evenly behind them. She blinked twice: natural.
  - In the cut: the next take goes in again from its untouched raw (not the re-framed copy), its first caption starts with
    the voice, so that no caption appears on the seam; the pause grew from 1.4 to 2.3 s, the ad by 0.9 s. The room's bed runs through.
- Put the speaker's cut-off last sound back from the cleaned voice before the patch (C20: the 'Mmh' tail from
  voice_v20). Split a subtitle row that would stand over the silent bridge (L509).
- bridge_retime.py (L522): a bridge made from a still can turn the arriving motion back in its first frames.
  - `join <prev> <last kept> <bridge> <first kept> <out> --lift g0 g1`: cuts both ends before and after the turn, with
    one optical-flow in-between frame.
  - `retime <bridge> <out> --prev <prev> --prev-last <n>`: carries the arriving camera on, settles it, and reframes in
    one move. The ends stay untouched and everything is done in YUV.
  - C20 v30: seam steps 3.3/3.4/3.1. Smooth the correction over time (sigma 3 frames): unsmoothed, the ~1 percent
    measuring noise put 10-level jolts into the picture.
  - Any warp of YUV planes fills its border by replication, never with 0. U and V at 0 are green: C20 v30 showed green
    lines on the left edge of the bridge (up to 17 percent of the edge pixels; the editor saw them). Fixed in v31. After
    every warp, count edge pixels with U and V both under 100: the original clip has none.
- repeat_check.py on a film cut with assemble_sync.py: give it the edit list (`--lists edl_final.json`, from the ad folder; since 2026-12-29).
  Then every REPEAT says whether it is the same footage or one person who keeps still, and the last line counts the shots that share source
  frames. C20_NEIGHBOUR_EN v17: five repeats, all people standing or listening, no source frame used twice.
- STILL (since 2026-12-29) names every place where for 1.2 s or more nothing moves and the camera neither: an insert that reads as a photo (L693).
  A REPEAT inside one shot of things ("someone keeps still") was the same fault, seen five cuts earlier and passed: read both lines together.

## speech_look.py: is the word missing, dragged or late?
- Word times cannot tell. Whisper stretches the first word of a line back over the silence or breath before it: finish_wan.sh
  then says DRAGGED (x1.40, x2.01) on a line that is right and subs_tv.py starts the caption up to 3.5 s early; and it writes a
  swallowed word as if it had been said. `speech_look.py <clip>` prints the voiced stretches of the clip beside its guide
  lines; `speech_look.py out.png raw/x.mp4:0.4:2.2:"raw" takes/y.wav:0:1.5:"take"` shows both as spectrograms. Eight warnings of
  C20_NEIGHBOUR_EN's 13 Christmas clips came down to one real fault this way (S32's swallowed "I'm").

## said_twice.py: a word the model said twice
- `said_twice.py <raw clip | voice.wav | the film's voice layer>`: WARN twice with the second, the distance and the words there. 5 s a clip, 7 s for
  9 minutes without a hit. finish_wan.sh runs it on every raw clip; run it once more on the voice layer of the final (assemble_sync.py with
  ASM_STEMS=<prefix> writes <prefix>_dia.wav). The recognizer hides such a word: it writes it once, with a low probability [L516]
- The repair in a J-cut (C20_NEIGHBOUR_EN 7:11, free): the first copy out, the off-screen words before it later by the same time, the gap filled with
  the scene's own air, the lips untouched; then the cut to the speaker and the caption move with the words [L486]
- patch_sound.py puts the repaired stretch into the finished film's sound packet by packet, everything else stays bit for bit; then patch_film.py --sound.
- Kept versions of a final are real copies: `cp new.mp4 old.mp4` writes through a hard link (`ln`), so a linked backup silently becomes the new film
  (C20_NEIGHBOUR_EN v14, 2026-12-29; rebuilt from its full render). Use `cp --remove-destination`, and compare md5 of every kept version after a new final.

## match_look.py: a clip back on the colours of the frame it opened on, and BT.709
- match_look.py on a clip that does not open on its still pixel for pixel (2026-12-29, C20_DUBAI_DE I1WR: HappyWan widened the frame): `fit` prints
  a mean colour error of 0.12 where aligned clips give 0.015, and its table then moved the cheeks to L 55, hue 55 (the footage: 46, 50). Read
  that error before `apply`: over about 0.05 the clip is graded by anchors instead, the cheeks of the clip against the cheeks of the footage's
  close shots, as a small colour table for the warm mid-tones only (L +4.7, a -1.6, b +3.8, weighted by b, a and L so that a blue window, a
  green dress and the shadows stay; applied the way match_look applies its own, with the bt709 matrices named): cheeks L 45.5, a 21.0,
  b 24.6 against 46.1, 21.0, 24.7.
- ffmpeg decodes an untagged file with BT.601 whatever its size; players show untagged HD with BT.709. A frame pulled from a finished master
  with plain `ffmpeg -ss ... -frames:v 1 x.png` is therefore cooler and duller than the master is seen (C20_DUBAI_DE, an untagged 1080x1920
  libx264 master: face L -0.7, Lab b -1.2; table L -1.3, b -2.4; saturation -2). Pull every reference frame of existing footage with
  `-vf scale=in_color_matrix=bt709:in_range=tv,format=rgb24`, and measure the two sides of a comparison with the same decode. HappyWan clips
  come tagged bt709. A filter chain that passes through RGB (lut3d, an overlay) goes back to YUV with BT.601 and drops the tag unless told:
  `scale=out_color_matrix=bt709:out_range=tv` before `format=yuv420p`, and `-colorspace bt709 -color_primaries bt709 -color_trc bt709` on the
  output; a 480x854 file without the tag is shown with BT.601 by players that go by size. Check with ffprobe stream=color_space.
- A clip does not always open exactly on its opening frame: C20_DUBAI_DE batch 1 (five one-shot clips, each told 'the shot opens exactly on @image1'): two
  opened on it (scale 0.99 to 1.01), two sat 1 to 2 percent tighter, one 6 percent tighter and 10 percent higher (I3W1, opening frame an upscaled crop).
  A pixel-on-pixel fit on that clip darkened the face by 10 L. `match_look.py fit` therefore lays the reference over the first frame by its features
  first (ORB, shift and scale), prints the scale and shift it found and fits on the overlap. Read that line: it is also the measure of how far two
  clips of one setup differ in framing before they are cut near each other.
- `scripts/still_match.py`: the same for a generated still before it becomes an opening frame. Seedream stills made with a frame of the footage
  attached 'for the light and the colours' came back darker and greyer than the footage (skin 4 to 6 L lower, chroma 5 to 13 lower; C20_DUBAI_DE, three
  stills). `aligned <still> <reference> <out>` for a still that is an edit of the reference (the frame with a man made to stand, the camera tilted up):
  the reference is laid over it and the map is fitted on the half that still agrees. `regions <still> <reference> <out> skin=...:... wall=...:...`
  for a new angle: like areas in pairs (boxes in 480x854), matched from dark to light, one gentle colour matrix for all.
- still_match.py regions and a box on the wrong thing (C20_OMA_DE, 2026-12-29): the 'cabinet' box of the reference frame lay on the
  woman's hair, the fit pulled the whole still to red (hair a +6.7 -> +12.2, the cabinets from blue-grey to mauve), and the clip that
  opened on it was generated before the matched still was looked at: 0.40 USD at risk. Since then the script writes `<out>.boxes.jpg`
  (both pictures with their boxes) and prints WARN box when an area's a or b lies 6 or more from its partner's. LOOK at the boxes and at
  the matched still before it opens a clip. The clip was saved free: `match_look.py fit <clip> <the RIGHT still> <cube>` and `apply`
  lay its first frame on the still it should have opened on (hair back to L 24 a +6.8, cabinets a -1.2 b -2.9; the same at 6 s).
- `scripts/match_look.py fit <clip> <the frame it opened on> <out.cube>`, then `apply`: the model's own shift against its opening frame, undone
  with a 3D LUT fitted on the clip's first frame (free, seconds). C20_DUBAI_DE I3W3_t3: after it the wife's face, her dress, the sky and the table
  read within one unit of the body's frames on L, a, b and saturation (before: face saturation 49 against 53.5, table b 20.4 against 24.5).
  `stats` prints the same measures for any pictures or video seconds, with --regions for a shot's own areas. It moves colour, never a shape:
  another pose, a bigger expression or a wrong light direction is a new clip.
- A sentence the new take of a shot slurs and its earlier take spoke well (same guide, same voice): lay the earlier take's own sound of that
  sentence under the new mouth, in the raw sound, cut in the pause before it (0.1 s crossfade), shifted by the lag of the two speech envelopes
  (here -15 ms, correlation 0.89), then finish the clip from that raw. Judge the words on a transcription of the whole clip: a window of one
  short sentence flipped between 'Liegt ... Genen' and 'Legt ... Gehen' with the hint it was given, for the good take too.

## real_people.py: real bodies in the Blender set
- blender_set.py calls it when the setups file has "bodies"; keys are in its header. The body is Anny 0.6.2 (Apache 2.0, bodies CC0), fetched once from
  PyPI by hash into ~/.cache/td_people; it needs torch in the python that runs it. About 10 s for five bodies, Blender about 3 s a view with --quick.
  A full-size run of six setups takes over two minutes: start it in the background.
- Pose numbers are metres from the hips in the person's own frame: y negative = forward, x positive = their LEFT. In a car seat: "z" 0.56, "lean" 18 to 20,
  feet at y -0.66, z -0.19, hands in the lap at y -0.24, z 0.14; a head turns 70 degrees at most, "eyes" carry the rest to the partner (about 84).
- weight 1.0 with the "local" keys torso-scale-horiz-incr, torso-scale-depth-incr, hip-scale-horiz-incr at 0.6 to 0.9 reads as an overweight woman.
- Blender's own python has no numpy in the cloud: whatever runs inside Blender ("pieces" too) uses mathutils only.

## blender_set.py: children, and one hall for several locations
- The mannequins are adults (eyes at 1.58 m standing). A child of about ten stands with `"z": -0.33` in "positions": the
  body sinks into the floor, the eyes sit at 1.25 m, and every single is framed and checked at the child's own eye
  height (C20_MUSEUM_DE, 2026-12-30: four girls, MCU eyes at 30 percent on the first run).
- Several locations in one large room (a museum hall with four stops): write the room and the furniture once in a small
  builder in the ad's blocking folder (a file of that ad, not of this skill) that writes one `<Lxx>_setups.json` per location with its own
  positions, setups and light. Each file keeps its own id, and no object can stand differently in two of them.
- The people-side cameras decide the axes: put what the people look at (the cases) on the -y side and the room behind
  them on +y, so the automatic singles show faces with the hall behind; the few views from the other side (a wide from
  behind the class) get "cam" and "aim" by hand and a "line_ok".
- The prompts in tmp/<Lxx>_photoreal_prompts.json say 'photoreal wide photograph': for an animated ad write the wide's
  prompt by hand ("a finished wide frame of a stylised 3D animated feature film", animated.md 1 and 3).

## shot_spec.py: the camera height of an insert
- An insert takes "angle" too (2026-12-28): slightly_high = 'a little above it, looking down into it at about 35 degrees' (a plate, an open box, into a
  cup), slightly_low = 'low, just above the ground' (something set down on a floor); without it 'at table height', from where nobody sees into a box.

## shot_spec.py: the LIGHT line of a place that already exists on film
- `light.mood` (2026-12-28) puts the level in our own words in place of the three steps the ratio gives ('bright and soft, high key' up to 2.5:1,
  'contrasty and dramatic', 'low key with deep shadows'). Measure it on a frame of the footage the new shots must sit beside: the lead's face
  against the tabletop or wall beside her (Lab L), the two halves of the face against each other, the saturation of skin and dress. C20_DUBAI_DE:
  face L 37 against a tabletop of 37.5, halves 1.03 to 1.06:1, written as 'soft, even and dim: the faces are no brighter than the warm tabletop
  and keep the muted colours of the room'. The stage 2 line (2:1, 35 degrees: 'Rembrandt light ... bright and soft, high key') made the pilot look lit.
- It now warns when an evening place whose style names dusk, blue hour, night or candles is given 2.5:1 or less without a mood.
- Which frame of existing footage a new shot opens on: follow the shot frame by frame first (dress, face, sky and table: saturation and Lab a, b; white
  pixels in the caption band). The live video's shot 4 spent its first second in another state (dress saturation 66 falling to 56, a -5.4 rising to -0.5,
  the lead upright, then leaning forward); the caption-free frames of the settled part lay between two sentences (21.2 to 21.6 s) and in one gap at 23.6 s.
- A place whose two sides are lit differently (C20_DUBAI_DE: the window side in the cold dusk, the faces dim; the room side against a lit gold wall, the
  face 4 to 6 L brighter than on the window side and lit from the other side): give the setups file a second light, "lights": {"room": {source, side,
  angle, kelvin, ratio, mood, scope}}, and "light": "room" on every setup that looks at that side; "scope" ("the room side of this place") ends the line
  in place of 'this place'. shot_spec.py prints one LIGHT line per light with its setups, writes them to the .out.json as "lights" and "light_of", and
  preflight.py asks each clip for the line of the setups it uses. Measure each side on its own frame: one line for both sides either darkens the bright
  side or lifts the dim one.
- "say": {"HusbandUp": "Husband"} on a setup: the set knows a standing or moved person under a second name; the SETUP line then writes the
  character's one name, so the prompt never holds 'HusbandUp'.

## head_plan.py: what stands above each head
- `head_plan.py blocking/<Lxx>_setups.json` draws each framed person's planned head on the still or empty background of every
  setup (tmp/<Lxx>_heads.jpg); ref_crops.py and scene_check.py pre draw the same outlines on their sheets. LOOK before the
  order: a lit branch stood exactly above Emma's hair in three shots of C20_NEIGHBOUR_EN S35 and read as antlers, and the
  next clip's porch roof would have been a hat; moving the crop sideways was free (L588).
- It also measures the sides: WARN when a single's head (CU, MCU, MS) is planned beyond 5 or 95 percent of the width; ref_crops.py and
  scene_check.py pre say it too, before anything is paid. S37 was planned at 57 to 101 percent and came back with a third of her face
  outside. Free, but only half a remedy: cut on the action before the worst frames. The real one is a new take with her in the middle
  and the crop of the background shifted sideways (the porch only at the edge) [L627].

## ref_crops.py: every setup's background out of one or two wides
- Setups file: "masters": {"N": {"cam", "aim", "lens", "size", "hide"}}, one wide per direction the scene looks in; the best
  camera is one the scene has already (the widest setup, moved back). `blender_set.py blocking/<Lxx>_setups.json --quick
  --only <any setup>` renders their empty views, one Seedream edit each makes them photoreal (R10), then add "image" and
  run `ref_crops.py blocking/<Lxx>_setups.json` (8 s for 21 setups): locations/<Lxx>_set_<setup>.png, the JPG for the clip
  and tmp/<Lxx>_plates.jpg, every Blender view beside its crop.
- It fits edges, not the picture: when the photo has moved something (Seedream set the garden gate 2 m further right on
  C20_NEIGHBOUR_EN L04), the crop is where the set has it. So look at the sheet. "loose fit" comes mostly from close singles,
  where near and far things shift against each other: compare what is right behind the head, and place it by hand with
  "master" and "crop" on the setup when it is off (C20: 7 of 21 were placed by hand).
- A thing whose build matters is modelled with its real parts for the wide: with plain slabs for a step-ladder the photo
  gets an invented one, with side rails, treads and rear legs in the blockout it stood right on the first try.
- A still with people (a group photo) is its own order: the wide's crop as the place, each person's sheet, "exactly five
  people" and each one's place. The place then matches the shots around it (20.89 credits with 8 references).

## preflight.py and scene_check.py pre: how they read a prompt and the plan
- A character's first speaking clip has no voice sample, so its body carries no audio at all (R14, L640): preflight.py read
  such a body as silent and printed 'WARN lips ... this clip has no Audio 1' for every spoken row (C20_MUSEUM_DE S01,
  2026-12-30). Since then a body with "generate_audio": true and a quoted line after 'says' in the prompt counts as spoken.
  Check the .wan.json all the same before the price: parameters.audio true.
- Names: the CHARACTERS bullets carry the name in capitals ('- SARAH (@image1)'), every other line writes it as
  plan.json and shot_spec's SETUP lines do ('Sarah'): the hook and continuity checks compare that form, so rows written
  with SARAH gave 'the main character is not in the first two shots' (C20_DANCE_EN, 2026-12-28).
- Everything after the first word STORYBOARD counts as the storyboard: keep that word out of DIALOGUE and the blocks
  before it ('the lines quoted in the storyboard below' in lower case is fine), or PERFORMANCE is read as rows.
- plan.json "continuity" ranges ('from', 'until') must name clips that stand in locations[].clips: an id that is not
  there makes the state hold for every clip of the ad. Enter the clips not planned yet with id, first and last; the
  same list tells the ending check which clip is the last of its place.
- scene_check pre compares the states at a cut as whole strings: give the next clip's start the very strings of the
  clip before it, and write what the other camera sees into the prompt, not into the states.
- Speech from the prompt, no Audio 1 (L610): a house job with "sound": true and the voice samples as its "audio" passes
  kit_check.py and preflight; plan.json line_times are then planned times, written from the row plan.
- An ad that keeps its takes to the end (R14's last sentence): the quote of a line stands only in the kit's cue line ('[1.0–4.2s] Husband says “...”'),
  so preflight's delivery check on a hit line ('the prompt does not say how it is said') cannot see the delivery written in the row ('says his line
  flat and cold, through his teeth'). The WARN stays with that reason; the cue lines of comfy.py --dialogue are left as the kit wrote them
  (C20_DUBAI_DE, 2026-12-28). Where the row quotes the line as well, the delivery in the row counts (since 2026-12-29).
- WARN height (scene_check.py pre): the state says a person stands on the snow, the ground or the floor, but the set file still has them raised
  ("positions", "z"), or the other way round. The stills and close shots were framed on the set's place: correct the file, then look at every shot
  of that person again, the close ones first (L671; C20_NEIGHBOUR_EN 6:26, James at z 1.1 while every state had him on the snow).
- A line after a silent action in the same clip comes early or late by up to 2.8 s (models.md 2), so a prop that both a wide and a close shot show
  is better planned backwards from the frames the clips open on: write the close shot so that its state at each cut is the state of the wide's
  opening frame (C20_DUBAI_DE: the Wife lowers her glass while she waits, because the wide of the answer opens on a frame with her hands low).

## face_life.py: how much a face lives, against the footage beside it
- `scripts/face_life.py <label> <video> <start> <end> [box]` prints head travel (face heights a second), head turns, mouth opening, the movement of the
  mouth corners, brows and blinks. Run it on the pilot and on the footage it must sit beside (or an approved clip of the same shot size), while the
  person speaks and while she listens. C20_DUBAI_DE: the live video's people 0.61 to 0.94 travel and 0.043 to 0.062 corners; the batch the editor
  called 'too AI' 0.41 to 0.60 and 0.016 to 0.026, one face without a blink in 8 s. No colour, word or voice check sees this.
- Beside it, by hand until it is a script: fine detail on the face at delivery size (the face minus its 1.5 px blur, standard deviation), and the same
  measure on the foreground and the background: in a real close shot the face is the sharp layer. The live video's close shot read face 3.7 to 4.3,
  hair in front 0.4, guests behind 2.0; ours 2.9 to 3.4, 0.7, 2.9. A close shot opened on an upscaled crop of a wide frame had half the detail of
  the live video's close shots (Laplacian 31 to 54 against 61 to 105) and eyes without lights in them (contrast 12 to 18 against 28).

## same_setup.py: the place behind the people, shot beside shot
- `scripts/same_setup.py <clip>` (3 s; scene_check.py clip runs it, `<clip>=<raw.mp4>` for another take) puts the shots of a new clip in a yellow
  frame beside the earlier shots of the same SETUP; with a place, or with no name for all places (20 s for 143 shots), it lays out the whole cut
  SETUP by SETUP: tmp/<name>_setups_seen.png. It judges nothing, look at it from edge to edge before the editor sees the clip and before the final (L675).
- C20_NEIGHBOUR_EN (2026-12-29): S12r had half a street behind the stairs of the hall and reached the final. The sheets of the finished film then
  showed three more differences that single frames had hidden: one house's front door white, red and dark; the same end of the street behind both people of a
  conversation (S02 B and C: the camera had turned round, the background had not); a small tree on the kitchen counter in the last wide shot only.
- Colour does not find it: 60 parts of every shot compared with the other shots of the SETUP missed S12r clip by clip (a dark street and dark
  hair in the foreground are the same to it) and named two good shots.
- The replacement is a new silent shot in first-frame mode, 4 s, 0.20 USD: its first frame an unused frame of the same person in the next shot of that
  SETUP (serious, lips closed, over a second after the cut), so hall, light and clothes are right from the start (L625). Take the frames after the first blink, with the whole
  reaction in them; the double steps go out with skip_smooth.py first.

## people_check.py: a person in a shot who should not be there
- `scripts/people_check.py <clip>` runs by itself at the end of finish_wan.sh; `--edl <edl.json>` checks every shot of a cut
  made with intercut.py: run it, with flash_check.py, before the editor sees the cut (4 s a clip, 25 s for 28 shots).
- Until 2026-12-24 it read only rows written `SETUP C:`; rows written `SETUP C, @image2 as the place:` gave 0 shots and a false
  'PEOPLE CHECK OK'. Now 0 shots is a WARN: an OK is worth nothing before you see how many shots it counted. With no path it
  takes the raw take in use (plan.json, then progress.json "best", with its _smooth copy)
- It counts people with an open detector and compares them with "frames" of the shot's SETUP in blocking/. An over-the-shoulder
  shot and a mirror show one person more and are fine; look at tmp/<name>_people.png. On C20_GIFTTAG_EN it flagged 8 of
  42 clips: one real fault (L06d), six shoulders in the foreground, one mirror (2026-12-24).
- Free repair in the cut: lay the line over the listener's face (from the first frame after the cut) and show the speaker just before
  it in a clean shot in which she turns to the partner; a crop alone fails when the person stands close to her face.
- `--over <edl.json> [<film.mp4> [<second where the list starts>]]` (2026-12-29, L669) names every shot over which another shot's words run
  for 0.3 s or more while somebody stands at its edge with the head in the frame: `WARN cheek`, with tmp/<name>_over.png (the shot and
  its edge enlarged). intercut.py runs it on every render. On C20_GIFTTAG_EN it named 4 of 50 such shots: three real faults (her cheek
  still under her own words, 15 to 31 % of the width) and one with only hair and a shoulder, which may stay. Voice-overs ("takes") are left out.
  Free repairs, in this order: the speaker's own shot runs on (lips in time by themselves); the listener alone from another take; a crop
  of at most 115 % away from her. After a crop look at the enlarged edge again: a dark strip of 5 % was still cheek under the hair.

## intercut.py and finish_lines.py: a scene from one-speaker clips
- People's own sounds (L653): `"breath": [[13.92, 15.0]]` on a shot lays the sob, gasp, sigh or the breath before a line from HappyWan's own voice stem, at its
  clip's own time; a third number is its loudest 200 ms beside the words of the scene in LU (a sob that carries the shot -3 to -6, an audible breath -7 to -12,
  the breath before a line as HappyWan made it, about -14). `WARN person` names each one that nothing lays. For an older list, or a mix that must stay as it is:
  `scripts/breaths.py <edl.json>` lists them in seconds, `scripts/breaths.py <edl.json> --into <mix.wav> <voice.wav> <new mix.wav>` adds only them.
- The same check on a whole film (roughcut.py's list), after isolation or voice_restore.py: `scripts/breaths.py --film <edl.json> <starts.json>
  <name>_dia.wav` (14 s for 7 min; the raw clips' voice stems first, demucs --two-stems vocals). C20_NEIGHBOUR_EN v11, 2026-12-28: 4 places named,
  none a loss (a box set down, a car, an engine, the breath before a shout). Look at the face and at both spectrograms before you call a sound missing.
- `WARN pressed` (2026-12-29; intercut.py, `scripts/breaths.py <edl.json>`, and `scripts/breaths.py <clip>` for a finished clip that went into the film without a
  list, such as a pilot): a sound inside a line that the cleaned voice holds at least 8 dB lower than HappyWan made it. Look at the spectrum of the raw sound and at
  the picture. A word's end or the breath after a line: `voice_restore.py <clip> --raw a-b`; an object the picture shows (a zip): `--keep a-b@dB`, about as loud as the
  same object elsewhere in the film; a knock of the microphone stays out. 45 clips of C20_GIFTTAG_EN in 10 s: 8 places, 5 real.
- Giving such a sound back in a mix that is finished: add (new voice minus old voice), only inside those spans, at the gain MEASURED on that clip's own words in the
  mix. A mono voice laid in stereo is 3 dB lower; with 0 dB assumed the zip came out 5 dB too loud. Then compare the two mixes before the AAC encoder: they may
  differ only in the spans (after it, codec noise near -45 dB is everywhere).
- One effect out of a finished mix (the editor: "take that sound out", L670): `scripts/layer_out.py <edl.json> <second>` names the layers that sound there,
  then `scripts/layer_out.py <edl.json> <layer number> <scene mix.wav> <film mix.wav> <start s> <out.wav>` subtracts exactly what intercut.py laid, at the gain the film
  has it, and proves that no other sample moved (C20_GIFTTAG_EN v12: the boom at 1:12 out of 9 minutes, 69 dB down). It needs the mix from before the limiter: keep that .wav
  of every rough cut. FAIL means the film was made from another version of the scene mix. Take the layer out of the list too.
- A bed that hisses under a scene of a finished mix (R45) needs no new mix: `scripts/air_bed.py --swap <mix.wav> <old bed> <new bed> <from s> <to s> <out.wav>` finds
  the looped bed in the mix to the sample, takes it out and lays its air_bed.py version at the same loudness; everything else stays (2026-12-29, about 10 s).
- Whether music covers a sniff, sigh or gasp (L654) is read above 2.5 kHz, not on the whole level: Emma's sniff in the street's swell is 3.5 dB
  under the music as a whole and 22 to 36 dB over it up there, because soft piano and strings hold almost nothing in that range.
  Look at the face first: what lies on closed lips or far away in a wide shot stays out. What lies under another person's words is laid too: move that shot by
  some frames in the list (the shot before it longer, the one after it later on the same clock) until the sound falls into the pause (L653, C20_GIFTTAG_EN 3:32).
- The end of a voice range is set by its sound, not by the transcript: `WARN word cut` (intercut.py; `scripts/breaths.py <edl.json>` on any list) names a range
  that stops or starts inside a word and the second to put there. A weak last consonant gets its own range in "voices", split in the silence before it, with "db"
  (C20_GIFTTAG_EN 'Call me in 8 weeks': the ks +9 dB; about 8 to 14 dB under the vowel reads as finished).
- `own tail` (2026-12-28): HappyWan cuts its sound up to 0.1 s after its picture, so a shot that starts on the clip's own cut still sounds of the row
  before for some frames (the clock's rattle 80 ms into the plate shot, +8 dB). intercut.py finds that tail, leaves it out and prints it; nothing to set.
- `WARN voice track` with about 0.1 to 0.2 s right before a word that begins with s, f or h: Whisper starts the word at its vowel, so the caption comes
  late. Start the row at the sound's own onset (C20_GIFTTAG_EN 'Starving yourself': 0.21 s earlier).
- `--sound <old finished file>` (2026-12-28): when only sounds or levels changed, the picture and burned captions of the old file are taken over bit for bit
  and only the sound is built again (C20_GIFTTAG_EN opening, 178 s: 1 minute in place of 4). It stops when a shot or a caption differs.
- A dry voice-over take (narrator, a faceless thought) goes into the list's "takes": {"VO19": {"file": "takes/vo/…wav", "ass": "tmp/VO19_tv.ass"}}
  and is then laid like a clip's voice in "voices", with its captions (C20_GIFTTAG_EN opening, 2026-12-28).
- Colour tags: intercut.py, skip_smooth.py and steady_shots.py write BT.709 tags since 2026-12-28. Before, their files were untagged: the numbers were
  right, but a player shows an untagged 480p file with the BT.601 matrix, so shots of one ad changed colour from part to part. To repair an older
  file without touching the picture: `-vf setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709` in the next encode.
- A film joined with -c copy can come out without its colour tags (C20_NEIGHBOUR_EN v12). Read them on every final (ffprobe
  -show_entries stream=color_range,color_space,color_transfer,color_primaries) and write them without an encode, in two steps:
  `ffmpeg -i in.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 tagged.mp4`,
  then `ffmpeg -i tagged.mp4 -c copy -movflags +faststart+write_colr final/<name>.mp4`; the md5 of the decoded picture stays the same.
- A cut from clips that did not go through finish_wan.sh (an ad without ElevenLabs, L610; a rough cut): give intercut.py
  "pics" (the raw takes), "voice_files" (tmp/local/<clip>_voice.wav from local_voice.py) and "captions": false; it looks for
  the stems in tmp/stems/htdemucs/<clip>_src, so link them once: `ln -sfn local/demucs tmp/stems`; every clip needs its
  "take" in plan.json locations[].clips, and a clip made with its sound off "silent": true (C20_DANCE_EN, 2026-12-28).
  Such clips never pass scene_check.py clip, so run its parts by hand on every clip before the cut: people_check.py,
  face_height.py and float_check.py, and `float_check.py --edl <edl.json>` on the cut itself; on C20_DANCE_EN the
  camera was not measured and the editor saw it move in the finished intro. The voice checks of finish_wan.sh are skipped
  too: `voice_score.py --files <clip>=<voice file> ...` and `voice_tone.py <Speaker>_<clip>=<voice file>:<from>:<to> ...`
  on every finished voice before the cut is shown (on the same ad a hall scene went out unmeasured and the editor asked
  why some voices were muffled: one clip at PQ 6.2, one line MUFFLED; L676). local_voice.py only cleans: it cannot bring
  back highs the model did not make, and matched to a dark 2 to 3 s sample it took 3 to 4 dB more off one clip at 2.5
  and 5 kHz. `voice_restore.py <clips>` reads the same takes from plan.json, needs no ElevenLabs either, and gave PQ 7.4
  to 8.2 against 6.2 to 7.9; with no guide take it prints 'no guide found' and leaves the tone as made, so a short quiet
  line can stay dark: measure its vowels against the speaker's other lines (voice_balance.py) and lift that span with
  one shelf when they lie 5 dB or more apart (`treble=g=5:f=3000:t=s:enable='between(t,a,b)'`).
  intercut.py still needs each clip's Demucs stems (tmp/stems/htdemucs/<clip>_src) for the clip's own sound: a clip that only went
  through voice_restore.py stops it with 'float - NoneType' in lufs(); run local_voice.py on it once for the stems. A caption step
  that hears a whole track can miss one short unstressed word that the clip alone has ('some' in 'leave some cake'): hear the
  track a second time with the caption rows as the prompt before calling the word missing.
- Coverage: each clip holds ONE speaker's lines in the order of the scene, the partner silent or out of frame, plus a few
  seconds of listening; the scene is then cut from these clips. Second speakers inside a clip start 2 to 2.5 s late and
  the shot waits for them; with one speaker per clip the edit decides the rhythm. C20_GIFTTAG_EN dinner and hallway
  (2026-12-24): five new clips, all first takes, with six kept shots gave 28 shots in 70 s, mean 2.5 s (the version cut
  from two-speaker clips: 85 s).
- `scripts/finish_lines.py <clip> <raw> [<dialogue plan>]` finishes a clip that holds only some lines, or parts of lines
  (tmp/dlg/<clip>_plan.json "lines": speaker, start, end, file, text, and "caption" when the caption is written
  differently, 26 for Twenty-six). It lends finish_wan.sh temporary line numbers from 901 and puts lines.json and
  plan.json back as they were, also when the run is stopped. Several clips can run side by side: start them in the
  background without a time limit (three at once took 2 to 3 minutes; a limit of 115 s cut all three off in the last checks).
- `scripts/intercut.py <edl.json> <out.mp4>` cuts the scene from the ad folder: picture from raw/<clip>_clean.mp4, voice
  from clips/<clip>.mp4 (L-cuts and J-cuts by giving "voice" its own seconds), the clip's own sounds with their hum
  turned down (it differs by up to 28 dB between takes and jumps at every cut), one bed under everything, layers for
  sounds and music with their own level curve, captions moved to the scene's clock and ended at the cut when the voice
  has ended. A 70 s scene renders in about 25 s. The EDL is kept in the ad folder (edl_<scene>_v<n>.json).
  A sentence that runs on over a cutaway and back into its own clip: give the first shot one "voice" range to the end of
  the sentence and start the next shot's range there. A caption row is shown with the range that holds more than half of
  it, so a range that ends where the clip comes back shows the row only from there (C20_DUBAI_DE: 1.4 s after its words).
- Words that run on under pictures: `"voices": [{"clip", "in", "out", "at"}]` lays them at a second of the scene, the shots get
  `"voice": null`. WARN lips names each shot whose mouth is more than a frame off its own words, with the right "in".
- WARN cut names a shot that runs past a hard cut of its own clip (the clip's next shot flashes up for some frames; a hold
  added after a line does this easily). End the shot before that second.
- The light of one clip: `"grades": {"L07j": "<ffmpeg filter>"}` beside "shots" (or "grade" on one shot) grades the whole picture
  of that clip. Measure light, dark parts, bright parts, red and yellow on the skin of both clips first; a curve that lifts the
  dark parts came nearer than gamma alone. It cannot change a shape: a fuller neck stays (R27: regenerate).
- Captions and faces: `"cap_auto": true` puts every shot's captions under the chin and inside the 1:1 zone by itself; without
  it a WARN caption names the shot and the height. A mouth that stays covered at the bottom of the zone is a framing fault:
  lift the face (zoom and a minus dy). An approved cut had a caption on the listener's chin that nobody had seen
  (C20_GIFTTAG_EN dinner v6, 0:31).
- A free rhythm preview before a long scene is paid for: the finished voices (or the guide takes) at their scene seconds, every
  approved shot that stays, and for each shot still to be made a labelled still (`"pic"`: a frame of the same person in the
  same look, or the original's frame in grey). It gives the length, the order of the faces and the seconds each new clip
  must hold, so the price is exact. C20_GIFTTAG_EN kitchen (2026-12-24): 60 shots, 156 s, of them 97 s new, ordered as
  113 s of clips; the nine clips of the first version were 188 s. Keep the preview's builder in the ad folder: the final cut uses the same clock.
- Before a kept clip is given up for a wrong object or an old look at its edge, try a crop of 1.5 and look at it frame by frame:
  two kitchen clips with a look-alike pouch kept five shots so (12 s, C20_GIFTTAG_EN L07c and L07h). The crop only cuts away;
  nothing is painted (R27).
- Before it goes out: repeat_check.py (with `--lists`, below) and flash_check.py on the file, lone_sounds.py on tmp/<name>_voice.wav (it reads only a
  wav), Whisper on the whole scene, and the captions on a sheet with the 1:1 lines drawn in.
- WARN voice track (since 2026-12-24) names sound in the voice track where no caption speaks. The voice isolation keeps steps,
  thuds and breaths where nobody speaks, and the voice chain's compressor lifts them to the level of speech: the steps of
  James coming off the ladder were 20 dB under his line in the raw take and 3 dB under it in the finished clip
  (C20_NEIGHBOUR_EN S32j), a laugh came from -13 to -4 dB. Give that shot "voice": null or a range that starts at the word:
  its own sound has the steps at their right level. Lower a laugh with the range's fourth number (-5).
- WARN caption "comes up x s before its words": the row starts at Whisper's stretched first word. Read the real start with
  speech_look.py, correct tmp/<clip>_tv.ass, burn it with subs_tv.py <clip> --burn and cut again.
- A sentence that goes on under an insert without the speaker's face (S37: "It came with three free gifts." over the gift box):
  layers carry no captions, so put the take into the clip's own voice file at its time (after voice_restore.py, 130 ms fade, L624)
  and add its row to tmp/<clip>_tv.ass by hand; intercut.py then takes both, sound and caption, with the shot.
- A beep, a bell or a shutter in "layers" lies at least 24 dB under the bed's voice level while somebody speaks: at -10 dB a timer
  beep took the word "Ten" (same scene, 0:46).
- A shot starts just before its voice: when the speaker's turn is written early the model holds the mouth a little open
  until the word comes. When a voice sits 60 to 80 ms after the lips on a short line, move that voice range, not the
  picture (third number of the range).

## Pace pass: pace_scan.py and pace_cutcheck.py
- Where speech is: the recogniser's words on the un-subtitled file stretched to the end of their loud run, plus the
  subtitle rows (logs/<clip>_subs.log). A cut takes only frames outside that and 18 dB under speech [L204, L242]
- An energy-only pause finder finds almost nothing: generated sound fills pauses. Cut at a shot change in the pause, the
  one that removes most; keep 0.2 s after a line and before the next, 1.2 to 2 s after a hit [L242]
- After the build run pace_cutcheck.py <clips> (level curve and words in every cut-out part) and qa_gate on each paced
  clip; give back a cut that leaves a shot piece under 12 frames with words [L204]
- Skip cuts under 0.5 s and never cut inside a pour or another continuous action [L204]
- On a finished rough cut work on its edit list, not on the clips: `pace_edl.py scan <edl.json> <cut.mp4>` (every pause from
  the clean voices, the shot changes in it and what sounds in it), decide pause by pause from its frames, write trims.json,
  `apply`, roughcut.py, `check` (kept frames identical, word ends at the new joins, a sheet of all joins). C20_NEIGHBOUR_EN
  v9 > v10: 41 pauses, 40.6 s, median shot 3.3 > 3.0 s, no word lost. Read every LOOK line of `apply`: a pause without words
  still holds acting (a bitter laugh, a door, a step, a hand on the worktop); 6 of the first 41 trims ran into one [L206]
- A recogniser that heard a word once in a file writes it again later from context: check a removed word on a short
  piece of its own, and on the spectrogram of the finished film

## Room tone and footsteps: el_sfx.py sounds
- Since 2026-12-30 a place's bed and its foley come from the clips' own sound (the Demucs no_vocals recipes below); an
  el_sfx.py sound is ordered only when the editor has agreed to ElevenLabs for that item (L701). The el_sfx.py notes
  below hold for those cases and for the beds older ads already have.
- A rough cut of an ad on the chain "raw": the edit list gives each entry its "loc" and leaves "rooms" empty; assemble_sync.py
  then lays no room (since 2026-12-30) and the clips' own rooms meet at the cuts. Read the floor of every shot in the cut (the
  20th percentile of its 100 ms levels) and name each step to the editor: C20_JACKET_EN intro 1, nine shots from six clips: seven
  joins within 3 dB, one of +6 dB where a clip without speech (gain by the ad's middle) follows a spoken one.
- A room step at a cut on the chain "raw", evened free: mix the untreated steady loop of bed_from_clips.py (tmp/<name>_steady.wav) under
  the quiet clips only, at the level that lifts their floor to that of the clips beside them (power difference of the two floors), and
  send the cut both ways, raw and evened. C20_JACKET_EN intro 3: two spoken clips had come with a floor 5 to 7 dB lower than the rest;
  steps of up to 11 dB fell to 3 dB or less. Lifting one of the two alone only moved the step to the next cut.
- skip_smooth.py writes no `_smooth.mp4` when it finds nothing to smooth ('left alone'): take the raw clip then, and after a second take
  compare clips/<clip>.mp4 with the first one (cmp) before the cut is built. finish_lines.py given a file that is not there leaves the
  old clip in place and prints only 'No such file' (C20_JACKET_EN S30: the cut nearly went out with the faulty first take).
- Do not start finish_lines.py while skip_smooth.py is still writing its <raw>_smooth.mp4: the file exists before it is whole ('moov atom
  not found'); wait for the line "-> raw/..._smooth.mp4".
- finish_lines.py on a clip whose speech comes from the prompt: the parts of tmp/dlg/<clip>_plan.json carry speaker, start, end
  and text, no "file"; without takes and without Audio 1 it runs since 2026-12-30 (before: 'no Audio 1').
- A clip without speech in plan.json: "coverage": true and no "line_times" (first and last 0 alone stop preflight.py with
  KeyError '0').
- An ad on the voice chain "raw" (process.md 7; raw_sound.py) lays no bed and no own-sound layer: skip the notes of this
  section for it until a join between two clips jumps. raw_sound.py gives a clip one gain, read on its loud blocks and held
  by its highest peak, with no limiter: the first version took the usual loudness reading (-30 LUFS for a clip whose one
  line stood at -22), gave +14 dB and a limiter pressed 9 dB off the words (C20_JACKET_EN S01, 2026-12-30).
- `bed_from_clips.py <out.wav> <clip_id or sound file> ...` builds that bed in one step (free, a few seconds): the quarter
  seconds of each clip's no_vocals stem that hold no event and no word, set to one level, shuffled into a loop of 30 s and
  passed through air_bed.py's low-pass, because the steady sound of a HappyWan clip is the place's air and the model's hiss
  together. It prints the "under" to start with; finish_wan.sh's hiss line on the first review copy decides. C20_JACKET_EN
  S01 (2026-12-30, an airport hall, 13 s with one short line): 10 pieces, 2.5 s of material; the untreated loop at 22 under
  read -37 dB at 1 to 4 kHz beside the speech (WARN hiss bed), the low-passed one at 30 under -54. A bed from one clip is
  thin: build it again with every new clip of the place. Its far voices are not in it: Demucs puts a murmur into the voice
  stem and the restoration drops it, which keeps the voice clean (L665); the life of the place comes from the own sounds.
- Clips of 5 to 7 s with a line each give it nothing (C20_DADBOD_EN S01a and S01b, a lake, 2026-12-30: '0 quarter seconds
  of steady sound', also on the wordless stretches cut out as files of 1.1 and 1.7 s, whose raw sound lay at -44 to -49
  dBFS). Until a clip of the place has a silent tail of 3 s or more, a provisional bed is those wordless stretches of
  tmp/iso/<clip>_src.wav joined with 0.25 s crossfades and passed through `air_bed.py <in> <out> 450 800 1400 2600`; at
  29 under it read -50 dB at 1 to 4 kHz beside the speech and no dead air. Name it provisional in plan.json "sound" and
  build the real one from the place's last clip.
- own_sound.py on a clip with one short line in a long silence: the raw voice stem also holds what is no word (the murmur
  of the place, breaths), all of it passes the loudness gate and the stem reads lower than its words, so the own sound was
  laid too loud (C20_JACKET_EN S01: the stem -28.6 LUFS but -24.5 dBFS in the words; +13.1 dB instead of +9.4, a suitcase
  rolling past 11 dB under her line instead of 15). Since 2026-12-30 the script reads the gain in the words alone when the
  two figures lie more than 3 dB apart, and says so in a line with "levelled on the words".
- LOST and WARN pressed in such a clip (voice_restore.py, breaths.py; C20_JACKET_EN S01: nine stretches): seven were the
  hall's far voices, steady at -38 to -42 dBFS in the voice stem with no movement of her mouth; two were hers, a small gasp
  and a sigh, and the restored voice still carried both. Before a --keep or --raw read the stretch in
  tmp/iso/<clip>_restored.wav and on mouth_sheet.py: a sound that stands there 9 to 15 dB under the line with her mouth
  open is not lost. A --keep on top lays it twice: at @0 it came out 5 dB under the line, where the raw clip has it 12 under.
- Describe a room tone by what is heard at a normal level, never by how quiet it is: 'very quiet, a faint distant
  murmur ... calm steady ambience' came back at -67.6 LUFS, under the level that can be laid (22 s, 880 credits by the
  price list, C20_OMA_DE hallway, 2026-12-24). Measure every new bed with ebur128 before it goes into plan.json "sound"
- High-pass an ElevenLabs room tone (el_sfx.py) at 80 Hz, 4 poles, before levelling it: a 'quiet kitchen' held 72
  percent of its energy under 40 Hz, which set its level and cost 0.4 dB of peak headroom [L460]
- Set it 25 LU (quiet room) to 22 LU (street, cafe) under the voice track, loop it with 1.5 s crossfades, lay it clean
  as a mix_bed.py sting at 0 dB (never ducked), only under the place's own shots [L460]
- A bed under -60 LUFS after that high-pass cannot be levelled: loudnorm gates out everything under -70 LUFS and leaves
  it silent. finish_wan.sh warns and high-passes the bed of its review copy. Until a new bed with audible room sound
  exists, lay the clip's own background under the finished voice: `python3 -m demucs --two-stems vocals -n htdemucs`
  on tmp/iso/<clip>_src.wav, its no_vocals.wav high-passed at 60 Hz, about +2 dB (C20 S20: dead air 53 -> 1 percent,
  the scoop and stir sounds on their frames) [L526]
- A steady bed for a quiet room from the clips themselves: cut the clip with the most room sound (Demucs no_vocals,
  high-passed at 60 Hz) into quarter seconds, keep those between its 10th and 50th percentile level with quiet
  neighbours, level each to the same rms, loop them in random order with 60 ms crossfades to about 30 s at -54 dBFS rms,
  then set it as plan.json "sound" bed (C20 L03: sfx/L03_room_from_clips.wav from S20, a review sequence of seven clips
  at 0 percent dead air) [L526]
- `room_from_clips.py <out.wav> <the place's clip ids> --air` is that recipe for a whole place, over all its clips, with air_bed.py
  (three poles) after it. C20_OMA_DE rough cut v4 (2026-12-30): ten places from their own clips in place of four ordered beds, at "db"
  -35 to -44 in the edit list: no entry over the hiss limit (rooms at 1 to 4 kHz median -58 dB to the speech), 0 to 8 percent of a
  place's pauses empty, rooms and effects 31 to 40 dB under the speech. No bed held a word (a recogniser on each). What the ordered
  party bed carried, guests behind a wall, is not in a bed made of the quiet quarter seconds: of the party only what the model put
  into the clips is heard, so say that to the editor. To try room levels without assembling the picture again, the assembler's room
  loop can be run alone on the dialogue stem (same levels; the loop's phase differs after a split entry); the cut that goes out is
  assembled by roughcut.py with the final levels.
- voice_restore.py after a line, in a shot where the person walks off: the restoration read her steps as a phrase, lifted them
  14 dB and gave them a voice-like sound (C20_OMA_DE S47: voice_swap.py printed BACK 6.16-6.85 (-67>-3); in the raw those
  seconds were unvoiced, 29 dB under the line; a recogniser read a whole sentence into the restored version). Every BACK
  outside the lines is read against the raw: unvoiced and quiet there means steps or cloth, so --mute the span and let
  own_sound.py bring the steps. A LOST sound of the person (a sigh at the end) comes back with --keep a-b@0 (L653).
- own_sound.py and a voice that 'echoes' (editor, C20_OMA_DE S41, 2026-12-28: 'ne zveni naravno in odmeva'): the model had put the
  speaker into the room (a far speaker in a wide and a two-shot); Demucs kept the dry words as vocals and left the room in
  no_vocals, and that stem went back under the clean voice 29 dB under the words, rising 39 dB with them (the ad's 39 other
  clips: 47 to 72 dB under). No check of words, pitch or lips sees it, and voice_score.py reads the voice file, not the mix.
  own_sound.py now measures it and lays such a stem only between the words (WARN own). When the editor names an echo, read
  that figure first, then the voice chain: tmp/<clip>_own.wav against tmp/<clip>_close.wav in the words.
- finish_wan.sh now ends with own_sound.py: the review copy gets the clip's own sound back under the voice and the bed
  (the Demucs no_vocals stem of tmp/iso/<clip>_src.wav, levelled to the raw clip's balance to the voice + 2 dB; a silent
  clip its raw sound +2 dB), because the isolation keeps only the words (editor 2026-12-22, C20_GIFTTAG_EN dinner and
  corridor: 'kaj si zakril vse ostale glasove prostorov in pustil samo glas?'). Integrated LUFS fell by up to 2 LU with
  the steps and chairs in (the gate lets the louder non-speech blocks in): judge the seconds with speech, which stay
- At a cut to another place it goes out over 0.5 s and comes back with the shot that returns. mix_bed.py's 'n dB under
  the voice' line then counts all layers: read the music alone from a run without them [L460]
- Footsteps on a ladder or stairs are timed from the picture: track the vertical centre of the clothing (colour mask, 24
  fps); a step lands where a downward burst stops [L417]
- Cut single hits from one ElevenLabs sound of separate steps (peaks of 10 ms levels), each peak on its landing, a slip
  and landing as its own sound, at the foreground level of process.md 7 (Levels) [L417]

## Music fitted to the picture: music_fit.py (free, after the order)
- `music_fit.py beats <track> --at <start>` prints every beat with its chord and level; read off the phrase (the chords
  that come back) and the beats of the bloom, the strongest chord and the closing chord. `music_fit.py cut <fit.json>
  <out.wav>` keeps whole phrases, joins them 12 ms before the next chord's attack and stretches by at most 2 percent.
  C20_NEIGHBOUR_EN act 2 (2026-12-28): the order had the last chord 5.7 s too early and its repeat inside the model's own
  fade; three joins and 1.8 percent put four chords on the title, the reveal, the kiss and the end within 0.02 s [L655].
- Cut only where the chord before the join is the same on both sides, or on a plain cadence under a line. Then compare
  each join with the same chord change that was not cut: level in 0.1 s steps and a spectrogram.
- The times for the sheet come from the voice, not from the recogniser's words: energy inside the caption rows
  (mix_film_music_example.py prep). After a pause a word starts 0.1 to 0.7 s too early there, once 3.2 s ("What?").
- The layers of a cut (ASM_STEMS) are written before the assembler's last step (one gain, limiter, 3 ms late): rebuild the
  cut's own sound with that step and compare it with the film before anything is mixed on it (the same prep) [L657].

## Music and stings: mix_bed.py and mix_cut.py
- mix_bed.py <clip> <music> <out> sting=<file>@<start>:<gain>[:<fade out at>] holds the music under the voice frame by
  frame and prints it per second; its defaults (--under 21 --gap -4) kept a quiet line's worst second 15 dB clear [L326]
- --under 15 left a breathy line only 10 to 12 dB over the music, and a plain sidechain left 'Get out.' 2 dB under it.
  Put a riser's peak in a pause; fade an impact's tail before the next line [L326]
- --under counts from the voice's local peak, so the music sits about 3 dB closer under 200 ms of speech, and much
  closer under a quiet or whispered word beside loud ones: C20 with --under 18 had a median 15.7 dB and 43 % of the speech
  windows under 15 dB (the start text's AICC rule asks 15 at least), a whisper 11 dB. --local (default 19 since then)
  also holds the music under the voice's own 200 ms level: --under 24 --local 19 gave a median 23.4 dB, 4.9 % under
  15 dB, the whisper 17.9 dB, the music in the pauses only 2 dB lower (C20 v21, editor: 'Spusti glasbo'). Measure from
  <out>.bed.wav against the voice: the encoded mix minus the voice reads about 3 dB low (AAC residue)
- Set a clip mix's loudness with one fixed gain measured on the whole mix (ebur128, volume, limiter), never one-pass
  loudnorm: it lifts every voiceless stretch to the lines' level. mix_bed.py does it [L418]
- mix_bed.py's limiter sits at -1.8 dB so the AAC peak stays under -1.5 dB; then read the level per half second against
  process.md 7 (Levels) [L418]
- How an ElevenLabs Music track ends, and the film's last word (C20_OMA_DE, 2026-12-30, two acts of 267 and 425 s from composition
  plans): the last chunk asked for 'resolves on a final held ... chord' and got it, held for 10 s, but the track decays over its
  last 5 s and is silent at the plan's length, so with the last word 1.9 s before the film's end the chord was gone under the last
  line (the music layer read -62 LUFS after the last word, and no cue can lift silence). Free repair: lay 5.5 s of the held chord
  once more before the decay (0.4 s equal-power joins, the same harmony by its notes: C, G, E for 10 s), so the decay begins at the
  last word and fades with the picture (-29 LUFS after the last word). Or plan the last chunk 5 s longer than the film. An act
  that ends on 'an open chord, waiting' with 'fade-out' in its negative styles decayed over its last 15 s all the same. The key:
  act 1 came in D major as asked, act 2 in C major where G major was asked (read by its notes, not by a key estimate alone:
  C, G, E and F strong, F sharp weak); the change still falls on the turn. mix_film_music_example.py's gap list does not hold the
  stretch after the last word: give it its own cue.
- Music under a whole cut: mix_cut.py with --key, the same edit list assembled with no spots and silent rooms; without
  it the music ducks under doors, steps, rain and the quiet gasps of a reveal [L373]
- A silent beat the music should carry (no line, only breaths or murmurs): give it its own section in music_cues.json
  with a negative 'under' and a positive 'gap' [L373]
- mix_bed.py, mix_cut.py and most loaders here read audio with -ac 1, so their mixes are mono, while the benchmark's
  music and rooms are wide (process.md 7, Levels, Stereo). For a stereo mix lay the voice as dual mono and the music and
  room tones in their own stereo (C20_GIFTTAG_EN kitchen-to-mirror v2 measured an L/R correlation of 1.00 for every
  layer, the benchmark's rest 0.17)
- Taking one sting out while the rest of the sound stays exactly as approved (C20 v33: the swell after 'Was?'):
  1. Run mix_bed.py again without that sting, the picture copied as before.
  2. Write the final file with PyAV: every video and audio packet from the approved file, and only the audio packets
     around the sting from the new mix, each with its own pts. The first audio packet has pts -1024 (encoder priming),
     so going through ADTS loses it and the sound plays 23 ms late.
  3. Check the packets, not the decoded samples. The native AAC encoder's noise substitution (PNS) draws random noise
     in the decoder, so after any changed packet the samples differ in the 5-22 kHz noise bands, 32 dB under the
     sound and 2 percent of the time, even where every packet is identical.

## ref_breakdown.py (team): the shots of a reference
- Its default scene threshold (0.28) misses soft cuts and the cuts hidden inside dips and light flashes: on a 418 s
  reference it found 89 of 104 shots, and two plain hard cuts scored 0.27 and 0.28. Before an opening is rebuilt shot
  by shot, check every cut of it on frames 0.1 s apart and correct the list by hand in ref/details.md; shots.json
  stays as the team's script wrote it (C20_OMA_DE, 2026-12-22)

## Measuring a reference's sound (or our own mix)
- Stems: `python3 -I -m demucs -n htdemucs -o <dir> <wav>` (about 2 min for 3 min of audio on 4 cores); the rest is
  drums + bass + other, so every number from it is music, effects and rooms together.
- Momentary loudness every 0.1 s: ffmpeg `ebur128=framelog=info` (framelog=verbose prints nothing at the default log
  level). Compare the rest with the vocal stem where a line sounds, and in every wordless gap with its level before.
- Instruments and mood: CLAP zero-shot (laion/larger_clap_music_and_speech; `pip install transformers`, the model comes
  from huggingface.co) with instrument and mood texts over 10 s windows per section. AST AudioSet tags
  (MIT/ast-finetuned-audioset-10-10-0.4593) name effects (footsteps, door, knock) but say little more than 'Music' for a
  score.
- `scripts/sound_tags.py <audio or video> [<from s> <to s>] [--win 3] [--hop 1]` prints what is in a sound second by
  second with that AST tagger (music, speech, laughter, a crowd, near silence) and the share of each at the end: the
  ear of a session that cannot listen. Run it before a file is called music, a laugh or a room tone, and on the cut's
  own stems (intercut.py: tmp/<cut>_fx.wav, _music.wav) for every sound the brief names. Found with it on
  C20_DANCE_EN (2026-12-28): a stretch noted as 'crowd laughter' from its level was the band; the team library's
  rest_laugh.mp3 reads as a snicker of a few people at -50 dB (a hall's laugh it is not, even three times staggered)
  and rest_room.mp3 as a murmur of speech; a clip whose note said 'the hall laughs' held no laugh at all.
- A finished HappyWan ad's own hall music measured from its stems (C20_DANCE_EN, the model's sound, nothing laid):
  17 dB under the voice while someone speaks, and up to the voice's level in the wordless gaps (median 3 dB under).
- Music that the mix ducked can be evened out again for a new intro (gain per 0.6 s window, at most +24 dB), with
  two cautions: cap the gain by the local peak (a soft clip turned a floor stomp into a square step, 14 dB of energy
  above 6 kHz in a pause), and lay it so that the wordless gaps of the new cut play stretches the finished ad itself
  plays loud, the lifted stretches under speech at the level they had (scripts/examples/intro_sound_example.py).
- Key: chroma_cqt of the harmonic part per 5 s against the Krumhansl profiles; one key over a whole act means one cue.
  Harmony changes: cosine distance of the chroma 2 s before and after each moment.

## Before a final goes out: voice_source.py, accent_check.py, accent_vowel.py, voice_even.py, room_gaps.py
- `scripts/voice_source.py` (half a minute, free; for an ad made with ElevenLabs takes in which a speaker was recast) names the recording behind every line file, every guide and every phone line, and with
  `--also Sarah=<voices layer>@<from>-<to>` behind the voice-over. Both series of takes say the same words, so transcript, captions, levels and PQ pass with a dropped voice too: C20_NEIGHBOUR_EN carried
  the first Sarah in its voice-over (8:20 to the end) and the first James in one phone line (6:44) up to version 21, until the editor asked where the voice-over came from (2026-12-30). Both had been cut
  again days after the recast out of takes/<scene>_iso.mp3. On the ad as it stood that morning the script names these two and no other, on the repaired one none. Run it right after a recast, after every
  re-cut or restore of a line, and before the final; 'unclear' is a line whose end we made ourselves, or one HappyWan spoke (then its guide counts).
- cc_comfy.py runs a batch one job after the other (30 s of HappyWan took 802 s, the next one waited). Clips that do not need each other's
  result go out side by side: one batch file per clip, one `run` per batch in the same command, started 12 s apart, then `wait`; five clips
  (75 s) were all back in one wait and every row of costs.csv was right (C20_DESSERT_EN, 2026-12-31). One yes still covers exactly the listed jobs.
- shot_spec.py, a setup with "arrangement": "depth": the first name in "frames" is written as the one nearer the camera, whatever "positions" say.
  L04 SETUP A read 'Sarah nearer the camera' with James 2 m closer: put the nearer person first and read the SETUP line against the plan.
- accent_check.py on a voice HappyWan made from words alone (no guide take, no sample; C20_DESSERT_EN, 2026-12-30): one woman read england 1.00 on
  every line, the other wavered sentence by sentence (england 0.97, us 1.00, australia 0.86; a 10 s test of one line: england 0.82 on its first
  sentence, us 0.99 on its second, 'african' 0.98 on the whole). accent_vowel.py on the same stretches read British throughout: F3 at 2450 to 2790 Hz
  in 'your', 'burned' and 'stored' (no r before a consonant), 'After' with F1/F2 near 850/1200 (the long open ah). So a WARN on such a voice is not
  yet 'sounds American': print the meter's three highest classes (its 16 are us, england, australia, indian, canada, bermuda, scotland, african,
  ireland, newzealand, wales, malaysia, philippines, singapore, hongkong, southatlantic), read the r-words and one a-word with accent_vowel.py, and
  give the editor both findings and the clip to hear. A voice whose classes wander is at least less plainly British than one that reads england 1.00.
  The outcome: the final of that ad went in with 17 of its stretches read American (0.61 to 1.00) on the raw voice layer, most r-words with F3 above 2300 Hz,
  and was approved without a change (2026-12-31). One film, so still show the editor the places; the WARN alone is no reason to record again.
- `scripts/accent_check.py <file>[@from-to,...]` (English only, 1 to 8 s a stretch, a whole film in 6 minutes in the background, 1.26 GB on the first run) reads the American and the British share of a
  voice. HappyWan copies the accent of Audio 1; a British voice sample beside it does not correct it: C20_GIFTTAG_EN's 'And?', 'Because they sell out fast ...' and
  'How many?' read 0.97 to 1.00 American in the take, the raw clip and the finished voice, the two longer lines of the same clip and voice 0.90 to 0.95 British.
  The take had been checked for words, pitch and squeaks, never for its accent. Under 1.2 s one reading is chance (6 of 22 British pieces of 0.8 s read American): believe it only when
  take, raw clip and finished voice agree. By eye on a wide-band spectrogram: the vowel of 'fast' has its two lowest bands near 800 and 1400 Hz in a southern British mouth, near 1000 to 1200 and
  1750 to 2100 Hz in an American one.
- A line too short for that meter ('And?', 'How many?'): `scripts/accent_vowel.py "<label>=<file>@<from>-<to>" ...` prints F1/F2 through its vowel, beside the same word from a
  long British line of the same speaker. The American 'And?' started at 540/2740 Hz (like 'ee') and slid down, the British ones stood at 1120/1730 from the first moment; the
  meter had called all of them American. 'How' and 'fast' differ less: a hint. The editor gets a file that plays every line old, then new.
  It prints F3 too, the surest mark in a line with a word on -r ('there', 'her', 'years', 'under'): an American r pulls F3 under 2000 Hz (a woman about 2200), a British mouth leaves it at 2400
  or higher. C20_NEIGHBOUR_EN: 'There she is. Sarah!' and 'Ten seconds. Don't move.' read American 0.97 to 1.00, F3 of 'There' stood at 2500 to 2600 and 'Don't move' had the vowels of the same
  words in another line of the man: British, nothing was recorded again; on the polished voices without the scene's bed the meter itself read them 0.02 and 0.00.
- A silent track reads as some accent too: a first reading said the whole mirror monologue was American, because the voices file was empty in that scene. The script now stops on silence; for any other
  measure on a layer, print its level at that place first.
- `scripts/voice_even.py` (under a minute for 9 minutes of film) is the free counterpart of what an outside cleaner did to a rejected final (L401): there 4 to 8 kHz came down by 3.5 dB, 8 to 12 kHz by
  6.9 and nothing under 2 kHz by more than 1. It needs the voices layer of the whole film (stems of the recipe) and the phrases with their speakers. Loudness of a line is read on 180 to 3500 Hz: a
  breath in a line once made it lift the line by 4.7 dB. After it: words before and after by the same recogniser (differences come from its windows: hear a doubtful place again in a 6 s window), lag 0,
  no new clicks. It works on the finished cut, line against line; voice_polish.py does the like clip by clip before the cut with one fixed curve and also cuts the lows: one of the two, never both.
  Read the result with `voice_polish.py --measure <new voices> <reference's voices>` too: the first setting (s sounds at 19 dB under the vowels) had put 5 to 8 kHz 4 dB under the reference, the way to
  a muffled voice; now 2 dB, s sounds level with the reference (-11.8 and -11.9). `--knee -16` leaves more s, `--knee -19` less: the editor's ear decides.
- The target is a choice: `voice_even.py --tone <film's voices.wav> <phrases.json> <tone.json>` reads the vowel tone of another film (one or two minutes of the ad's own reference through Demucs, its lines
  from ref/transcript.json), `--ref <tone.json>` then leads our voices there instead of to the house reference. In C20_NEIGHBOUR_EN the two pull in opposite directions: against the house film our voices
  were too bright on top, against the ad's own reference they had 3 to 5 dB too much at 200 to 500 Hz (boxy) and 5 to 6 dB too little at 2 to 3 kHz (not clear). So the editor gets three versions of the
  same passages in one file: now, softer (house), clearer (own reference), every passage at one loudness (R45). The editor took the clearer one ('Različica C', 2026-12-30): propose the ad's own
  reference first, the house film when the ad has none.
- After it read every line's level against the old layer: the first version gave back at most 2 dB of what the equaliser took, and 21 of 142 lines had come out up to 2.3 dB quieter in the film. Now each
  line keeps its loudness within 0.3 dB, only lines far under their speaker's usual level come up (at most 3 dB).
- What goes in: every line of lines.json, the voice-over and a scene with captions of its own too; the script names voices no row covers (WARN outside: C20_NEIGHBOUR_EN's list ended with the clips' captions,
  so the last line and the voice-over stayed as they were while the editor was told 'the whole film'). phrases.json from the caption rows, the rows of one speaker that follow within 0.3 s joined into one line, a border between two speakers in the quietest moment between them (rows 0.02 s
  apart made the gain jump inside a word: a click). A scene that lies whole in the voices layer (its bed, steps, beeps) is taken apart first, voices alone into the script, the rest added back after it;
  a line spoken through a phone filter in the effects layer stays out. The script holds peaks at the layer's own ceiling and never lifts a line over it.
- `scripts/room_gaps.py` lists the pauses of every place that hold only voice and music. Clips whose own sound was turned off for its hiss (own_db -60 in an intercut.py list) are the first suspects:
  cleaned with dehiss.py their few real sounds come back alone (the drawer, five steps towards the present, the fingers on the cup). One source of the story carries several places: the same
  family round the table, behind the door of the corridor (low-pass 850 Hz) and next door to the kitchen (750 Hz), silent where a line is intimate.
- Two voices rated under equal conditions: a voice taken out of a finished mix (demucs) loses about 0.6 of PQ, so a reference drama's stem is compared with a stem of our own mix, never with our
  clean layer (C20_GIFTTAG_EN: ours 6.9, the reference 7.0; our clean layer 7.5).
- A file named 'family' can be a ping and a knock: read a bed with sound_tags.py before it plays somebody's party.

## Outside cleaning (Auphonic): layers out and back
- Hand-over MP3s decode to exactly the video's sample count (frames / 24 x 48000 at 48 kHz): the whole mix, and voices,
  effects and music as three layers on the mix's own scale and timing [L396]
- A layer that comes back is checked (sample count, lag by cross-correlation, level, every script word) and replaces
  only its layer: new voices, the old effects and music, one gain to -16 LUFS, picture copied [L396]
- Stems rebuilt from the edit sit a few ms off the encoded mix (239 samples): measure the lag before computing any gain
  between them; a 5 ms offset made one estimate 26 dB wrong [L396]
- A file back from Auphonic free carries its spoken intro and outro (8.08 and 7.4 s on a 9:18 file): find the start by
  cross-correlation with the file you sent, 8 kHz coarse, 48 kHz fine [L416]
- Check the lag at a dozen points along the file (no drift), match the speech level with one gain and cut off only the
  additions; a file laid in from 0 puts every voice 8 s late [L416]

## The final and its package (free; scripts/examples/finish_*, label_check_*, pack_*)
The order that worked for a 9 minute film of 228 shots (C20_GIFTTAG_EN, 2026-12-29):
- Every part of the approved cut is rendered once more from its clips without captions and without labels (qp 0) and joined; then
  prove that it IS the approved cut: psnr frame by frame, every place under 37 dB looked at. Only then the one grade, then the time
  labels with their fades, then all captions, then one encode with the sound (8 to 9 min in the background on 4 cores; 140 MB at
  -crf 15 with AAC 256k: Command Center takes 200 MB).
- A part that already carries a burned label gets it twice when the labels are laid on the whole film. No other check sees it: the
  words, the place and the time are right, the box is only darker. Read each label's strength on the finished file (label_check).
- One person whose skin differs from clip to clip in one scene: measure the skin of each clip, one gain per channel and clip towards
  their middle, a few percent (lut3d with enable='between(n,a,b)'); never a mask on the face.
- The sound comes from the mix before the limiter, limited once (alimiter=limit=0.8:latency=1: -1.5 dB true peak after AAC).
- The checks of stage 10 run on the finished file, not on the cut before it: labels, captions (caps_voice.py), voice_score.py on every
  finished voice, flash_check, repeat_check, skip_check, the levels, one frame of every setup only for its background (L675).
- The package holds the clips as they were generated (the raw files), never the smoothed, cleaned or locked copies; what the edit did
  to a shot stands in its "motion". pack_check proves it: the raw files byte for byte, every shot's in and out by picture (0.99).
- A change in one scene after the final (C20_GIFTTAG_EN, the window over the call): make only that scene's lossless part again, then the
  grade, the labels, the captions and the encode run as before (about 5 min). Compare the new film with the former one frame by frame and
  sample by sample: x264 gives the same bits for the same picture, so 12131 of 12946 frames and the whole sound were identical, the rest lay
  in the changed scene. Every check of the former final still holds, only the changed scene is looked at again; then the strip, shots.json
  and the package. Keep the parts, the scripts and the former final until the film is submitted.

## Submitting to Command Center: td_upload_link and td_edit
- Upload a final in four steps, after the editor's yes on that exact version (process.md 10). (1) td_upload_link with
  kind final, the intro and the whole shot list from 0 to the end, no gap [L377]
- A generation's first shot carries its prompt (first 3000 characters), model, refs and settings; shot fields from, to,
  what; flags from, to, why. The curl API takes the list as a file (--data-binary @file) [L377]
- Do not probe with a dummy shot: it already returns a real address. (2) PUT the final to the returned address; (3) PUT
  the strip (a 144x256 middle frame per shot, 10 a row) to its 'pictures' address [L377]
- (4) td_edit: every clip without burned subtitles, one music stem, one effects stem (ASM_STEMS=<prefix> on
  assemble_sync.py), the combined .ass, each first sent with td_edit_file (connector only) [L377]
- Build the shot list from the final's cuts plus the edit-list joins: match each shot to its generation by its middle
  frame against 12 fps thumbnails of the raw takes and patches [L300]
- Mark crops, overlays, captions and reused shots '[edit: ...]' in 'what'; the storyboard row is the k-th raw shot of
  its generation (by time when the counts differ) [L300]
- With one voices file for the whole ad the recipe's picture can be one clean master (the edit list on the un-subtitled
  _TV clips), each out frame-exact from asm_starts; a first master ran 0.3 s long [L300, L377]
- When a cut is frozen or a clip approved, copy tmp/<clip>_TV.mp4 trimmed like the clip to clips_clean/<clip>.mp4 and
  keep its .ass: the recipe needs them, and a re-finish overwrites the _TV file [L390]
- The calls as they answer (C20_DANCE_EN, 2026-12-28, an AICC chat in the cloud): `POST /api/aicc/call` with
  `{"tool": "td_task", "args": {...}}` answers JSON; with td_upload_link (the whole payload as a file, about 100 KB for
  121 shots) it answers plain text that holds the PUT address in quotes; the PUT of the film answers JSON with "video",
  "drive" and the "pictures" address; the strip PUT answers how many pictures it took. td_upload_link takes
  `pictureCheck` there too: {"looked": [every id of td_task.preSubmit.look], "findings": []}, after a look at a frame of
  every shot (the strip's frames at 216x384 are enough to look at). Then td_edit_file and td_edit through the connector,
  and td_aicc_length with the film's seconds.
- A 9 minute drama whole (C20_GIFTTAG_EN, 2026-12-29, video 18, no refusal, about 8 minutes with the recipe): 228 shots in one
  233 KB payload, the film of 141 MB in 14 s, the strip, package.zip of 448 MB in four parts of 128 MiB (202, 202, 202, then 200
  with the number of clips), td_aicc_length, then the recipe. Read the Drive file's size afterwards: equal to the byte.
  - The recipe in layers instead of twenty clips: one clean picture (graded, no captions, no labels) with the voices as its own
    sound, cut into the film's shots; music and effects each as one file; the .ass; the time labels as texts (x and y 0 to 1, size
    for a 1080x1920 picture). A caption, a label or the music can then be changed long after the container is gone.
  - The stems of the parts rarely carry the final levels. `scripts/examples/recipe_layers_example.py` measures them against the
    mix and gives the rest to the music, so the three layers add up to the mix exactly.
    Voices and effects that went through one gain and one limiter do not add up by themselves (C20_NEIGHBOUR_EN: 11 dB under the film): run that limiter again on their sum, read its gain curve (output
    divided by input, at the limiter's own delay: one sample there) and lay it on both layers: -119 dB. Measure the sum before the hand-in, after every late change of a voice.
  - An ad whose edit copies carry burned captions (C20_OMA_DE, video 21, 2026-12-31): the clean picture for the recipe is made in five minutes
    from the same builder with raw/<clip>_clean.mp4 as its source and the caption filter off, joined by the edit list's frames and
    graded with the final's own filter; clean picture plus the joined .ass against the final: 47 dB in the middle, no frame under 36.
    The voices layer is the mix's base times its last gain, the music is the mix minus that. An edit file over 200 MB: encode it again (crf 16).
  - Drive shows Command Center's own file name (UK_Final_video_I1_...); the film waits in the app for the editor's approval, tell
    them so in the closing message.
  - A corrected film after a rejection goes the whole way again (video 19, 2026-12-30): it gets a new number, and the shot list,
    strip, package, length and recipe are sent for that number (a recipe address works for one number only). In the shot list
    only the replaced shots change; when a clip's first shot was replaced, its prompt moves to its next shot in the film.
    td_task keeps reading `rejected` until the editor approves the new film in the app: that is no failed upload, say it.
- The shot list, the clean picture and the captions out of the finished film itself (C20_NEIGHBOUR_EN, 2026-12-30, video 20): the edit lists of a film
  changed ten times no longer say it all, the picture does. `examples/shots_by_picture_example.py` finds each shot's clip and frames (0.99 and
  more; under 0.95 = a crop, a push-in or a dissolve of the edit: look). The same search among the `_TV.mp4` files gives the picture without captions;
  a stretch with no clean file and no caption is taken from the film. Captions are moved by whole frames (first frame to last frame, half a frame
  of room at each end), never by seconds: rounding made 25 of them a frame wrong. `examples/recipe_prove_example.py` then burns them on and compares: 1 frame of 12463 left.
- An intros-only iteration (new intros in front of a finished ad's body): the shot list still runs to the end of the
  film. The body's shots: find its cuts (isolated spikes of the frame difference, thr 12 and 2.2 times the neighbours,
  plus the cuts noted by eye), and give each generation of the finished ad its span by laying the quoted lines of its
  prompt (the sidecar json: body.input.prompt) against the film's word times; a raw clip at hand confirms it by picture
  only where the edit did not punch in (correlation 0.96 and more; a punched-in shot reads 0.6 to 0.8 against its own
  raw). First shot of each generation: its prompt (3000 characters), model, settings with the old task and request id;
  every body shot's "what" starts "[edit: unchanged shot of the finished ad ...]". The recipe: one clean master of the
  intro (no captions, the join's glare in it, its mix as its sound) cut into its shots, the finished ad's own Drive
  file from the body's first second as one shot, and the intro's .ass (C20_DANCE_EN video 17: accepted).

- Before a final goes out, `scripts/repeat_check.py <video>` (30 s for 9 min) lists footage shown twice, frozen and
  black frames. Run it on every ROUGH cut, with the shot lists of its parts: `--lists edl_opening.json edl_kitchen.json@270.125 ...`
  (@ = the part's second in the film). Each repeat then says THE SAME FOOTAGE (replace it) or two moments of someone who keeps still
  (no fault): C20_GIFTTAG_EN v8 had 2 real ones among 6 (2026-12-28). With lists it also compares the shots by their source: SAME FRAMES
  names every two shots that use the same 8 or more frames of a clip, whatever label, caption or grade lies over them. The final:
  `--lists final/package.json` (every shot, no part left out). On C20 v38 it named every replayed scene shot the CC reviewer had listed,
  at the same times; v39 came back with none. A still with a push-in over it is not caught: look at the last shot (C20, 2026-12-23) [L561, L562]
- Small jumps inside a shot. HappyWan leaves one frame a second out of every clip it delivers (raw frames 24, 48, 72 ...:
  a double step; one clip of the ad every 20; our download does not touch the file). Seen where a hand, a head or the
  camera moves just then; an editor who has noticed one sees them all.
  - Before the cut: `scripts/skip_smooth.py <raw clip> [...] --sheet s.jpg` right after the clip is approved writes
    `<clip>_smooth.mp4` (same frames, length and sound; 22 s of clip in about 45 s). Give that file to finish_wan.sh.
    Doing it here costs a minute a clip; on the finished film the same work took half a day, because captions, zooms, our
    own cuts and every shot's own phase then have to be told apart.
  - `WARN jumps` (2026-12-29): finish_wan.sh runs `skip_smooth.py --check <raw>` (1 s a clip, nothing written) on every raw clip it
    is given and names one that still has the pattern, at the start and at the end of its run. A session's own wave script can
    leave the smoothing out and no other check said so: on C20_DUBAI_DE two waves were finished and cut without it, and 3 of 5
    clips of the scene had the pattern. A cut that takes its pictures from the raws needs no new finishing for it: point the
    list's `"pics"` at the `_smooth.mp4` files (intercut.py), the voices stay as they are.
  - After the cut: `scripts/skip_check.py <video>` (40 s for 9 min) lists the places left, strongest first. On C20 v43 it
    listed 155, after smoothing 18: gestures without a missing frame and places already evened.
  - A title or a card laid over a shot is listed on the frame it fades out, at its own place in the picture (C20_DANCE_EN:
    '6 WEEKS' at 47%/27%, 3.1x, gone in the same cut without the title): read where the place lies, or run the check on
    the cut before its titles. A place that the raw clip has too, alone and off the 24-frame phase, with even steps
    around it (face area 0.4, 0.9, 1.3, 1.5, 1.2 px a frame), is a head that starts to move: leave it.
  - A camera move of 3 px a frame or more (a slide along a table, a push-in): the three steps skip_smooth.py makes are a
    third faster than their neighbours and still read as a small pulse. `scripts/even_slide.py <raw> <out> --box <table and
    products, in pixels>` on the untouched raw clip instead: each double step is spread over 25 frames, at most 10 % faster
    (30 s for a 3 s clip; silent clips only). C20_NEIGHBOUR_EN S38a: 4.8 / 10.0 / 5.1 px became 5.1 / 5.3 / 5.4.
  - A slow turn that moves in fours (2.5 / 4.8 / 2.2 / 0.0 px: every 4th frame stands still): it stutters six times a second, no
    still shows it, and the picture as a whole looks calm. `scripts/even_turn.py --check <clip or film>` names it (WARN turn; 2 s a
    clip, half a minute for 9 min of film; finish_wan.sh runs it on every raw clip), `scripts/even_turn.py <raw> <out>` spreads the
    same way evenly over the same frames (30 s; silent shots only). C20_NEIGHBOUR_EN: 1 of 75 raw clips had it, a 3 s clip made
    from a first frame in which only a head turns [L673].
  - How: the two frames at the jump (n-1, n) are made anew so the double step becomes three even ones. Their place comes
    from the optical flow times the share of the way, their texture from the nearest real frame; RIFE 4.25 lite (ONNX, MIT)
    only where the flow does not hold. RIFE alone is not enough: asked for 1/6 of the way it leaves movements under 6 px at
    4 to 8 percent, so the jump is softened, not gone, while sharpness and light measure perfect. A hand too fast to
    follow stays within 1/6 of a real frame (further out it turns transparent or doubles its fingertips).
  - Measure the movement, not the look: follow points through the frames around the place, before and after. The speed must
    not change by more than its neighbours do. C20: steps that measure double 289 before, 1 after (made again on its own)
    [L577, L581]
  - The same look with another cause: a still photo with a slow zoom built from whole-pixel crops shakes by up to 0.8 px a
    frame (crop with cv2.warpAffine at fractional places, never `zoompan` or a rounded crop) [L582], and our own retiming
    that leaves one frame out and shows another one twice: neither the length nor repeat_check.py reports it, only the raw
    frame numbers do [L583] (C20, 2026-12-24)

## report.md and costs: router.py report, td_aicc_cost
- A moment out of a silent shot without a visible cut: `scripts/cut_moment.py <raw> <a> <b> <out>` keeps the frames up to
  a and from b on and makes 4 between them; `--find a0-a1 b0-b1 --box <face>` names the pair with the least movement (up to
  about 6 px on the face is not seen). For a silent face under a voice-over whose lips part for a second: it reads as if she
  spoke. C20_NEIGHBOUR_EN S38b: 23 frames out, 5 px, no join visible (2026-12-28).
- router.py report rewrites report.md from scratch: keep the ad's own report in ad_report.md and append it after the
  LAST router.py report; after any later run, append it again [L409]
- router.py report counts only what stands in costs.csv, and clips made with the task's house comfy.py are not in it: on
  C20_NEIGHBOUR_EN it said $5.50 of $45.72. Run `scripts/house_costs.py <ad folder>` before the last report: it adds them
  from their .comfy.json files and prints the billed total, which goes into the Slack line and ad_report.md.
- td_aicc_cost takes only tool comfy or higgsfield, and we note only Higgsfield (R42): an ElevenLabs Music track (0.15
  USD a minute) goes into report.md with its minutes and one line to the editor [L289]

## ffmpeg and shell
- A command that sends a paid job stands behind `&&` after every step that prepares or checks its body, never behind `;`: a
  rewording step that stopped on its own assert left the old body in place and the send ran all the same (C20_MUSEUM_DE
  S01_t2, 2026-12-30; the body was the approved job, only two wordings were the earlier ones).
- `scripts/ring_out.py <src> <out> <first frame> <last frame> <x> <y>`: a small ring painted out of a hand in a held shot
  (found afresh in every frame, filled from the skin beside it); free, where a new take would bring the ring back from
  its reference frames (C20_OMA_DE S41: 157 frames, checked enlarged at the start, the middle and the last frames).
  Several rings, or one ring in several shots, go in one run (groups of first frame, last frame, x, y): the picture is
  encoded once. `--box <first> <last> <x0> <y0> <x1> <y1>` takes a larger ring with a stone, or one at the edge of the
  frame, where the small window leaves half of it (C20_OMA_DE S48, 2026-12-29: two rings on hands that rest on a counter,
  in a wide and in a two-shot). Paint the rings out BEFORE the clip's frames become references: with ring-free frames
  the next clips of the scene came back with bare hands, with the first take's frames a second take had brought the
  ring back (S41).
- A join made by hand that ends a clip at its own cut: cut by frame number, not by seconds. A cut found at 4.42 s is
  frame 106, which starts at 4.4167 s; `trim=0:4.42` kept that frame, and the clip's next shot flashed for one frame
  before the following clip (C20_OMA_DE, the phone sequence; the editor saw it in the review file: 'nenaden cut vmes
  za trenutek'). Use `trim=end_frame=106` with `atrim=0:106/24`, and look for shots of 1 to 3 frames in every joined
  file before it is sent (frame-to-frame difference at low size; scene_check.py seq flags shots under 12 frames).
- Generation loss (L528): a picture change goes onto a lossless master (libx264 -qp 0, about 1.35 GB for 9 min at
  480x854). The review copy is encoded from the master once, with `-crf 15 -preset slow -x264-params deblock=1,1`.
- Undoing generation loss after the fact (C20 v32): replay every picture build from the last clean version, in copies
  of the scripts with -qp 0 in place of every -crf and out_hq/ paths (C20: the replay script in tmp/hq of the ad folder). Back up
  the side files they rewrite (voices, chapters, specs, ASS) and restore them afterwards. Check each step against the
  original version (frame count, sampled mean difference under 6 levels). Then put the approved voice under the picture
  again. Eleven steps took 66 minutes.
- A script that imports drama-ad's common.py prints its own docstring and exits with status 1 when it runs without
  arguments: give a plan run an argument (--plan) and never chain a no-argument run with && before a paid --go (C20_GIFTTAG_EN
  2026-12-21: the music's --go after it never started)
- Never hand ffmpeg's AAC encoder a file that starts with exact digital silence (a stretch multiplied by zero): it hangs
  at full CPU. Muted stretches carry noise at -90 dB; the bed still goes on top (R45) [L195]
- Every ffmpeg call from a script gets -nostdin and a timeout; a build of minutes runs in the background with a
  notification, so one stuck step cannot freeze the chat [L195]
- Cutting a line out of a take with -ss/-to after -i and an afade in the same call: the fade's start counts on the take's
  clock, not the line's, so every later line came out silent (and Whisper then heard 'Thank you very much.'). Trim inside
  the filter (atrim=start:end,asetpts=PTS-STARTPTS, then the fades) (C20_GIFTTAG_EN take N3134, 2026-12-22)
- In a bash while-read loop over 'id first last' rows give every python or ffmpeg command < /dev/null (or ffmpeg
  -nostdin), or loop over a fixed list: a tool that reads stdin eats the next rows [L316]
- Eaten rows arrive as cut ids ('02', '9p8ad') and checks read cov 0; ffmpeg takes a 'q' in eaten text as quit and
  writes a short file without an error: check every output's length [L316]
- In zsh write a variable in braces before an ffmpeg output label (fontsdir=${FD}[v]): a bare variable followed by [v]
  is read as an array subscript and the filter fails with 'label does not exist' [L171]
- Loops over "id first last" rows: a bash `while read id a b`, never `for t in ...; set -- $t` in zsh.

## Whisper and transcripts
- Never give faster-whisper the script as initial_prompt when checking a take or a line: it takes the prompt as already
  spoken, so complete lines read as cut at the start. Check without a prompt [L450]
- Judge a line's first word by the take's energy onset: a prompted check flagged 12 line files as cut, and only one was
  [L450]
- Whisper writes 'Thanks for watching!', 'Thank you.' or 'Music' on almost any non-speech sound. Check an effect for
  speech by spectrum and ear (voiced harmonics at 100 to 300 Hz with formants) [L461]
- Check a bed for music by its chroma (the strongest pitch class under about 0.2 of a frame's chroma energy: no tune)
  and its spectrogram (no sustained horizontal lines) [L461]
- Before finish_clip, `scripts/take_vs_clip.py <raw clip> <clip_id>` lists the clip's words with times, its cuts and
  each speaker's voice against the take: the fastest way to find a swapped word or a voice that changed.
- take_vs_clip.py used German when plan.json had no "language", so an English clip came back as a German translation
  (C20_GIFTTAG_EN L05b and L05d). It now takes plan.json "language", then project.json "lang", else Whisper detects it.
  A transcript in the wrong language is the recogniser's: check the detected language before calling a clip wrong.
  auto_swap.py, pace_cutcheck.py, picture_fit.py and subs_fix.py still fix German: on another language set it first.
- faster_whisper: decode with ffmpeg to 16 kHz mono float32 and pass the numpy array; a file path fails
  ('metadata_errors').
- Known misreads: "Taille" as "Teil", "Tal", "Talen"; "Halsstrafung" and "Unterlidstrafung" with one f;
  "Deep-Plane-Facelift" split in three. A lower match there is a recogniser effect, never worth a regeneration.
- The tight-window test decides: transcribe a tight window around the word. Right alone is a recogniser error, so keep
  the take; consistently wrong alone is a real mispronunciation, so re-record (L109, offer and CTA lines).
- qa_gate extra words at the very end with zero-length times: transcribe the tail alone and split it with demucs; a
  silent vocals stem means a hallucination, so shorten that error to the real word's times.
- qa_gate reports a whole stretch missing, often the opening lines: transcribe it alone and read the subtitle log
  before calling it a fail; the recogniser can skip a clip's opening segment.

## Cloud session and packages
- A cloud chat's ad folder lives only in that chat's container (it is git-ignored; C20_DUBAI_DE: 2.7 GB, 1.8 GB of it
  tmp/). A new chat starts with the repo alone: no plan.json, no progress.json, no cuts, none of the scripts in tmp/.
  'Continue in a new chat' (SKILL.md, Keep the chat light) therefore needs the folder moved first, and the editor is told
  so with the proposal. Until then stay in the chat and print the stage card after every context summary, before the
  next command of the ad (C20_DUBAI_DE: it was printed two clips late, and a new chat was offered twice as if the folder
  travelled).
- finish_clip.sh stops on 'libEGL.so.1: cannot open shared object file' (mediapipe's face check) in a Linux session:
  apt-get install -y libegl1 libgles2 libgl1; scripts/setup.sh does it [L231]
- take_pitch.py and voice_continuity.py need librosa (scripts/setup.sh installs it); without it the pitch check is
  silently missing [L316]
- Never pip install deepfilternet, or another package that pins numpy below 2, in the ad environment: it breaks librosa.
  If it happened: pip install --break-system-packages 'numpy>=2.3' and uninstall it [L429]
- In a cloud session run drama-ad's ElevenLabs scripts with ELEVENLABS_API_KEY=dummy in front: the proxy puts the
  environment's real key in the header, so the team script needs no edit [L334]
- The Google Drive connector downloads at most 10 MB, so a winner reference video (50 to 900 MB) cannot be fetched in a
  cloud session: at stage 0 ask the editor to put the 9:16 reference in the chat or the ad folder [L335]
- A large file the editor uploads in the chat lands under `/mnt/user-data/uploads/<id>/` (read-only): a 131 MB master
  arrived whole. Compare its byte size with the Drive metadata, decode it once (`ffmpeg -v error -i f -f null -`) and
  copy it into the ad folder. `td_download_link` does not help for a private Drive file: it returns an address that
  answers 502 (C20_DUBAI_DE, 2026-12-24)
- The ad folder in a cloud session: `~/Documents/Oglasi` as a link to `<repo>/Oglasi` (git ignores it) keeps the team's
  path and lets the editor open every file in the app; it survived a restart of the machine two days later
  (C20_DUBAI_DE, 2026-12-22 to 24). Make the link before the first router.py call of the session: `router.py settings`
  creates `~/Documents/Oglasi` as a real folder, a later `ln -s` behind `[ -e ... ] ||` is then skipped without a word, and
  the app cannot open a file of the ad. When it happened: stop nothing that runs, move the folder's content into
  `<repo>/Oglasi`, remove the empty folder and link it; the old full paths keep working (C20_MUSEUM_DE, 2026-12-30).

## Captions against the words heard: caps_check.py, caps_patch.py, caps_reburn.py
- caps_check.py (from the ad folder, after roughcut.py): finds every burned caption in the pixels of each clip (finished
  clip against its clean picture, tmp/clean_sources.json) and lists words heard with no caption on screen, captions
  outside the 1:1 zone and captions with no word under them. Run it on every final before it is sent.
- caps_voice.py <film> <voice layer> (10 s for 9 minutes, no clean pictures needed): every caption found in the finished film's
  pixels against the LOUDNESS of the voice. UNCAPTIONED = voice without a caption, EARLY = a caption 0.35 s or more before
  its voice, SILENT = a caption nobody speaks. Run it on every final: caps_check.py and caption_sync.py read the
  recogniser's word times, which run over the pauses, and nine captions of C20_NEIGHBOUR_EN's locked film got past them
  (one left the screen 0.7 s before "five o'clock" was said). Laughs, sobs and a "hm" are listed too: nothing to do there.
- What to look for [L544]: HappyWan sometimes says a phrase twice or adds one, and subs.py captions only the script's own
  occurrence, so the first one gets its caption too; it starts a caption on the first word it recognises (an "Ach," or a
  name before a pause is missed, the caption comes a second late) and lets one leave before a product name ends. Read the
  captions from the pixels and look at the frame before telling the editor that one is missing: logs/<clip>_subs.log is
  overwritten by any later re-finish.
- caps_patch.py <approved clip> <out> '<events>': adds a caption row, or lets one start earlier or stay longer, on
  frames of the approved clip that carry no caption; every other frame stays bit-identical (lossless intermediate, the
  sound copied). With --new it also swaps the clip's first frames for a new shot and burns its rows there once.
- caps_reburn.py <clip> <clean> <approved> <rows.json> <out>: burns all the clip's captions once more on the clean
  picture; for a caption whose words change or that goes away. It re-encodes the whole clip.
- A fix version of an uploaded final (only the fix may change): caps_patch.py for each changed clip, roughcut.py, the
  uploaded final's sound track copied in unchanged (ffmpeg -i new -i uploaded -map 0:v -map 1:a -c copy), then the
  proof: ffmpeg psnr stats of the new final against the uploaded one list exactly the frames that changed.
