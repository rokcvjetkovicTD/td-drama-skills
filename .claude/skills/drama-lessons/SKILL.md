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
freeze and replay (R29, L361) and the cup (product_and_policy.md 3, L362), and (2026-12-18) the mid look made fresh
(R7, L341), and (2026-12-28) speech made from the prompt with no ElevenLabs take or voice sample, the rows' times
being the timing guide the start text asks for without ElevenLabs (R14, R16, L610, L640), and (2026-12-30) the whole
scene made natively by HappyWan, its voices and its sound included, with ElevenLabs only as an exception the editor
agrees to (R14, R31, R42, L701). On repairing a wrong word the editor chose the start text's rule (R27, L363).

**Then by area (editor, 2026-12-18):**
| Area | Who decides |
|---|---|
| Money: a price and a yes before every generation, 480p, the budget stop with its yes; keys; a remix never uses a reference person's frame or likeness, the actors' names, or the reference's brand, product, logos or text | the team (drama-ad Money and Never, comfy-router), without exception; R35 works inside it |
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
These 51 rules make a professional drama ad. Each says what must hold; the detail lives in the file it names, and the
stage card prints the rules of a stage with its reading list. Rule numbers are fixed ids, not an order: a new rule
takes the next free number and sits in its stage section. Sources in brackets: L = lesson (evidence in lessons.json),
s = a step of the old SKILL.md, a file name = an old reference file (both in `reference/archive/`).

