#!/usr/bin/env python3
"""Lint of our own skill: does every pointer in drama-lessons still point at something?

    python3 scripts/lint_skill.py [--info]

Checks SKILL.md, the reference files, CLAUDE.md and docs/ against the files themselves:
  rules     the number the rulebook claims, every R<n> that is named, every rule under a stage heading
  lessons   every L<n> that is named exists in lessons.json
  scripts   every script that is named exists (ours, the team's, or the repo's)
  sections  every "craft.md 3" / "process.md 7" names a section that exists
  tests     every T<nn> exists in test_bench.json
  stages    stage.py finds a standing step and a reading row for every stage 0 to 10
  overrides every team line quoted in reference/overrides.md still exists word for word in the team's file (a new team
            version changed it: review the entry), every entry has We and Who, ids are unique
Prints WARN lines and "LINT n WARNING(S)", or "LINT OK". --info also lists our scripts that no rule, file or lesson
names (docs/INDEX.md is then the only way to find them). save_lessons.sh runs it before every save and shows the
WARN lines; it never stops a save.
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, ".claude", "skills", "drama-lessons")
rd = lambda p: open(p, encoding="utf-8").read()
docs = {os.path.relpath(p, ROOT): rd(p) for p in [os.path.join(S, "SKILL.md")] + sorted(glob.glob(os.path.join(S, "reference", "*.md")))
        + [os.path.join(ROOT, "CLAUDE.md")] + sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))) if not p.endswith("INDEX.md")}
skill = rd(os.path.join(S, "SKILL.md"))
lessons = json.load(open(os.path.join(S, "lessons.json"), encoding="utf-8"))["lessons"]
warn = []
W = lambda kind, msg: warn.append(f"WARN {kind:8s} {msg}")

# ---- rules ------------------------------------------------------------------------------------------
defined = re.findall(r"^- \*\*R(\d+)\.\*\*", skill, re.M)
m = re.search(r"These (\d+) rules", skill)
if m and int(m.group(1)) != len(defined): W("rules", f"the rulebook says {m.group(1)} rules but defines {len(defined)}")
for r in sorted({x for x in defined if defined.count(x) > 1}, key=int): W("rules", f"R{r} is defined twice")
for p, t in docs.items():
    bad = sorted({r for r in re.findall(r"\bR(\d+)\b", t) if r not in defined}, key=int)
    if bad: W("rules", f"{p} names {', '.join('R' + r for r in bad)}: not in the rulebook")
book = re.search(r"^## Core rulebook\n(.*?)(?=^## )", skill, re.M | re.S)
for head in re.findall(r"^### (.+)$", book.group(1) if book else "", re.M):
    if not re.search(r"\(stages? \d", head): W("rules", f"rulebook heading '{head}' names no stage: stage.py cannot place its rules")

# ---- the lesson store itself ------------------------------------------------------------------------
store = json.load(open(os.path.join(S, "lessons.json"), encoding="utf-8"))
allids = [l["id"] for l in lessons]
for x in sorted({x for x in allids if allids.count(x) > 1}): W("store", f"L{x} is stored twice: lessons were glued together by a line merge")
if allids and store.get("next_id", 0) <= max(allids): W("store", f"next_id {store.get('next_id')} is not above the highest id L{max(allids)}")
for l in lessons:
    for k in ("id", "stage", "rule", "why", "status", "seen", "evidence"):
        if k not in l: W("store", f"L{l.get('id')} has no '{k}'")
    for e in l.get("evidence", []):
        if isinstance(e, dict) and e.get("ad") and e["ad"] not in l.get("ads", []) and not str(e.get("text", "")).startswith("note: "): W("store", f"L{l['id']}: evidence from {e['ad']} but the ad is not in its ads")

# ---- lessons ----------------------------------------------------------------------------------------
ids = {l["id"] for l in lessons}
for p, t in docs.items():
    bad = sorted({int(x) for x in re.findall(r"\bL(\d+)\b", t)} - ids)
    if bad: W("lessons", f"{p} names {', '.join('L%d' % x for x in bad)}: not in lessons.json")

# ---- scripts ----------------------------------------------------------------------------------------
have = set()
for d in (glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "scripts")) + [os.path.join(ROOT, "scripts")]
          + glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "scripts", "examples"))):   # archive/ is retired: not counted
    have |= set(os.listdir(d))
GIVEN = {"comfy.py"}                      # downloaded per task from Command Center, never in the repo
named = {}
for p, t in docs.items():
    for x in re.findall(r"\b([A-Za-z0-9_]+\.(?:py|sh))\b", t): named.setdefault(x, p)
for x, p in sorted(named.items()):
    if x not in have and x not in GIVEN: W("scripts", f"{p} names {x}: no such script")
ours = {x for x in os.listdir(os.path.join(S, "scripts")) if x.endswith((".py", ".sh"))}
lesson_text = " ".join(l["rule"] for l in lessons if l["status"] != "retired")
imported = {m + ".py" for x in ours if x.endswith(".py")
            for m in re.findall(r"^\s*(?:from|import)\s+(\w+)", rd(os.path.join(S, "scripts", x)), re.M)}   # a module other scripts use
unnamed = sorted(x for x in ours if x not in named and x not in lesson_text and x not in imported)

# ---- sections ---------------------------------------------------------------------------------------
for f in ("craft", "process", "product_and_policy", "blocking_template", "animated", "models"):
    path = os.path.join(S, "reference", f + ".md")
    if not os.path.exists(path): continue
    secs = set(re.findall(r"^## (\d+)\.", rd(path), re.M))
    for p, t in docs.items():
        for m_ in re.finditer(re.escape(f) + r"\.md((?: sections?)? \d+(?:(?:, | and | to | or )\d+)*)", t):
            nums = re.findall(r"\d+", m_.group(1))
            if " to " in m_.group(1) and len(nums) >= 2: nums = [str(i) for i in range(int(nums[0]), int(nums[-1]) + 1)]
            bad = sorted(set(nums) - secs, key=int)
            if bad: W("sections", f"{p} names {f}.md {', '.join(bad)}: no such section")

# ---- tests ------------------------------------------------------------------------------------------
tb = json.load(open(os.path.join(S, "reference", "test_bench.json"), encoding="utf-8"))
tids = {x["id"] for x in (tb if isinstance(tb, list) else tb.get("tests", []))}
for p, t in docs.items():
    bad = sorted({"T" + x for x in re.findall(r"\bT(\d\d)\b", t)} - tids)
    if bad: W("tests", f"{p} names {', '.join(bad)}: not in test_bench.json")

# ---- stages: the stage card finds its parts ----------------------------------------------------------
for n in range(11):
    r = subprocess.run([sys.executable, os.path.join(S, "scripts", "stage.py"), str(n), "--no-lessons"], capture_output=True, text=True, cwd=ROOT)
    if r.returncode: W("stages", f"stage.py {n} fails: {r.stderr.strip().splitlines()[-1][:120] if r.stderr.strip() else 'no output'}"); continue
    steps = re.search(r"^STEPS\n(.*?)^RULES", r.stdout, re.M | re.S)
    if not steps or len(re.findall(r"^\d+\. ", steps.group(1), re.M)) < 2: W("stages", f"stage {n}: no standing step of its own (only 'every stage'): tag a step with (stage {n})")
    if not re.search(r"^READ   \S", r.stdout, re.M): W("stages", f"stage {n}: no row in 'What to read when'")

# ---- overrides: the team lines we replace still exist ------------------------------------------------
op = os.path.join(S, "reference", "overrides.md")
if os.path.exists(op):
    nt = lambda t: re.sub(r"\s+", " ", t.replace("**", "")).strip()
    ids_o = []
    for m in re.finditer(r"^## (O\d+)\. (.+?) \((stages? [^)]*)\)\n(.*?)(?=^## |\Z)", rd(op), re.M | re.S):
        oid, body = m.group(1), m.group(4); ids_o.append(oid)
        team = re.findall(r'^- Team: `([^`]+)` "(.+)"$', body, re.M)
        if not team: W("override", f"{oid} quotes no team line")
        if not re.search(r"^- We: \S", body, re.M): W("override", f"{oid} has no '- We:' line")
        if not re.search(r"^- Who: \S", body, re.M): W("override", f"{oid} has no '- Who:' line")
        for f, words in team:
            tf = os.path.join(ROOT, ".claude", "skills", f)
            if not os.path.exists(tf): W("override", f"{oid}: {f} does not exist"); continue
            if nt(words) not in nt(rd(tf)): W("override", f"{oid}: the team line is no longer in {f}: \"{words[:60]}\" (a new team version: review the entry)")
    for x in sorted({x for x in ids_o if ids_o.count(x) > 1}): W("override", f"{x} is used twice")

if "--info" in sys.argv and unnamed:
    print(f"INFO {len(unnamed)} of our scripts are named by no rule, file or active lesson (find them in docs/INDEX.md): " + ", ".join(unnamed))
print("\n".join(warn) if warn else "", end="\n" if warn else "")
print(f"LINT {len(warn)} WARNING(S)" if warn else "LINT OK")
