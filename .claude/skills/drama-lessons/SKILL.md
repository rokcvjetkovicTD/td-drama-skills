---
name: drama-lessons
description: Our own additions to the team's drama-ad skill, with the core rulebook for drama ads, the standing steps our editors add on top of the team skill (for example naming the chat after the Command Center task) and the lessons learned from earlier ads. ALWAYS load it together with drama-ad, before its stage 0, every time a drama ad is made or resumed. It writes new lessons whenever a generation, regeneration, check or editor answer teaches something. Also use it whenever the editor says "remember this", "from now on", "always/never do X", "add this to our skill" about drama ads, or asks what we have learned so far.
---

# Drama lessons

Our additions on top of the team's drama-ad skill: a core rulebook, 10 standing steps, and a store of
lessons that grows ad by ad. drama-ad holds the approved standards (decision_log.md, checklists.md,
standing_rules.md); this skill holds what we learned on top of them.

**The team skills stay untouched.** Never edit `drama-ad` or `comfy-router` (SKILL.md, references, scripts, config):
they belong to the team and are updated centrally. Everything we add goes into this skill.

`$L` = `python3 "<this skill's folder>/scripts/lesson.py"`. Lessons live in `lessons.json`; `lessons.md` is the
readable copy the script rewrites. Never edit either by hand.

## What wins when things disagree
**This session first.** The editor's message in this chat wins on its own point; the price is still asked before
every generation. Next comes Command Center's start text of the day (repo CLAUDE.md, section 1): its AICC team
lessons "win over a skill's habit", ours included, except on the points the editor decided for our rule
(2026-12-16): the after look (R7, L359), story props with their own reference (R23, L360), the cold open with its
freeze and replay (R29, L361) and the cup (product_and_policy.md 3, L362). On repairing a wrong word the editor
chose the start text's rule (R27, L363).

**Then by area (editor, 2026-12-18):**
| Area | Who decides |
|---|---|
| Money: a price and a yes before every generation, 480p, the budget stop with its yes; keys; a remix never copies and never makes a likeness | the team (drama-ad Money and Never, comfy-router), without exception; R35 works inside it |
| How the ad is made: the video model and prompt, sets and stills, the characters' looks, voices and takes, sound, checks, the edit and delivery | this skill (the rulebook, then confirmed lessons), over the team's decision log, template, checklists and stage text. Every team line it replaces has an entry in reference/overrides.md (the quote, what we do, who, when); a replacement without an entry does not count |
| The skeleton: stage order, folders and file names, the team's scripts and their arguments, the checklists as the minimum bar, guided mode's stops | the team, wherever overrides.md has no entry |
| Inside this skill | the rulebook, then confirmed lessons, then candidates; craft.md's toolbox ideas last |

Luka approved the team's standards on 18 Oct 2026; overrides.md shows him what we do instead (L59 still waits for his
agreement). The stage card prints the team's stage text with every replaced line marked.

A new clash with a team rule or with the start text: ask the editor before the first paid call that depends on it,
record the answer as a confirmed lesson, and give a replaced team line its entry in overrides.md.

## Think in this order
The method behind every decision, from the first read of the script to the last cut. It is how the rules are applied,
not a rank among them: "What wins" above still decides who wins.
1. **The beat.** Before any picture, sound or cut, one line: what the character feels, who holds the power, what the
   viewer must feel or learn now. A choice with no reason in that line is left out.
2. **The limits.** Money and 480p, Meta policy, the script's words (R1, R5). They are never weighed against craft.
3. **Who decides.** "What wins" above, with overrides.md for every replaced team line. A clash it does not settle
   is asked, never settled silently.
4. **The ad's look.** plan.json "look" (R46): the thesis, its rules, its one break. A shot is chosen inside it.
5. **A closed vocabulary, in physical words.** Sizes, moves, lenses and light come from the tables of craft.md 3 and
   4, written as source, direction, ratio, Kelvin, distance and lens; never as an adjective ("cinematic") or a name.
6. **Nothing extra, and contrast.** One focal point, one light source, one move per row, no object the story does not
   need. Left alone, a video model tends to light evenly, centre the person and make everything pretty: name the
   shadow side, the off-centre place and the hold where the beat asks for them. A strong moment is made by what
   stands next to it (a hold beside a move, shadow beside light).
7. **Proof.** A rule that has a script is run, not remembered (stage.py, shot_spec, preflight, the checks). What only
   an eye can judge is looked at: sound off, the frame frozen, where the eye lands first. Nothing is called done
   from its prompt.
8. **Keep it.** The editor's yes or no, with its why, becomes a lesson at once (standing step 2).