### The job brief (stages 0 to 10)
- **R51.** MUST (the editor's order, 2026-12-29): before any generation starts, brief the editor on what is actually under way and wait for the answer. The brief says what the job is (a whole drama from a script, new intros for a finished ad, a localisation, a fix, a test, anything else), what is made new and what is reused untouched, what the people and places come from (original sheets and pictures, sheets re-drawn from a video, frames of a finished video), which look stages of the lead are made (R7), how the clips are made and whose voices they carry, and every rule that will not run the usual way with its reason. It stands at the top of the first price of an ad and of every chat; every later price opens with its first line, and a change in any of its lines is briefed again before the next generation. The answered brief is kept in plan.json "job_brief" (process.md 10, The job brief; preflight.py and cc_comfy.py print WARN brief without it). [L694, L687]

### Script (stage 1)
- **R1.** Use the Command Center script word for word in the market language, wait for the market version and never suggest fixes; urgency or a foreign currency already in it stays and is only flagged (overrides.md O19, O20). Market details: product_and_policy.md 6; an ITER remix: process.md 5. [L1, L6, L28, L78, L213, L225]
- **R2.** The brief's staging decides where and when a line plays: map every brief beat and VO onto its shot before the scene plan; the text order only says who speaks. [L34]
- **R3.** Open on the strongest complete script sentence: 15 words or fewer, a person and a conflict, the brief's hook line first (hook_pick.py, plan.json "hook"); shots may be reordered for the hook, words never, and a physical peak the script implies is proposed as the first frame (craft.md 1, R5). [s8, L39, L81, hook_playbook, L166]
- **R4.** Mark every hit in plan.json "hits": insult, betrayal, humiliation, rejection, shocking reveal, and the after triumph. [s19, L87]
- **R36.** An emotional swing at least every 20 to 30 s, both reads at every hit (the hurt face and the attacker's contrasting face), and a build-up before the after face (craft.md 1 and 5; emotion_check.py lists the stretches). [colleague's comfy-short-drama-screenwriter skill, L163]
- **R5.** At stage 1, before any image, flag in one line each risky claims, Meta-forbidden scenes with their show-instead option, and anything a shot would have to invent (action, prop, place, light source), and ask, also in automatic mode. Objects on a bed are fine; people in bed, body focus or a sexier after outfit only on the editor's explicit pick, made as product_and_policy.md 4 says, its Meta risk named in report.md. [s13, L76, L89, L98, L219, L247, L309]
- **R46.** Every ad has its own look in plan.json "look": a thesis in one sentence, three to five rules that follow from it, one planned break at the turn or the reveal, and the pair; the arcs of craft.md 3 and 4 are only the fallback (craft.md 9; preflight warns on the pilot, arc_sheet.py reads a cut). [editor 2026-12-16, L355]
- **R47.** The reference dramas are the benchmark (reference/benchmark.md): at stage 1 map the script onto their beats in plan.json "beats" (the problem seen in the first second, pressure from a third person with a deadline, a wordless low point of 2 to 5 s, the turn at 30 to 45 percent of the runtime with the product named by 40 to 55 percent, every time jump with its card, a payoff at the opening's place, setup and grade), and propose a silent shot where a beat has no picture (R5); the words stay (R1). [editor 2026-12-21, L499]

### Characters (stage 2)
- **R6.** Cast for our viewer, middle-aged mothers, with everyday faces; only the after look is a striking 10/10 for her age, clearly the same person, and the rivals are gorgeous but outshone by her; the change shows in face, hair, makeup, outfit and confidence, never in body focus (craft.md 2, overrides.md O5). [L62, L77, decision_log "Transforming lead", L224]
- **R7.** The transforming lead gets before, mid and after sheets, each made as craft.md 2 says, one look stage for every time marker of the script and the final after kept for the last one; everyone wears their sheet's outfit unless a variant is made first, and outfits change by story day and activity, from a wardrobe table written at stage 1 (craft.md 2; preflight checks). [L11, L23, L60, L93, L126, L547]
- **R8.** An overweight lead reads as fat, never pregnant: weight over the whole body, the stomach soft, wide and low; never "round", "firm" or "bump" (full wording in craft.md 2). [L92]

### Locations and sets (stage 2)
- **R9.** Before any still: the blocking plan, the setups file through shot_spec.py and a Blender set through blender_set.py; fix every WARN or say why it stays. A demanding staging (people who sit, lie, drive, embrace, hand something over, stairs, a car, a bed, a table, three or more people) is first built as a realistic Blender scene: real posed bodies ("bodies", real_people.py) and set pieces in their real shape and measures ("pieces"), shown to the editor before any price, and its start stills are made from those views, never from words plus an empty room (process.md 4, Realistic scene). [s5, s14, s16, L35, L79, L85, editor 2026-12-31]
- **R10.** The photoreal master (outdoors one wide per direction) is an edit of the empty Blender master render (3840x2160; beside it at most the approved look of the same place) with the time of day and the visible light source named; never pass a grey render to the video model, and an approved master that deviates from the set becomes the layout (process.md 3 and 4). [L85, L97, L107]
- **R11.** Design every set object by object: each object makes sense for the place, the time and the story moment, and furniture and props are used as real people use them (process.md 4; shop products: product_and_policy.md 3). [L98, L99, L101, L104, L125, L131, L138, L266]
- **R12.** Logic in every still, written in its LOGIC line and checked by zooming in before approval: doors, light sources, object states, one house, and an added object in the same place in every view (process.md 4). [L26, L45, L131, L144]
- **R13.** Fix a still or a sheet by editing it ("Edit the reference image. Keep everything exactly the same ... Change ONE thing only: ..."); regenerate only when the composition is wrong. A small fix (an eye colour, a stray mark) is a local edit of the pixels, not a paid edit (start text). [L53]

### Voices and takes (stages 3 and 4)
- **R14.** HappyWan gives every character its voice; no voice is cast, auditioned or recorded in ElevenLabs (editor 2026-12-28). CHARACTERS describes each voice by how it sounds (age, warmth, pace, the accent by its sound) as a natural person in a studio-clean recording, never customer-care, voice-agent, UGC or announcer; the editor approves each character's first speaking clip by ear, and from then on a clean sample of that clip carries the voice; voice-over too is HappyWan's voice, spoken in a voice clip (process.md 7); an ElevenLabs voice-over is the one exception, proposed with its reason and its price when we judge it better for that ad and recorded only on the editor's yes (editor 2026-12-30) (craft.md 5, process.md 7; overrides.md O6). An ad already made with takes keeps them to its end. [L16, L57, L220, L350, L389, L402, L466, L610, L640, L641, L701]
- **R15.** Hits must be heard: the row of every hit line says how it is said (cold, cutting) and the answer's row says its hurt, never flat words alone; a breaking voice or crying only at the ad's tear peaks, almost never on a man (R21; craft.md 5; preflight checks the delivery). [s19, L87, L490]
- **R16.** Every line stands in its row word for word, numbers and the product name written as spoken, with its place and length planned from its words (about 1 s, the line at about 3 words a second, then 1 s: models.md 2); no take is recorded and no scene audio is cut. After the clip its words are transcribed against the script and the product name is checked by ear (R25). [L17, L202, L430, L610, L640]

### Prompts and clips (stages 5 and 6)
- **R17.** Before every generation find what in the prompt or references limits the result and fix it; run preflight and fix every WARN or say why it stays, before the price; every paid failure becomes a new check (risky_words.json, preflight.py), and each prompt is sealed: nothing points at another clip unless it is an attached @image (craft.md 6). [s11, L22, L58, L165]
- **R18.** Copy shot_spec's SETUP and LIGHT lines word for word and name a SETUP in every storyboard row (preflight checks). [s14, L79]
- **R19.** LAYOUT fixes each person's screen side and depth order for the whole location, repeated in every row with two or more people, and every move is a path with its direction from the camera (preflight checks); staging, ground, over-the-shoulder limits and worktops: craft.md 3. [L30, L35, L108, L116, L120, L158, L194, L255]
- **R44.** The camera is locked off by default; a move or a focus pull only where it adds meaning to the beat (a hit, a reveal or a decision may have one; most rows hold; an insert of things only never holds, L693), one per row, timed from its motivation and ending held, never a count of moves per clip. Where a beat earns a move, a sideways one comes before a push-in to a close-up: a slow arc over the line that explains (from the two-shot to the speaker, the whole row, cut moving), a whip pan along the faces that react, an orbit round the dance of the result; about one in 30 to 45 s of dialogue, never two in a row, no line spoken on screen in a whip pan or an orbit (craft.md 3, Sideways moves; shot_spec moves; preflight warns when too many rows move). [editor 2026-12-14 and 2026-12-30, L156, L489, L699]
- **R20.** In the prompt the speaker stays on screen to the last syllable: a row ends 0.5 s after the last word as heard (on HappyWan plan it about 1 s after the written word, models.md 2), and a reaction cut inside a line sits in a pause and lasts at most 0.7 s (preflight checks). In the edit a line may run on over the listener's silent reaction for as long as the reaction is the point, from a silent listening shot made for it (one or two per dialogue scene, 2 to 6 s, lips closed); L-cuts over silent inserts and product cutaways: craft.md 7. [L33, L48, L147, L223, L501]
- **R21.** Every hit gets its own CU reaction row, 1.5 to 3 s, with 2 to 4 visible actions that read in one second as a real person reacts (eyes, mouth, jaw, breath, a look away); a reveal played out in short lines (the question, 'What?', the answer, the come-back) is instead one take in a depth two-shot with one slow push on the realisation, the reaction written inside the take; tears only at the one or two peaks of the ad in plan.json "tear_peaks", on a man almost never (craft.md 5; preflight checks). [s19, L87, L490, L505]
- **R22.** The last clip of a location ends on a finished action with 3 to 6 s of tail, its last row saying how the action ends and the finishing script given the same tail (preflight warns under 2 s); other clips keep 1.5 s or more, checked against the clip's own word times. [L31, L67]
- **R23.** Every clip is bound to the end of the clip before it at the same place (its last frame and each person's latest approved angle) and to the stills of its own setups, and to nothing older; another day with other outfits takes the people-free still, every story element has its own reference, and the states at every cut are written in plan.json "states" (process.md 3 and 6; scene_check.py pre checks). [drama-ad stage 6, L42, L55, s16, L143, L296, L365, L421, L442, L444, L446, L468]
- **R24.** Products exactly as their reference: the front side and whole label to the camera, real size, the same size in every shot, the right flavour; the only cup is the silver cup, visible coffee is dark brown-black unless the brief calls it a creamy latte (flagged at stage 1), and every held drink has its real size named (product_and_policy.md 3; preflight's policy lines). [s13, product_and_policy, L164, L197, L258, L310]
- **R37.** Every product on screen is locked: its reference attached, its lock line word for word in KEY PROP, the hold restated in every row it is held, the five-digit hand line, no look-alike objects; a wrong product is fixed from an edited first frame (product_and_policy.md 3, Product locks; preflight checks). [colleague's locks.md, L163]
- **R40.** Our own prompt lines name the state we want, never a negated action ("the full glasses stay untouched on the table", not "nobody drinks"); tested exceptions stay, and a team template line changes only through an overrides.md entry (craft.md 6; preflight checks). [L166]

### Checks (stage 7)
- **R25.** After every clip: voice_check.py and subs_11_check.py, every subtitle and every speaker's face inside 1:1 and 4:5 (crop_check.py; a speaker's eyes or chin outside is a visual fail), and each speaker's loudness measured (craft.md 8; overrides.md O18). A face too high for 1:1 is prevented in the prompt (HEADROOM block, craft.md 3) and repaired by regenerating the shot, never by moving the picture down and filling the top. [s6, s7, L36, L38, L238, L241, L493]
- **R26.** Review every clip craft by craft and freeze every hit: the pain reads in one second with the sound off. A stoic face at a hit is a visual fail, and so are tears where the moment does not earn them (craft.md 8). [s15, s19, L80, L87, L490]
- **R27.** Repair the cheapest way, in the start text's order: a cut, the word rebuilt from the speaker's own sounds in the same clip, a silent insert, a patch clip, a rewritten line once the editor approves it, a whole take last; never ElevenLabs or take audio over a generated mouth, and the editor sees the place before any paid fix. A fault in the picture (a wrong, floating or missing object) is fixed in the reference and that part regenerated, never painted, composited or inpainted into the shot (process.md 8; overrides.md O11). [s12, L59, product_and_policy 6, L130, L132, L134, L168, L186, L187, L189, L203, L205, L209, L248, L259, L363, L290, L497]
- **R45.** The voice in a finished clip meets R14: one voice chain per ad, and every ad starts on "restore" (the clip's own voice brought back to studio quality from its raw sound by voice_restore.py, free, no compressor; the editor's default since 2026-12-28); only the editor's ear changes it for an ad, on the pilot's listening file (plan.json "voice_chain"; C20_OMA_DE took "clean", L611; C20_JACKET_EN took "raw", HappyWan's own sound with one gain and nothing laid under it, raw_sound.py: send the pilot both ways, finished and raw). On "raw" the lines of this rule about the bed, the own sounds and the score do not run: each clip carries its own room, and what the ear chose stays, with the joins between clips read for a jump of the room. No hiss between the words in the voice, the own sounds or the bed (intercut.py WARN hiss in a cut, finish_wan.sh WARN hiss bed in every review copy, roughcut.py WARN hiss cut on every rough cut: an edit list's room level is not the plan's), the scene's bed, built from the clips' own sound (R42), laid clean after it, no clip reviewed dry, and its score read before the editor hears it (voice_score.py, 7.0 or more); finish_wan.sh does it all, and the editor listens on headphones (process.md 7, Voice chain; overrides.md O12). The whole cut is read once more before a final goes out: the accent, every line in its own speaker's voice, one tone per speaker, a room in every place (accent_check.py, voice_who.py, voice_even.py, room_gaps.py; process.md 7). [L604, L606, L609, L322, L339, L351, L366, L396, L401, L407, L408, L435, L453, L454, L665, L666, L683, L686, L688]
- **R28.** After every batch run continuity_pair.py and fill the continuity sheet (blocking_template.md 7). [s17]
- **R38.** State changes and movable props are planned in plan.json ("continuity", "props") and restated in every clip of their range; objects, leans and emotional beats continue across every cut, and every change is shown on screen by an action (process.md 6; preflight checks). [colleague's skill, L163, L200, L210, L256, L257, L264, L267, L467]

### Edit (stages 8 to 10)
- **R29.** The first 2 to 3 s carry the strongest moment with the main character: by default the story starts in order on the problem itself, its first line within 1.6 s, in a close first frame or a wide of at most 1 s in which the conflict reads; a cold open only when the strongest moment comes later, joined to the start with the ad's time-jump transition (R48), linked back within the first 25 percent and played again in full at its place in the story (craft.md 1 and 7, benchmark.md). [s8, L39, L50, L80, L159, L196, L499]
- **R30.** Cut for engagement without asking: trim silences and late speech starts, cut on words; never script words, never a line or a voice sped up or slowed down; only a single swapped word whose mouth is not on screen may be fitted to its slot (process.md 7 and 8). [s18, L82, L480]
- **R31.** Effects and music live in the edit, as the benchmark does them (craft.md 7, process.md 7, benchmark.md): one continuous music bed per act, warm and full also under the problem, about 20 dB under the voice, its cue or key changing only at the turn, the beats carried by swells of 3 to 8 dB in the wordless gaps, a low layer at the reframe and a swell that resolves under the last line; at most one or two booms in the whole ad, on the biggest threat or reveal, each kept only where the beat misses something without it (L670); a whoosh with a low hit only where the picture moves (a whip, a flash), the same each time, and nothing on hard cuts and dips; under the voices the sound of each place and each action is HappyWan's own, kept from the clips (R42), and the few designed accents come from the clips' own sound or drama-ad's sfx library; freezes and a punch-in only on the one or two strongest hits. Music is proposed with its source, priced and asked: a short sketch under the pilot, the full music after picture lock, with music_cues.json; ElevenLabs, for music or for a sound effect, only when the editor has agreed to it for that item (editor 2026-12-30; overrides.md O26). [s9, L40, L84, L192, L193, L199, L201, L208, L214, L323, L489, L502, L513, L670, L701]
- **R32.** No CTA video and no end card: the ad ends on its last clip (editor, 2026-12-09; overrides.md O15). [L10, L175]
- **R41.** Joins without flashes: every edit-list entry's first and last shot runs at least 1 s or is cut off whole, a cut on a shot change is frame exact, A to A across a join is a jump, and flash_check.py reports 0 shots under 12 frames (process.md 7, Joins and trims). [L121, L161, L162]
- **R33.** Every rough cut is built with scripts/roughcut.py and reviewed as its labelled copy; the three placement views only when the editor asks; in automatic mode a rough cut only at a milestone, and an approved cut is frozen (standing step 8, process.md 7; overrides.md O16). [s10, L27, L52, L183, L188, L191, L376, L382]
- **R39.** An untested technique is tried once as a cheap A/B pair on the test bench (two 4 to 6 s clips, about 1 USD, priced and asked) before it goes into a full clip; the result becomes a lesson (process.md 9, test_bench.py). [L166]
- **R48.** One transition grammar per ad, chosen at stage 1 in plan.json "transitions" (device, meaning, length, sound): at most two devices, every repeat identical. Inside a scene hard cuts; a new place at the same time is a hard cut on an exit or an entrance with the new place's sound starting on the cut; a time jump is one short dip or light flash with its time card, the music running through it; a change of act or world is a dip of 0.33 s out, 4 black frames and about 0.5 s in, the sound leading by 0.3 to 2.5 s and a low hit on the first frame after (craft.md 7; overrides.md O24; arc_sheet.py measures every dip). [editor 2026-12-21, L500]
- **R49.** A shot changes where that underlines an action or a feeling, never only for the rhythm, and each shot is used once in the ad (craft.md 7). Rhythm as the benchmark, measured per section on every rough cut (arc_sheet.py --sections): median shots of 1.3 to 2.3 s in a conflict, 2.5 to 3.7 s in dialogue, 2 to 4 s a day in a montage and 2 s or less in the payoff, with one hold of 6 to 10 s on the key line of the turn carried by a slow push-in or a walk; a speaker change cut 0.05 to 0.3 s after the last word and the next line 0.1 to 0.4 s after the cut; a wordless beat of 2 to 5 s on a face at every turn and after the strongest hit, the music up 3 to 8 dB (craft.md 7, process.md 7; overrides.md O25). [editor 2026-12-21, L501, L420, L545]
- **R50.** Every cut gets one finishing pass: one grade (craft.md 4, Finishing grade: a warm bias, lifted blacks, highlights rolled off with no clipped face or window, the arc carried by brightness, the shots of one scene matched within about 12 brightness and 10 warmth unless the light motivates it) and no hole in the sound (no 10 s window more than 6 LU under the cut except a planned silence, read on the joined cut, process.md 7 Levels); arc_sheet.py prints the MATCH and LEVEL lines. Before a final goes out, every word heard has its caption on screen while it is spoken, inside 1:1 (caps_voice.py or caps_check.py; tools.md, Captions against the words heard); no word is said twice (said_twice.py on the voice layer) and no insert stands still (repeat_check.py, STILL). [editor 2026-12-21, L502, L503, L519, L544]

### Money and workflow (stage 0, and they hold from then on)
- **R34.** First action: name the chat exactly as the Command Center task; then work in automatic mode without creative approvals (the price is still asked), keep updates short, end each with a highlighted block of only what changes the editor's decisions, and name characters by role first (Wife_Emma) (overrides.md O17). [L88, L14, L96, L261]
- **R42.** Every Comfy call goes through Command Center after the start check of the repo CLAUDE.md (no 200: generate nothing, say so in one sentence): the task's house comfy.py for everything it makes, scripts/cc_comfy.py with TD_TASK for a body it cannot express; every new ad on HappyWan unless it is the Muse 2.0 test agreed with Maša, an ad kept on the model it started on; HappyWan makes the whole scene natively, its voices and its sound included, because one generation that carries the whole scene understands its context best, and another tool (ElevenLabs) comes in only as an exception the editor agrees to item by item (editor 2026-12-30; R14, R31); ask how (lip sync or voiceover, which model) with the price before each step (process.md 10, models.md; overrides.md O1, O2, O26). [L172, L177, L207, L216, L338, L469, L281, L286, L492, L701]
- **R43.** Animated dramas (a 3D animated brief, winner or file name) keep every rule of this skill and drama-ad; only their style words, character recipe and location masters follow reference/animated.md. Photoreal ads ignore that file. [L212, L216, editor 2026-12-11]
- **R35.** Quality comes before the budget (editor, L110): going over is allowed when it buys quality, said the moment the project reaches it; price every job from its real body with billed figures (process.md 1, models.md), give the estimated total at the brief, never raise the budget upfront, and at the router's budget stop continue with --over-budget only after a yes; ask again when a re-check differs. [L3, L4, L12]

The team skill already covers: price and ask before every generation, 480p only, 2 regenerations per reason,
subtitles show the script words, and a remix never takes the reference's people, brand, logos or text.

## Standing steps (on top of drama-ad, in every ad)
1. **Name the chat, then load** (stage 0). First action in every ad chat, new or resumed: set the title to the Command Center
   task name exactly (for example `PACK 30.5 S7 C-MOM / Cortisol belly · DE`; from td_tasks or td_task "title", or ask
   the editor). In the Claude app use the session title tool (`set_session_title`, session "self"); without one, ask
   the editor to rename the chat. One chat per ad; the project folder keeps its `<AD_CODE>_<LANG>` name. Then read
   this SKILL.md, run `$L show workflow` (R34) and the Command Center start check from the repo CLAUDE.md (R42). Say
   in the first message what kind of job the task is (R51).
2. **Lessons in, lessons out** (every stage). Before each stage, and again after a context summary, run
   `python3 "<this skill's folder>/scripts/stage.py" <stage number>`: one card with the team's stage text (replaced
   lines marked), our steps and rules for the stage, the sections to open and its lessons, confirmed first. Open only
   the sections the card names. Right after an editor decision, a regeneration that fixed something, a failed check
   likely to repeat, an approved pilot or a cost fact, run `$L add` (Lessons below), but only when the rulebook does not
   already say it; a tool trick or a script bug goes into reference/tools.md under its script instead. Candidates are
   followed too; when one drives a visible decision, say so in one line.
3. **Script pass** (stage 1). Map every brief beat and VO onto its shot (R2). Run hook_pick.py, fill the Drama /
   Context / Promise table in hook.md and record plan.json "hook" (R3, craft.md 1). Mark plan.json "hits" (R4), the one or two "tear_peaks" among them (R21) and the state changes in plan.json "continuity" (R38); emotion_check.py shows stretches without a swing (R36). Flag
   in one line each: risky claims, Meta scenes with their show-instead option, invented elements, urgency wording and
   a foreign currency (R1, R5, product_and_policy.md 4 and 6). Ask before any image, also in automatic mode. Map the
   script onto the benchmark's beats in plan.json "beats" (R47, reference/benchmark.md) and choose the ad's transitions
   in plan.json "transitions" (R48). Write plan.json "look" (R46, craft.md 9) and give the editor its thesis in one
   line with the flags.
4. **Plan each location before its stills** (stage 2, refined at stage 5 with the clip times). Write
   `blocking/<Lxx>.md` from blocking_template.md, the setups file through shot_spec.py and the Blender set through
   blender_set.py, and fix every WARN (R9, craft.md 3). Give every setup its lens and camera intention from the beat (a
   locked-off frame unless a move adds meaning; then a sideways one before a push-in to a close-up, with its end frame
   planned as a setup of its own), inside the ad's look (R44, R46, craft.md 3). Then play the scene once
   as a moving storyboard with the recorded lines (previs.py, free; process.md 4) and send it to the editor with the plan. Live adjustments in the editor's open Blender go through the `blender`
   plugin and are copied back into the setups file (process.md 4, Live Blender). Then the photoreal wide (outdoors one per
   direction) and every setup's background as a free crop of it with ref_crops.py; a paid still of its own only where the
   script warns or the shot needs more (R10, R23, process.md 3 and 4), and every story element's own reference image (R23). Check every still for object sense and logic before approving (R11 to R13).
5. **Voices and lines** (stages 3 and 4). No casting and no takes (R14, R16): write each character's voice in
   CHARACTERS by how it sounds, and each line in its row with how it is said (craft.md 5). Run emotion_check.py for the
   stretches without a swing (R36); preflight.py checks the delivery of every hit (R15). When a character's first
   speaking clip is approved by ear, cut that character's voice sample (process.md 7, Voice chain).
6. **Before every generation: scene check, preflight, price** (stage 6). First the job brief (R51): the whole brief at
   the top of the first price of the ad and of the chat, its first line at the top of every later price. Before the
   pilot and every regeneration open craft.md section 6 for the problem at hand. Write the prompt with SETUP and LIGHT lines, LAYOUT, timing, reaction
   rows and products as R18 to R24 say, plan.json "states" for the clip (R23) and "sound" for its place (R45). From the
   ad folder run `python3 "<this skill's folder>/scripts/scene_check.py" pre <clip_id>` and look at
   tmp/<clip_id>_setups.png (each setup's Blender view beside its still: same framing, same lens, the set built behind
   the person), then `python3 "<this skill's folder>/scripts/preflight.py" <clip_id> tmp/<clip_id>_t<k>.json`. Fix
   every WARN of both or say why it stays, then price (R17), with the clip's exact guide audio as an mp3 beside the price:
   the model copies its faults (R16). A changed prompt is shown whole, with one line on what
   changed. When a test from `test_bench.py list` fits a clip of this ad, offer it with its price next to the batch
   (R39, process.md 9).
7. **After every clip** (stage 7). First take the one-frame-a-second jumps out of a HappyWan raw clip (free, under a
   minute): `scripts/skip_smooth.py <raw> --sheet tmp/<clip_id>_skips.jpg`, look at the sheet and use `<raw>_smooth.mp4`
   from there on (L577, tools.md "Small jumps inside a shot"); a `WARN turn` of finish_wan.sh is taken out with `scripts/even_turn.py`. A HappyWan clip is finished with `scripts/finish_wan.sh <clip_id> <raw> <first>
   <last> full` (R45: the voice brought back to studio quality, the end beat kept, the scene's bed on the review copy). It
   runs the subtitles and the voice, 1:1 subtitle, 1:1 face and speech checks (R25), rates how good the voice sounds (a
   WARN voice is repaired before the editor hears it) and ends with `scene_check.py clip`: the length, the first
   and the last shot at least 1 s (R41), speech naturalness against the takes, the people in every shot against its SETUP
   (people_check.py, L485), the camera floating in a held shot (float_check.py, L631: lock it with the steady_shots.py line
   it prints before the cut) and dead air (L453); open the sheet of its LOOK line: the place behind the people beside the
   earlier shots of the same SETUP (same_setup.py, L675). Every LISTEN line is
   played to the editor beside its take. Review craft by craft with every hit frozen (R26, craft.md 8); run
   focus_check.py on every focus pull and tick the QA list in product_and_policy.md. Repair the cheapest way, never with
   ElevenLabs audio over a generated mouth (R27, process.md 8).
8. **After every batch: the scene in sequence** (stages 7 to 9). Before the editor sees a new clip run
   `scene_check.py seq <the scene's clip ids in story order>`: the approved and the new clips with their beds as one
   file, a sheet of every shot's first and last frame, flashes, the same setup across a join, the framing where a clip continues the last shot
   (join_match.py repairs it free, L488), dead air and loudness.
   Look at the sheet for sides, eyelines, hands, props, wardrobe and what stands behind each person (for a whole cut
   `same_setup.py` with no name: a sheet per place, SETUP by SETUP, L675); listen to the
   sequence twice on headphones, without picture (a street or a dub?) and with it (are the reactions and hits long
   enough?); then send the sequence, not single clips. Run continuity_pair.py and fill the continuity sheet (R28).
   Build each rough cut with
   `python3 "<this skill's folder>/scripts/roughcut.py" edl.json out/<AD_CODE>_RoughCut_v<n>.mp4` (R33): it assembles
   frame-exact, checks flash frames and sync at every join, writes the labelled copy `..._oznake.mp4` (clip id and the
   time inside the clip, top left) and opens that copy in QuickTime, in front (images: Preview); check that its window
   is visible, and close it before overwriting the file. Do not build or open
   the web placement player; make the three views (9:16, 4:5, 1:1) only when the editor explicitly asks for them.
   Also send the file when the editor may be on another device. Then
   `python3 "<this skill's folder>/scripts/arc_sheet.py" out/<AD_CODE>_RoughCut_v<n>.mp4 --turn <seconds> --sections
   <the start of each section of plan.json "beats">` and read its sheet against the look with the sound off (R46,
   craft.md 9), then its PACE, DIP, MATCH and LEVEL lines against R48 to R50.
9. **Edit for hook and hold** (stages 8 to 10). Build the hook in the edit: the strongest moment in the first 2 to 3
   s, in story order unless a later moment is stronger (R29, craft.md 1 and 7). Make the engagement cut without asking,
   to the benchmark's rhythm (R30, R49, process.md 7). Lay the ad's few accents by R31's
   budget (at most two booms, the transition sounds of R48) from the clips' own sound or drama-ad's sfx library, an
   el_sfx.py sound only on the editor's yes, then the finishing pass (R50). Coffee 2.0
   ends on its last clip, without a CTA video (R32). Music after picture lock, its source proposed, priced and asked first (R31). Say in one line what hook you built.
   When the editor says a voice is not okay at any of these stages, read voice_score.py for the clip first: a clip with an
   older voice chain is finished with "restore" (free); one that has it already goes to the editor with a proposal, a
   cleaner pass in Auphonic on the voices layer, and waits for the answer (R45).
10. **End of the ad** (stage 10). In drama-ad stage 10, before the report, go through every regeneration, word swap and editor
    answer of this ad and make sure each one that taught something is a lesson. List the added or confirmed ids in
    report.md under "Lessons", tell the editor how many in one line, and end with the highlighted summary (R34). Before the
    last router.py report run house_costs.py, or the clips of the house comfy.py are missing in it (tools.md, report.md and costs).
    Then fold this ad's confirmed lessons into the rulebook or a file and retire them as merged (Lessons below), and
    move tool notes into reference/tools.md: at the end of every ad, not every second one (editor 2026-12-18).

When the editor asks to add a standing step ("dopiši v naš skill", "add this to our skill"), add it here and record it
as a confirmed lesson with their words.

## What to read when
| When | Read |
|---|---|
| Stage 0 | this SKILL.md, `$L show workflow`, the Command Center start check; process.md 10 and models.md 1 before the first generation |
| Stage 1 (script) | `$L show script`; product_and_policy.md 1, 4 and 6; craft.md 1 (hook pick), 5 (hits) and 9 (the look); benchmark.md (the beats, R47) |
| Stage 2 (sheets, stills) | `$L show characters`, `$L show locations`; craft.md 2 and 3; blocking_template.md; process.md 3 and 4; set_example.json |
| Stages 3 and 4 (voices, takes) | `$L show voices`, `$L show dialogue`; craft.md 5 |
| Stage 5 (scene plan) | `$L show scenes`; craft.md 1 (first second), 3, 4, 7 and 9; process.md 6; benchmark.md |
| Stage 6 (prompts) | `$L show prompts`; craft.md 5 and 6; models.md (the section of the ad's model); product_and_policy.md 3 to 5; process.md 9 (test bench) |
| Stage 7 (checks) | `$L show qa`; craft.md 8; the QA list in product_and_policy.md |
| Stages 8 to 10 (edit) | `$L show edit`; craft.md 4 (finishing grade), 7 and 9 (reading the cut); process.md 7; benchmark.md; at stage 10 also tools.md (The final and its package) |
| A reference video | `$L show reference`; process.md 5 |
| An animated (3D) ad | reference/animated.md before stage 2, then at stages 2, 5 and 6 |
| Costs, a tool fails | `$L show costs`, `$L show tools`; process.md 1 (costs); tools.md (the tool's section) |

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
  the template; a cost or time fact. Not lessons: a tool trick or a script bug (it goes into reference/tools.md under
  its script), one-off facts of this ad, anything the rulebook, overrides.md or the checklists already say, untested
  guesses.
- **Command:** `$L add <stage> "<rule>" "<why>" "<evidence>" --ad <AD_CODE> [--confirmed]`: a rule general enough
  for another ad, why = the consequence it prevents, evidence = clip, take, what happened. English, short, no em dashes.
- **Duplicates:** a near-identical rule counts as a sighting; a candidate seen in two ads is promoted. A somewhat
  similar rule stops: use `$L seen <id> "<evidence>" --ad <AD_CODE>`, or repeat the add with `--new`. The script does
  not check the rulebook or retired lessons, so check the rulebook first. Also `$L confirm <id> "<their words>"`,
  `$L edit <id> "<new rule>"`, `$L retire <id> "<reason>"`; never delete.
- **Lifecycle:** candidate > confirmed > folded into the rulebook or a file at the end of the ad (step 10) > retired as "merged into R<n>"
  or "merged into <file> section <n>". An editor decision is retired only after its content is in the rulebook or a file.
