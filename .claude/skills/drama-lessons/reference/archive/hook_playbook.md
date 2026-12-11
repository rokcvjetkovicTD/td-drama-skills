# Hook playbook: picking the opening line and building the first second

Source: the team workshop "Hook Maxxing" (editors and AICC, data PACK 24+, ST1 and ST2, 6 Oct to 4 Nov 2026),
added 4 Dec 2026. The headline numbers are also in `directing_craft.md` section 1; this file is the procedure.
Use it at stage 1 (after reading the script), at stage 5 (scene plan of the opening clip) and before the pilot.
The script's words never change (L1); what we choose is which complete script sentence opens the ad and what the
first second shows (standing step 8).

## 1. What the data says
- Hook rate = 3-second views / impressions (of 100 who see the ad, how many still watch at 3 s).
- A typical ad with a 50 to 55 percent hook sells almost 3 times more than one with 25 to 30 percent (median 16 vs 6
  purchases). With a hook of 50 percent or more, 1 in 6 ads is a big winner (100+ purchases); under 30 percent,
  1 in 6 sells nothing. The link is weak for one ad and clear across many.
- A high hook is not a winner yet: the same script with three intros (I1 37.2, I2 48.5, I3 14.3 percent) sold nothing
  in all three, because the middle did not hold. Hook and hold go together (directing_craft section 1).

## 2. What a strong opening line does
Pack drama, context and promise into one or two short sentences:
- Drama: a person, a conflict, a shock, something wrong right now.
- Context: who, where, what, the whole situation in one line.
- Promise: a reason to stay, an answer is coming.

Our winners right now (purchases, hook rate):
| Line | Why it works |
|---|---|
| "My sister is getting married in June, to my ex-husband. And I am invited." (Drama, 351, 41.8%) | relationship betrayal and a twist in 10 words, then a sting |
| "His new girlfriend walked into my living room for my son's 8th birthday. Skinny jeans. Perfect smile. 25 years old." (333, 45.6%) | rival, place and occasion at once, then short sharp details |
| "The woman I work for handed me a bin bag full of designer clothes, worth more than my car." (189, 49.7%) | a humiliation and a status gap in one picture |
| "My wife moved out. She took the kids and told me I had let myself go. Four months later, she wanted back in." (64, 44.1%) | loss, insult and a reversal promised |
| "My girlfriend's son told his teacher: 'This is my dad.' I raised him since he was 3." (54, 43.8%) | an emotional reveal in a quote |
| "Korean women eat rice three times a day and still don't get the belly. After a year in Seoul, I know why." (75, 41.8%) | a surprise plus a promise |
| "How the Soviets killed men's testosterone, explained like you're five." | a villain, a big topic made simple, a question |

What loses:
| Line | Problem |
|---|---|
| I3: "2,500 years ago, a Greek historian wrote down a flat-stomach routine so effective ..." (14.3%) | a reading task: 25 words before you know why to care |
| "Your beer belly. Your puffy face. Your broken sleep. That's not ageing ..." (21.0%) | a list of body faults aimed at the viewer, no person, no story |
| "A study revealed what a few evening beers do to your face every single morning." (23.9%) | abstract authority, nobody in conflict |
| "Been married thirty years, and I cannot even remember the last time we had sex. We have been sleeping in separate beds ..." (24.6%) | slow backstory, 34 words, the picture shows only a sad face |
| I1 vs I2: "... would horrify you" (37.2%) vs "women have done terrible things ..." (48.5%) | the shorter line with the shock up front wins |

Rules for picking:
- The first sentence is short (about 15 words or fewer) and carries a person and a conflict or a surprise. Over 20
  words before the point is a reading task.
- First person and a relationship (sister, ex, wife, son, boss, mother-in-law) beat second-person body lists,
  studies and history.
- Short sharp follow-ups ("Skinny jeans. Perfect smile. 25 years old.") keep the tension.
- No body-fault list as the opening (it is weak and a Meta risk, product_and_policy section 4).

## 3. Hook pick at stage 1
Run `python3 "<this skill's folder>/scripts/hook_pick.py"` from the ad folder after `parse_script.py`. It lists every
complete sentence of the script with its line, speaker, word count and position, shortest strong candidates first,
and writes `hook.md` with an empty Drama / Context / Promise table. Fill the table for the top candidates (the brief's
own hook line first, L34), pick the line with the most of the three in the fewest words, and write in one line which
line opens the ad and why. Record the choice in `plan.json` as `"hook": {"clip": "<clip id>", "line": <n>,
"sentence": "<the exact words>"}`. If the brief's hook line is weak by these rules, keep it only if the brief demands
it, and say so.

## 4. The first second
What the winners' first frames show:
- The hook line's key object or situation, literally and at once: the wedding invitation in her hands; the "8"
  balloons at the front door; the employer handing over the bin bag; the wife with a suitcase and the kids, the
  husband behind; the bowl of rice.
- The people are large in the frame. Take 1 of the libido hook (wide, the couple small behind the narrator, "you
  have to look for the problem") lost to take 2 (close on the couple: he touches her, she turns away: the problem
  reads in the first second).
What the weak first frames show: a neutral smiling portrait that contradicts the line, an abstract room of screens,
a sad face without the situation.
Rules:
- First shot: MCU or CU of the conflict, or a close INSERT of the story object (the invitation, the photo, the bag),
  or a two-shot where both people of the conflict fill the frame. A wide shot only if every key element reads at once
  with the people large in frame.
- The main character is in the first shot or the second (hold: character from frame one).
- The action of the line happens in the first second (he reaches, she turns away; the bag changes hands), not after
  a walk-in.
- Subtitles are on from the first word (team subtitles; the hook is read by silent viewers).
- preflight.py checks the opening clip: the first row's setup size, the main character in the first row, and the
  first spoken sentence's length.

## 5. Take 1, take 2: the one regeneration worth asking for
The team improves hooks in micro-iterations: make take 1, watch it, make a better take 2. For us every take costs
(Money rules, L22), so first get take 1 right with section 4 and the preflight. Then watch the first second of the
pilot as a viewer: if the problem does not read in that second, the fix is almost always a closer, clearer first frame.
Try the edit first (start on a later, closer moment of the clip; a cold open from a closer shot, L50); if the edit
cannot do it, propose a regeneration of the opening shot with its price.

## 6. When an ad's numbers come back
If the editor shares a hook rate: under about 25 to 30 percent, fix the first 3 seconds first (another opening
sentence from the script, a closer first frame, the conflict in the first second) before touching anything else.
A high hook with few buyers points at the hold: check the three consistencies (directing_craft section 1).
Record what was changed and the new number as a lesson.
