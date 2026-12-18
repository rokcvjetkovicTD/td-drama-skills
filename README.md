# Tasty Dose: skilli za drame

En sam vir skillov, po katerih Claude dela drama oglase. Deluje enako v oblaku (claude.ai/code, okolje Default)
in na Macu: sejo odpreš **v tem repoju** in Claude sam naloži skille iz `.claude/skills/`.

| Mapa | Kaj je | Kdo ureja |
|---|---|---|
| `.claude/skills/drama-lessons/` | naš pravilnik, 10 stalnih korakov, lekcije iz drame v dramo | mi (Claude prek `lesson.py`) |
| `.claude/skills/drama-lessons/reference/overrides.md` | vsaka ekipna vrstica, ki jo zamenjamo: citat, kaj delamo, kdo in kdaj | mi |
| `.claude/skills/drama-lessons/reference/models.md` | kar je odvisno od video modela (HappyWan, Seedance): klic, vedenje, cena | mi |
| `.claude/skills/drama-lessons/reference/tools.md` | opombe o orodjih po skriptah (namesto lekcij o orodjih) | mi |
| `.claude/skills/drama-ad/` | ekipni skill: 10 faz drama oglasa | ekipa, tu samo kopija |
| `.claude/skills/comfy-router/` | ekipni skill: vse generacije prek Command Centra | ekipa, tu samo kopija |
| `CLAUDE.md` | navodila za AI: začetni check, kdo je lastnik česa, kako se shranjuje | |
| `docs/MAP.md` | kako se skilli povezujejo, faze oglasa | |
| `docs/INDEX.md` | vsaka datoteka z eno vrstico (generirano) | `scripts/build_index.py` |
| `docs/CONTINUITY.md` | kako lekcije pridejo na GitHub, posodobitev ekipnih skillov | |

## Kako ostane sledljivo
- Vsaka nova lekcija je svoj commit `lessons: <AD_CODE>: ...` (Claude ga naredi sam s `scripts/save_lessons.sh`).
- Kaj je naučila ena drama: `git log --grep <AD_CODE>`; zgodovina pravila: `git log --grep L176`.
- Če dve seji hkrati dodata lekcije, jih skripta združi sama po številki lekcije.
- Ekipne skille posodobiš z enim commitom: `scripts/sync_team_skills.sh <mapa z novo verzijo>`.
- `python3 scripts/lint_skill.py` preveri, da vse, na kar se naš skill sklicuje (pravila, lekcije, skripte, razdelki,
  testi), še obstaja; `save_lessons.sh` ga požene pred vsakim shranjevanjem.
- Kartica faze: `python3 .claude/skills/drama-lessons/scripts/stage.py <0..10>` izpiše korake, pravila, kaj brati in
  lekcije za eno fazo oglasa.

## Nastavitev okolja claude.ai/code (enkrat)
1. Repo `rokcvjetkovicTD/td-drama-skills` izbereš ob novi seji (gumb Repo; prej Connect GitHub). Če repo kdaj
   preseli v organizacijo: GitHub > Settings > Transfer, povezave se same preusmerijo.
   Setup script okolja (pred zadnjo vrstico `exit`):
   `[ -f td-drama-skills/scripts/setup.sh ] && bash td-drama-skills/scripts/setup.sh || true`
2. Network secrets: `command-center.tasty-dose.com` (TD ključ) in `api.elevenlabs.io`.
3. Allowed domains: `command-center.tasty-dose.com`, `api.elevenlabs.io`, `huggingface.co`, `*.huggingface.co`,
   `*.hf.co`, `pypi.org`, `files.pythonhosted.org`, `github.com`.
4. Push na `main` dela brez posebne nastavitve: GitHub proxy okolja ne omejuje vej, `main` ni zaščiten. Če ga kdaj
   zaščitiš (branch protection), `save_lessons.sh` pusha na vejo `lessons/<AD_CODE>` in izpiše povezavo za merge.

## Na Macu
```
git clone https://github.com/rokcvjetkovicTD/td-drama-skills ~/Documents/td-drama-skills
```
Sejo Claude Code odpri v tej mapi. Stare kopije v `~/.claude/skills/` (drama-ad, drama-lessons, comfy-router)
potem niso več potrebne.