## Core rulebook
These 46 rules make a professional drama ad; the detail lives in the reference files and the lessons. Rule numbers
are fixed ids, not an order: a new rule takes the next free number and sits in its stage section. Sources: L =
lesson (evidence in lessons.json), s = a step of the old SKILL.md, a file name = an old reference file (both in
`reference/archive/`).

### Script (stage 1)
- **R1.** Use the Command Center script word for word, in the market language; wait for the market version and never suggest fixes. Urgency wording or a foreign currency already in it stays and is only flagged. German market: a married man's wedding band is on his right ring finger (product_and_policy.md 6). An ITER remix takes beats, pace and types from the winner; places, season and palette come from the brief (process.md 5). [L1, L6, L28, L78, L213, L225]
- **R2.** The brief's staging decides where and when a line plays: map every brief beat and VO onto its shot before the scene plan; the text order only says who speaks. [L34]
- **R3.** Open on the strongest complete script sentence: 15 words or fewer, a person and a conflict, the brief's hook line first (hook_pick.py, plan.json "hook"). Reordering shots for the hook is allowed; new words never. A physical peak the script implies (a spill, a slammed door, a dropped invitation) is proposed as the first frame and waits for a yes (R5). [s8, L39, L81, hook_playbook, L166]
- **R4.** Mark every hit in plan.json "hits": insult, betrayal, humiliation, rejection, shocking reveal, and the after triumph. [s19, L87]
- **R36.** An emotional swing at least every 20 to 30 s: a stretch without a hit gets a visible swing in picture and edit (reaction CU, reveal insert, sting, tighter cut); at every hit plan both reads, the hurt face and the attacker's contrasting face; before the after face, build up from behind, clothes, hands and eyes (craft.md 1 and 5; emotion_check.py lists the stretches). [colleague's comfy-short-drama-screenwriter skill, L163]
- **R5.** At stage 1, before any image, flag in one line each: risky claims, Meta-forbidden scenes with their show-instead option, and anything a shot would have to invent (action, prop, place, light source). Ask, also in automatic mode. Objects on a bed are fine; people never. Body-focus beats or a sexier after outfit only on the editor's explicit pick, made as product_and_policy.md 4 says, the Meta risk named in report.md. [s13, L76, L89, L98, L219, L247]
- **R46.** Every ad has its own look, decided at stage 1 and written in plan.json "look": a thesis in one sentence (what the picture does to the lead, and how that turns), three to five rules that follow from it (distance and lens, room in the frame, light and shadow, when the camera moves, colour), one planned break of one rule at the turn or the reveal, and the pair (a before shot whose setup and pose the after reveal repeats). The arcs of craft.md 3 and 4 are the fallback, never the answer: say in one line where this ad departs from them and why. The brief's places and light still rule (R2, R11), every choice stays inside the allowed vocabulary (craft.md 3 and 4), and the hook still opens the ad (R3, R29). Setups, prompts and every rough cut are read against it (craft.md 9; preflight warns on the pilot without it; arc_sheet.py shows the arc of a cut). [editor 2026-12-16, L355]

### Characters (stage 2)
- **R6.** Cast for our viewer, middle-aged mothers, with everyday faces. Only the after look is a striking 10/10 for her age, clearly the same person, and the rivals the story sets against her (sister, cousin, the other woman) are gorgeous too, with the after lead clearly outshining them (craft.md 2); show the change through face, hair, makeup, outfit and confidence, never body focus (craft.md 2). A male lead's after is exaggerated beauty too (craft.md 2). [L62, L77, decision_log "Transforming lead", L224]
- **R7.** The transforming lead gets before, mid and after sheets: the after from a tight face crop of the before sheet plus a fresh prompt, the mid as an edit of the before sheet (craft.md 2). Everyone wears their sheet's outfit unless an outfit variant is made first (preflight checks). Outfits change by story day and by special activity (sport, sleep, party, cooking), the same day without one keeps them: write a wardrobe table (day, clips, outfit per character) at stage 1 and make every variant as an edit of the sheet at stage 2, before any clip (craft.md 2). [L11, L23, L60, L93, L126]
- **R8.** An overweight lead reads as fat, never pregnant: weight over the whole body, the stomach soft, wide and low; never "round", "firm" or "bump" (full wording in craft.md 2). [L92]

