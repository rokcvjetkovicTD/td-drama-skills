# Map: how the skills fit together

```
CLAUDE.md (start check, ownership, how to save)        ← read every session
   │
   ├─ drama-lessons/SKILL.md   (ours)   "What wins", "Think in this order", rulebook, standing steps 1-10,
   │     │                              "What to read when"
   │     ├─ scripts/stage.py <0..10> → one card per stage: steps, rules, reading list, lessons (read live)
   │     ├─ scripts/lesson.py → lessons.json (source) → lessons.md (readable copy)
   │     ├─ reference/overrides.md: every team line we replace (quote, what we do, who, when)
   │     ├─ reference/models.md: what depends on the video model; reference/tools.md: notes by script
   │     ├─ reference/benchmark.md: the five reference dramas every ad is cut towards (R47 to R50)
   │     ├─ reference/craft.md, process.md, product_and_policy.md, blocking_template.md
   │     └─ scripts/*.py (checks and repairs on top of drama-ad; they import drama-ad/scripts as a sibling)
   │
   ├─ drama-ad/SKILL.md        (team)   stages 0-10, modes, money, Never list
   │     ├─ reference/  decision_log, checklists, standing_rules, seedance template, router_generation ...
   │     ├─ scripts/    parse_script, el_dialogue, qa_gate, wordpatch, assemble, finish_clip.sh ...
   │     └─ assets/     fonts, face model, sfx library, approved examples
   │
   └─ comfy-router/SKILL.md    (team)   every generation: router.py with TD_TASK=<task>, prices, budget stop
```

## Flow of one ad
| Stage (drama-ad) | Our standing step (drama-lessons) | Generation |
|---|---|---|
| 0 setup and resume | 1 name the chat, `$L show`, Command Center check | none |
| 1 script | 3 script pass, hook pick, the ad's look (R46) | none |
| 2 characters, locations | 4 plan each location before its stills | images via comfy-router |
| 3-4 voices, takes | 5 takes carry the emotion | ElevenLabs |
| 5 scene plan | 4 (refined) | none |
| 6 generate | 6 toolbox and preflight | clips via comfy-router / cc_comfy.py |
| 7 check every clip | 7 voice_check, subs_11_check | repairs first, regenerations capped |
| 8-9 edit, deliver | 8 rough cut and arc sheet, 9 hook and hold | sfx |
| 10 finish | 10 every lesson saved, report "Lessons" | none |

Step 2 of the standing steps ("lessons in, lessons out") runs at every stage: `stage.py <n>` prints the stage's
card, and every `lesson.py` change is followed by `scripts/save_lessons.sh` (CLAUDE.md, section 3).

## How a decision is made
1. This session: the editor's message in the chat, then Command Center's start text of the day.
2. "What wins" at the top of `drama-lessons/SKILL.md` (the only place that defines it): by area, with
   `reference/overrides.md` naming every team line we replace.
3. "Think in this order" in the same file: the beat, the limits, who decides, the ad's look, a closed vocabulary,
   nothing extra, proof, keep it.

`scripts/lint_skill.py` checks that every rule, lesson, script, section and test the skill names still exists.

To find a single file: `docs/INDEX.md` (generated).