### Locations and sets (stage 2)
- **R9.** Before any still: the blocking plan, the setups file through shot_spec.py and a Blender set through blender_set.py; fix every WARN or say why it stays. [s5, s14, s16, L35, L79, L85]
- **R10.** The photoreal master is an edit of the empty 16:9 Blender master render (the only image, 3840x2160) with the time of day and the visible light source named. Never pass a grey render to Seedance. An approved master that deviates from the set becomes the layout (process.md 3 and 4). [L85, L97, L107]
- **R11.** Design every set object by object: each object makes sense for the place, the time and the story moment (who put it there, why now). A lived-in room has its everyday things, a party table is in use, story props are in their story state, nothing decorative the brief does not need, no light source the brief does not name (process.md 4). Furniture fits how people use it (a seated receptionist needs a desk-height counter); props are used as real people use them, never placed symbolically to illustrate a line; unbranded shop products are varied and opaque, never rows of identical white boxes (product_and_policy.md 3). Kitchens and offices get real clearances, checked on a dimensioned floor plan before any render (process.md 4). [L98, L99, L101, L104, L125, L131, L138, L266]
- **R12.** Logic in every still: doors fully closed or clearly open, light only from a visible source, every object in one clear state (the LOGIC line in every still prompt). One house shares walls, floors, woodwork and doors (pass another room's still: "same house, a new view"); plain ceilings, no photos with strangers' faces, outside things only where they can be seen. Zoom on doors, lamps, edges, text and bent wall surfaces before approving. An object added to an approved location stands in the same place in every reference view (compare them object by object); window coverings are plain curtains or slat blinds, never roman blinds (process.md 4). [L26, L45, L131, L144]
- **R13.** Fix a still or a sheet by editing it ("Edit the reference image. Keep everything exactly the same ... Change ONE thing only: ..."); regenerate only when the composition is wrong. A small fix (an eye colour, a stray mark) is a local edit of the pixels, not a paid edit (start text). [L53]

### Voices and takes (stages 3 and 4)
- **R14.** Voices sound like a professional film (editor, 2026-12-16): mature, clean and clear, fitted to the room and the situation, always realistic, with no hiss or static; never customer-care, voice-agent, UGC or announcer voices, also for service roles. Shortlist only professional (PVC) library voices in the market language, two or more per character, and measure every existing preview first for defects only (music, other voices, a steady tone, heavy noise, clipping, a voice so high that it squeaks: scripts/voice_studio.py prints them); never rank by how dry or clean a preview is, because that puts narrator and advertising voices on top, and an on-screen character is cast only from natural, conversational voices; the editor listens on headphones and picks, because Command Center forbids generated auditions. Keep pitch apart for characters who share scenes (craft.md 5). For the transforming lead offer at least one bright, appealing voice; the editor picks it over a lower, warmer one. Every voice fits the character's apparent age and look: an older man sounds mature, masculine and decisive, with clear, clean diction, never generic or young (editor 2026-12-18). [L16, L57, L220, L350, L389, L402, L466]
- **R15.** Hits must be heard: cruel tags on the attack, audible pain on the hurt answer, never flat-only tags. emotion_check.py checks it before recording. [s19, L87]
- **R16.** Transcribe every line with cov under 0.9 on its own (medium model): ElevenLabs v3 drops half sentences in long lines and swallows an interjection right after a tag like [scoffs]. Put [pause] inside long lines and write an interjection after a plain emotion tag. Coffee 2.0 is always spoken "Coffee two point oh": check the last word of every spoken name (product_and_policy.md 3). Clean every take with ElevenLabs audio isolation (voice_iso.py) before it becomes Audio 1: ffmpeg afftdn does not remove hiss baked into a voice (L430). [L17, L202, L430]

### Prompts and clips (stages 5 and 6)
- **R17.** Before every generation, find what in the prompt or references limits the result (template wording against the goal, a reference anchoring the wrong look) and fix it. Run preflight and fix every WARN, or say why it stays, before showing the price. Every paid failure becomes a new check (risky_words.json, preflight.py). Each prompt is sealed: the model has no memory of other clips, so nothing points at one unless it is an attached @image (preflight checks). [s11, L22, L58, L165]
- **R18.** Copy shot_spec's SETUP and LIGHT lines word for word and name a SETUP in every storyboard row (preflight checks). [s14, L79]
- **R19.** LAYOUT fixes each person's screen side and depth order for the whole location, repeated in every row with two or more people; every move is a path with its direction from the camera (preflight checks; staging in craft.md 3). Every person stands on visible ground, and whatever they stand at or lean on is fully in the wide (its own 9:16 reference, process.md 3). When the first approved clip of a location shows another layout, that clip becomes the layout: rewrite LAYOUT and the setups file from it (process.md 6). Over-the-shoulder only for lines up to about 3 s (craft.md 3). A conversation is two people talking to each other, never side by side lecturing into the lens; at a worktop against a wall LAYOUT names the room side (craft.md 3). [L30, L35, L108, L116, L120, L158, L194, L255]
- **R44.** Every shot has a camera intention chosen for its beat: a motivated move, a focus pull or a named hold, never a hold by default. Every clip has at least two moves or focus pulls; every hit, reveal and decision has one; one move per row, timed from its motivation and ending held; a movement arc per act and a lens arc for the lead (shot_spec moves, preflight checks; craft.md 3). [editor 2026-12-14, L156]
- **R20.** The speaker stays on screen to the last syllable: a row ends 0.5 s after the last word ("the next shot starts only after the last syllable"); a reaction cut inside a line sits in a pause and lasts at most 0.7 s (preflight checks). Last words running up to about 0.6 s over a silent insert of a hand or the product are an L-cut, not an automatic regeneration: show it with the times and the priced options. Product and ingredient inserts the brief asks for while a character names them may run 1 to 2 s as voice-over cutaways, the speaker back for the line's last words. [L33, L48, L147, L223]
- **R21.** Every hit gets its own CU reaction row, 1.5 to 3 s with 2 to 4 visible actions, and PERFORMANCE asks for strong, real emotion; never restraint words on the hurt character (preflight checks; craft.md 5). [s19, L87]
- **R22.** The last clip of a location ends on a finished action with 3 to 6 s of tail; its last row says how the action ends and finish_clip gets the same tail (preflight warns under 2 s). Other clips keep 1.5 s or more: Seedance shifts speech later, so check speaker-on-screen against the clip's own word times. [L31, L67]
- **R23.** Every clip is bound to two things and to nothing older: the end of the clip before it at the same place in story order (its last frame, plus a frame of each person's latest approved angle; L365) and the Blender stills of its own setups, each made from that setup's own view at its own lens with the set built behind the person (an empty grey view means the model invents the background; scene_check.py pre shows each view beside its still). A later state always wins: no reference shows a prop, a garment or a place in an older state (L444, L446). Another day with other outfits: the people-free still (L55). Every element the story depends on has its own reference image; at most 10 per job. Background and light are continuity: close shots name what stands behind each person in the same words in every clip of the place, plus a BACKGROUND AND LIGHT block (process.md 3). The states at every cut (where each person stands and whom they face, what is in their hands, what they wear down to gloves and glasses, the set pieces) are written in plan.json "states" and checked by scene_check.py pre (standing step 6). A clip that continues a conversation opens exactly on the last frame of the clip before it: nobody walks in again, and a push-in moves only the camera (editor 2026-12-18). [drama-ad stage 6, L42, L55, s16, L143, L296, L365, L421, L442, L444, L446, L468]
- **R24.** Products exactly as the reference: front side, real size, the same size in every shot, the right flavour bag; the cup is only the brushed silver egg-shaped cup, never the old black tumbler (product_and_policy.md 3). preflight's policy lines carry the wording rules. Visible coffee is dark brown-black; every held drink has its real size named (product_and_policy.md 3). [s13, product_and_policy, L164, L197, L258]

- **R37.** Every product on screen is locked: its reference attached, its lock line word for word in KEY PROP, the hold restated in every row it is held, "one anatomically correct hand with exactly five digits", no look-alike objects, never a frother in words only; a wrong product is fixed from an edited first frame, never by a video edit (product_and_policy.md 3, Product locks; preflight checks). [colleague's locks.md, L163]

- **R40.** Our own prompt lines name the state we want, never a negated action ("the full glasses stay untouched on the table", not "nobody drinks"); the team template keeps its wording and tested exceptions stay (preflight checks; craft.md 6). [L166]

### Checks (stage 7)
- **R25.** After finish_clip run voice_check.py and subs_11_check.py: listen to any speaker over 12 percent and compare a character across clips; every subtitle sits inside 1:1 (21.9 to 78.1 percent of the height) and 4:5, or is moved up before the clip is shown. Every face also fits the 1:1 crop (editor 2026-12-14, our exception to the team's dropped 1:1 rule): crop_check.py clips/<id>.mp4 1:1 after every clip, a speaker's eyes or chin outside it is a visual fail; speakers' close shots are MCU (never a 'face filling the frame' CU), singles MWS, generous headroom in FRAMING without square or safe-zone words (team Never list). Measure each speaker's loudness and lift a quiet one with a voice-only gain (process.md 8). [s6, s7, L36, L38, L238, L241]
- **R26.** Review every clip craft by craft and freeze every hit: the pain reads in one second with the sound off. A stoic face at a hit is a visual fail (craft.md 8). [s15, s19, L80, L87]
- **R27.** Repair the cheapest way, in the start text's order (editor 2026-12-16, L363): a cut in the edit; a word rebuilt from the same speaker's own sounds in the same clip, matched in pitch and loudness (phoneme_fix.py); a short silent insert over the approved sound; a short patch clip with the scene's approved setup and references; a rewritten line once the editor approves it; a whole take last. Never lay ElevenLabs audio over a generated mouth, not a word and not a consonant: the generated speech stays. The take-based swap tools (wordpatch, wordpatch_at, patch_match, consonant_patch, insert_word, auto_swap) are only for speech whose mouth is not on screen: voice-over with closed lips, a speaker with the back to the camera, a line under a listening shot. Accept small deviations that do not hurt the story. A repair must be inaudible: compare pitch and level with the original (process.md 8). Our exception (L59): a word is repaired before a regeneration; the team decision log says regenerate first; exception pending Luka's agreement. A self-review list holds candidates: show the editor the place before any paid fix. Sound and patch-shot repairs follow process.md 8 (Repairs). Voice-over with every mouth closed (the narrator) may be the dry ElevenLabs take laid whole over the picture (L290, overrides.md O21). [s12, L59, product_and_policy 6, L130, L132, L134, L168, L186, L187, L189, L203, L205, L209, L248, L259, L363, L290]
- **R45.** The voice in a finished clip meets the cast standard of R14: clean, clear, realistic and alive. One chain per ad, chosen by ear on the pilot with the listening ladder (take, raw clip, isolated, finished; L453) and written in plan.json "voice_chain": the clip's own generated voice (HappyWan re-performs the take; the take is the guide and is never laid over the mouths), cleaned with voice isolation, then either the team's TV dialogue treatment ("tv") or scripts/close_mic.py ("close", the editor's close studio sound, 2026-12-17), never both. After isolation only the sounds the model invented at speech level are muted; the breaths next to a line stay (L408). The scene's bed (room tone or the place's ambience, then foley) is laid after the treatment, clean and never amplified, at the levels of process.md 7 (Levels): a bed mixed in before the compressor pumps up into hiss (L351), and a clip without one is dead air and reads as a dub (L453). No clip is reviewed dry: finish_wan.sh takes the bed from plan.json "sound". A voice heard from a distance (a wide, a shout across a street) gets distance in level and air. Voice samples follow the editor's choice for the ad, asked at the pilot (L435 with a cast sample from the first clip; L407 without one at a first appearance). `scripts/finish_wan.sh` does all of it and ends with scene_check.py clip (end beat, shot lengths, speech naturalness, dead air); the editor listens on headphones, because a meter or a transcript cannot approve a voice. When the editor says a voice is not okay, propose Auphonic on the voices layer and wait (L454); no cleaner is run on finished voices unasked. [L322, L339, L351, L366, L396, L407, L408, L435, L453, L454]
- **R28.** After every batch run continuity_pair.py and fill the continuity sheet (blocking_template.md 7). [s17]
- **R38.** State changes (glasses off, a ring off, a bag handed over) are written once in plan.json "continuity" and restated in every clip of their range (process.md 6; preflight checks). Objects, leans and emotional beats continue across every cut, and a change of people or of state is shown on screen (process.md 6). Movable props are planned in plan.json "props" before any generation: where each one is, who holds it, and the one action on screen that moves it; between cuts nothing appears, disappears or moves without that action (editor 2026-12-18). [colleague's skill, L163, L200, L210, L256, L257, L264, L267, L467]

### Edit (stages 8 to 10)
- **R29.** The first 2 to 3 s carry the strongest moment: a close, clear first frame with the main character in it; a cold open (freeze, sting, flash) links back within the first 25 percent and plays again in full at its place in the story, right after the scene that leads to it (craft.md 1 and 7). The cold open may be the heroine's reaction alone; its cause plays at the replay. [s8, L39, L50, L80, L159, L196]
- **R30.** Cut for engagement without asking: trim silences and late speech starts, cut on words; never script words, never a voice sped up or slowed down (start text) (process.md 7). [s18, L82]
- **R31.** Effects live in the edit: stings on hits, whooshes on transitions, a low drone or sound-effect bed ducked under the voices (never music), push-ins, punch-ins on hits and freezes (craft.md 3). Music: ElevenLabs Music is the approved source (editor 2026-12-14), priced and asked before generating, made after picture lock; write music_cues.json either way. Sound design, room tails, colour shifts, the pace pass, music and on-screen numbers: process.md 7. [s9, L40, L84, L192, L193, L199, L201, L208, L214]
- **R32.** No CTA video and no end card: the ad ends on its last clip (editor, 2026-12-09: "CTA je odstranjen in ga ne bomo več uporabljali"; td_task says the same). Until then Coffee 2.0 ended with the country CTA video from Drive. [L10, L175]
- **R41.** Joins without flashes: after finish_clip the tail keeps the whole end beat (clip length minus the last word) or ends before that cut; every edit-list entry's first and last shot runs at least 1 s or is cut off whole; an entry that ends on a shot change is cut to the frame first (assemble.py lets one frame through); read three shots around each join (A, B, A is fine; A to A is a jump); a reaction stronger than the script's direction is cut; flash_check.py reports 0 shots under 12 frames (process.md 7). [L121, L161, L162]
- **R33.** Every rough cut is built with scripts/roughcut.py: frame-exact assembly, flash and sync checks, and a labelled copy that shows top left the clip that is playing and the time inside it ("S28  13.4 s"), opened in QuickTime, focused. No web player and no placement preview unless the editor explicitly asks for the three views (editor, 2026-12-09). After opening a video check that its QuickTime window is visible; close it before overwriting the file. In automatic mode a rough cut is built only at a milestone (a whole act or all clips), when the editor asks, or when a fix must be seen in context, and the remaining clips go in as large a priced batch as continuity allows (L382); an approved cut is frozen (process.md 7, L376). [s10, L27, L52, L183, L188, L191, L376, L382]

- **R39.** An untested technique is tried once as a cheap A/B pair on the test bench (two 4 to 6 s clips, about 1 USD, priced and asked like any job) before it is used in a full clip; the result becomes a lesson (process.md 9, test_bench.py). The in-room close-up start frame (test T12) waits for Luka's yes. [L166]

### Money and workflow (stage 0, and they hold from then on)
- **R34.** First action: name the chat exactly as the Command Center task. Then work in automatic mode with no creative approvals (still ask the price before every generation), keep updates short, and end each one with a highlighted block of only what changes the editor's decisions. Name characters by role first in everything the editor sees (Wife_Emma); lines, voices and prompts keep first names. [L88, L14, L96, L261]
- **R42.** Every Comfy call goes through Command Center (the TD key from the environment, never printed, never a Comfy key): start every ad chat with the check in the repo CLAUDE.md, and with no 200 generate nothing and say so in one sentence. Jobs run with the task's house comfy.py for everything it makes (start text: silent clips, clips with sound, spoken clips in lip sync from a job's "audio", HappyWan dialogue planned with `comfy.py --dialogue`; read its usage first, L338); a body it cannot express (a 16:9 or 4K still, a HappyWan body of our own) goes through the same address with scripts/cc_comfy.py, TD_TASK=<task id> in front (L469). Before each generation step ask how (lip sync or voiceover, which model) with the price. td_aicc_cost only for Higgsfield. Details, cloud fallbacks and submitting a finished drama: process.md 10. [L172, L177, L207, L216, L338, L469]
- **R43.** Animated dramas (a 3D animated brief, winner or file name) keep every rule of this skill and drama-ad; only their style words, character recipe and location masters follow reference/animated.md. Photoreal ads ignore that file. [L212, L216, editor 2026-12-11]
- **R35.** Quality comes before the budget (editor, L110): going over the project budget is allowed when it buys quality; say so the moment the project reaches it, and keep asking the price before every generation. Price every job from its real body with billed figures (Seedream 0.035, 0.043 or 0.051 USD for 0, 1 or 2 references; Seedance about 0.105 USD per second). Give the estimated total at the brief and never raise the budget upfront; at the router's budget stop, ask and continue with --over-budget after a yes; ask again when a re-check differs. [L3, L4, L12]

The team skill already covers: price and ask before every generation, 480p only, 2 regenerations per reason,
subtitles show the script words, never lay the ElevenLabs track over Seedance, remix never copies.

## Standing steps (on top of drama-ad, in every ad)
1. **Name the chat, then load** (stage 0). First action in every ad chat, new or resumed: set the title to the Command Center
   task name exactly (for example `PACK 30.5 S7 C-MOM / Cortisol belly · DE`; from td_tasks or td_task "title", or ask
   the editor). In the Claude app use the session title tool (`set_session_title`, session "self"); without one, ask
   the editor to rename the chat. One chat per ad; the project folder keeps its `<AD_CODE>_<LANG>` name. Then read
   this SKILL.md, run `$L show workflow` (R34) and the Command Center start check from the repo CLAUDE.md (R42).
2. **Lessons in, lessons out** (every stage). Before each stage run
   `python3 "<this skill's folder>/scripts/stage.py" <stage number>`: one card with the stage's standing steps, its
   rules, the file sections to open and its lessons, confirmed first (`$L show <stage>` prints the lessons alone).
   Open only the sections the card names. Right after an editor decision, a regeneration that fixed something, a failed check likely to
   repeat, an approved pilot, a cost fact or a tool fix, run `$L add` (Lessons below), but only when the rulebook does
   not already say it. Candidates are followed too; when one drives a visible decision, say so in one line.
3. **Script pass** (stage 1). Map every brief beat and VO onto its shot (R2). Run hook_pick.py, fill the Drama /
   Context / Promise table in hook.md and record plan.json "hook" (R3, craft.md 1). Mark plan.json "hits" (R4) and the state changes in plan.json "continuity" (R38); emotion_check.py shows stretches without a swing (R36). Flag
   in one line each: risky claims, Meta scenes with their show-instead option, invented elements, urgency wording and
   a foreign currency (R1, R5, product_and_policy.md 4 and 6). Ask before any image, also in automatic mode. Write
   plan.json "look" (R46, craft.md 9) and give the editor its thesis in one line with the flags.
4. **Plan each location before its stills** (stage 2, refined at stage 5 with the clip times). Write
   `blocking/<Lxx>.md` from blocking_template.md, the setups file through shot_spec.py and the Blender set through
   blender_set.py, and fix every WARN (R9, craft.md 3). Give every setup its camera intention and lens from the beat,
   inside the ad's look (R44, R46, craft.md 3: movement, lens and focus). Live adjustments in the editor's open Blender go through
   the `blender` plugin and are copied back into the setups file (process.md 4, Live Blender). Then the photoreal master and the WS and MWS references
   (R10, process.md 3 and 4); small rooms and exteriors get 9:16 setup images. Give every story element its own
   reference image (R23). Check every still for object sense and logic before approving (R11 to R13).
5. **Takes carry the emotion** (stages 3 and 4). Shortlist and measure professional voices, the editor listens and picks (R14). Before
   el_dialogue.py run emotion_check.py and fix every hit without audible pain (R15, craft.md 5). After recording,
   transcribe every weak line on its own (R16) and re-record a flat or broken line once, before any video is made: a
   take costs cents, a flat clip costs a regeneration.
6. **Before every generation: scene check, preflight, price** (stage 6). Before the pilot and every regeneration open
   craft.md section 6 for the problem at hand. Write the prompt with SETUP and LIGHT lines, LAYOUT, timing, reaction
   rows and products as R18 to R24 say, plan.json "states" for the clip (R23) and "sound" for its place (R45). From the
   ad folder run `python3 "<this skill's folder>/scripts/scene_check.py" pre <clip_id>` and look at
   tmp/<clip_id>_setups.png (each setup's Blender view beside its still: same framing, same lens, the set built behind
   the person), then `python3 "<this skill's folder>/scripts/preflight.py" <clip_id> tmp/<clip_id>_t<k>.json`. Fix
   every WARN of both or say why it stays, then price (R17). A changed prompt is shown whole, with one line on what
   changed. When a test from `test_bench.py list` fits a clip of this ad, offer it with its price next to the batch
   (R39, process.md 9).
7. **After every clip** (stage 7). A HappyWan clip is finished with `scripts/finish_wan.sh <clip_id> <raw> <first>
   <last> full` (R45: one voice chain, the end beat kept, the scene's bed on the review copy). It runs the subtitles and
   the voice, 1:1 subtitle, 1:1 face and speech checks (R25) and ends with `scene_check.py clip`: the length, the first
   and the last shot at least 1 s (R41), speech naturalness against the takes and dead air (L453). Every LISTEN line is
   played to the editor beside its take. Review craft by craft with every hit frozen (R26, craft.md 8); run
   focus_check.py on every focus pull and tick the QA list in product_and_policy.md. Repair the cheapest way, never with
   ElevenLabs audio over a generated mouth (R27, process.md 8).
8. **After every batch: the scene in sequence** (stages 7 to 9). Before the editor sees a new clip run
   `scene_check.py seq <the scene's clip ids in story order>`: the approved and the new clips with their beds as one
   file, a sheet of every shot's first and last frame, flashes, the same setup across a join, dead air and loudness.
   Look at the sheet for sides, eyelines, hands, props, wardrobe and what stands behind each person; listen to the
   sequence twice on headphones, without picture (a street or a dub?) and with it (are the reactions and hits long
   enough?); then send the sequence, not single clips. Run continuity_pair.py and fill the continuity sheet (R28).
   Build each rough cut with
   `python3 "<this skill's folder>/scripts/roughcut.py" edl.json out/<AD_CODE>_RoughCut_v<n>.mp4` (R33): it assembles
   frame-exact, checks flash frames and sync at every join, writes the labelled copy `..._oznake.mp4` (clip id and the
   time inside the clip, top left) and opens that copy in QuickTime, in front (images: Preview). Do not build or open
   the web placement player; make the three views (9:16, 4:5, 1:1) only when the editor explicitly asks for them.
   Also send the file when the editor may be on another device. Then
   `python3 "<this skill's folder>/scripts/arc_sheet.py" out/<AD_CODE>_RoughCut_v<n>.mp4 --turn <seconds>` and read
   its sheet against the look with the sound off (R46, craft.md 9).
9. **Edit for hook and hold** (stages 8 to 10). Build the hook in the edit: the strongest moment in the first 2 to 3
   s, a cold open linked back within 25 percent (R29, craft.md 1 and 7). Make the engagement cut without asking
   (R30, process.md 7). Add stings, whooshes, a drone bed and edit accents with drama-ad's el_sfx.py (R31). Coffee 2.0
   ends on its last clip, without a CTA video (R32). Music from ElevenLabs Music after picture lock, priced and asked first (R31). Say in one line what hook you built.
   When the editor says a voice is not okay at any of these stages, propose a cleaner pass in Auphonic on the voices
   layer and wait for the answer (R45); never run a cleaner unasked.
10. **End of the ad** (stage 10). In drama-ad stage 10, before the report, go through every regeneration, word swap and editor
    answer of this ad and make sure each one that taught something is a lesson. List the added or confirmed ids in
    report.md under "Lessons", tell the editor how many in one line, and end with the highlighted summary (R34).
    Every second ad: fold confirmed lessons into the rulebook or a file and retire them as merged (Lessons below).

When the editor asks to add a standing step ("dopiši v naš skill", "add this to our skill"), add it here and record it
as a confirmed lesson with their words.

## What to read when
| When | Read |
|---|---|
| Stage 0 | this SKILL.md, `$L show workflow`, the Command Center start check; process.md 10 before the first generation |
| Stage 1 (script) | `$L show script`; product_and_policy.md 1, 4 and 6; craft.md 1 (hook pick), 5 (hits) and 9 (the look) |
| Stage 2 (sheets, stills) | `$L show characters`, `$L show locations`; craft.md 2 and 3; blocking_template.md; process.md 3 and 4; set_example.json |
| Stages 3 and 4 (voices, takes) | `$L show voices`, `$L show dialogue`; craft.md 5 |
| Stage 5 (scene plan) | `$L show scenes`; craft.md 1 (first second), 3, 4, 7 and 9; process.md 6 |
| Stage 6 (prompts) | `$L show prompts`; craft.md 5 and 6; product_and_policy.md 3 to 5; process.md 9 (test bench) |
| Stage 7 (checks) | `$L show qa`; craft.md 8; the QA list in product_and_policy.md |
| Stages 8 to 10 (edit) | `$L show edit`; craft.md 7 and 9 (reading the cut); process.md 7 |
| A reference video | `$L show reference`; process.md 5 |
| An animated (3D) ad | reference/animated.md before stage 2, then at stages 2, 5 and 6 |
| Costs, a tool fails | `$L show costs`, `$L show tools`; process.md 1 or 8 |

Keep the chat light: pick the chat's model by the work and keep it (process.md 11); read scripts' WARN lines, not their whole output; put long outputs in files and grep them; send
heavy looking (reference breakdowns, many frames, long transcripts) to a subagent that returns only the findings. When
a chat grows long, finish the stage, keep progress.json current, and continue in a new chat under the same name.
Never read `reference/archive/` during an ad.

## Lessons
- **Read:** `$L show <stage>` for the stage at hand (workflow, script, reference, characters, locations, voices,
  dialogue, scenes, prompts, qa, edit, costs, tools); the full `$L show` only when the editor asks what we have learned. Confirmed lessons are followed like the checklists;
  candidates too, said in one line when they drive a visible decision. `lessons.md` holds each lesson's why.
- **Write** right after: an editor decision or correction (`--confirmed`, their words as evidence); a regeneration
  that fixed a problem, or did not; a check failed for a reason likely to repeat; an approved pilot that differs from
  the template; a cost or time fact; a tool trick. Not lessons: one-off facts of this ad, anything the rulebook, the
  decision log or the checklists already say, untested guesses.
- **Command:** `$L add <stage> "<rule>" "<why>" "<evidence>" --ad <AD_CODE> [--confirmed]`: a rule general enough
  for another ad, why = the consequence it prevents, evidence = clip, take, what happened. English, short, no em dashes.
- **Duplicates:** a near-identical rule counts as a sighting; a candidate seen in two ads is promoted. A somewhat
  similar rule stops: use `$L seen <id> "<evidence>" --ad <AD_CODE>`, or repeat the add with `--new`. The script does
  not check the rulebook or retired lessons, so check the rulebook first. Also `$L confirm <id> "<their words>"`,
  `$L edit <id> "<new rule>"`, `$L retire <id> "<reason>"`; never delete.
- **Lifecycle:** candidate > confirmed > folded into the rulebook or a file (step 10) > retired as "merged into R<n>"
  or "merged into <file> section <n>". An editor decision is retired only after its content is in the rulebook or a file.
