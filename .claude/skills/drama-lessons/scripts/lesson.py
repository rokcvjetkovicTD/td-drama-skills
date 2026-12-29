"""Lessons store for drama ads. Source: ../lessons.json; readable copy: ../lessons.md (rewritten on every change).

  python3 lesson.py show [stage]                       print the lessons (all, or one stage)
  python3 lesson.py add <stage> "<rule>" "<why>" "<evidence>" [--confirmed] [--ad <AD_CODE>]
        adds a lesson as candidate (or confirmed). If a very similar rule exists, it is not duplicated:
        that lesson gets one more sighting instead (and the new ad), and is promoted when seen in 2 ads.
        A rule that is only somewhat similar stops with the existing one shown: use `seen`, or repeat with --new.
  python3 lesson.py seen <id> "<evidence>" [--ad <AD_CODE>]   one more sighting of an existing lesson
  python3 lesson.py note <id> "<what happened>" [--ad <AD_CODE>]   evidence that is no sighting: the editor turned the result down, a try
        failed, a doubt. Nothing is counted or promoted; it is shown as the lesson's last evidence.
  python3 lesson.py confirm <id> "<editor's words>"   the editor confirmed it: status confirmed
  python3 lesson.py retire <id> "<reason>"            wrong or outdated: kept in the file, no longer shown as a rule
  python3 lesson.py edit <id> "<new rule>"            reword (keeps history)

<id> may carry the first words of the rule as a guard: L442:"Every set piece". The command then stops unless the
lesson's rule (or an earlier wording) contains those words. Every change prints the rule of the lesson it changed:
read it. An id is only a number: when save_lessons.sh renumbers this session's new lessons after main's ("L441 ->
L442"), the old number belongs to another session's lesson from then on, and a `seen` or `edit` on the old number
lands on that lesson (December 2026: the gate evidence on a kitchen-scales lesson, a cupboard rule over a street
lesson). Use the guard whenever the lesson was made in this session.

Stages: workflow, script, reference, characters, locations, voices, dialogue, scenes, prompts, qa, edit, costs, tools.
"""
import datetime, difflib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'lessons.json')
MD = os.path.join(HERE, '..', 'lessons.md')
STAGES = ["workflow", "script", "reference", "characters", "locations", "voices", "dialogue",
          "scenes", "prompts", "qa", "edit", "costs", "tools"]
TITLES = {"workflow": "Workflow and talking to the editor", "script": "Script", "reference": "Reference video (remix)",
          "characters": "Characters and sheets", "locations": "Locations", "voices": "Voices",
          "dialogue": "Dialogue takes", "scenes": "Scene plan", "prompts": "Seedance prompts",
          "qa": "Checking clips (speech, picture, 4:5)", "edit": "Sound and edit", "costs": "Costs and budget",
          "tools": "Tools and downloads"}
today = datetime.date.today().isoformat()


def load():
    return json.load(open(SRC)) if os.path.exists(SRC) else {"next_id": 1, "lessons": []}


def save(d):
    json.dump(d, open(SRC, 'w'), ensure_ascii=False, indent=1)
    out = ["# Drama ad lessons", "",
           "Written by `scripts/lesson.py`; do not edit by hand. **Confirmed** = the editor said so or it held in 2 ads. "
           "*Candidate* = seen once: apply it, but say so when it drives a decision.", ""]
    for s in STAGES:
        rows = [l for l in d["lessons"] if l["stage"] == s and l["status"] != "retired"]
        if not rows: continue
        out.append(f"## {TITLES[s]}")
        for l in sorted(rows, key=lambda x: (x["status"] != "confirmed", x["id"])):
            tag = "**Confirmed**" if l["status"] == "confirmed" else "*Candidate*"
            ads = ", ".join(l.get("ads", [])) or "-"
            out.append(f"- [L{l['id']}] {tag}: {l['rule']}  \n  Why: {l['why']}  \n  Seen {l['seen']}x ({ads}); last: {l['evidence'][-1]['text']}")
        out.append("")
    open(MD, 'w').write("\n".join(out))


def norm(t):
    return re.sub(r"[^a-z0-9äöüß ]", "", t.lower())


def words(t):
    return {w for w in norm(t).split() if len(w) > 3}


def similar(a, b):
    """max of character similarity and word overlap (shared words / words of the shorter rule)."""
    wa, wb = words(a), words(b)
    ov = len(wa & wb) / max(1, min(len(wa), len(wb)))
    return max(difflib.SequenceMatcher(None, norm(a), norm(b)).ratio(), ov)


def find(d, i):
    num, _, guard = str(i).partition(":")
    num = num.strip().lstrip("Ll")
    hits = [l for l in d["lessons"] if l["id"] == int(num)]
    if not hits: sys.exit(f"No lesson {num}")
    if len(hits) > 1: sys.exit(f"L{num} exists {len(hits)} times: the store is damaged; run scripts/lint_skill.py and tell the editor")
    l = hits[0]
    if guard and not any(norm(guard.strip()) in norm(t) for t in [l["rule"]] + l.get("history", [])):
        sys.exit(f"L{num} is not the lesson you mean: its rule is '{l['rule'][:140]}'. Find yours with lesson.py show.")
    return l


def head(l):
    return f"L{l['id']} ({l['stage']}): {l['rule'][:110]}{'...' if len(l['rule']) > 110 else ''}"


def opt(args, name):
    if name in args:
        k = args.index(name); v = args[k + 1]; del args[k:k + 2]; return v
    return None


def sighting(l, evidence, ad):
    l["seen"] += 1
    l["evidence"].append({"date": today, "ad": ad or "", "text": evidence})
    if ad and ad not in l.setdefault("ads", []): l["ads"].append(ad)
    if l["status"] == "candidate" and len(l.get("ads", [])) >= 2:
        l["status"] = "confirmed"; print(f"L{l['id']} promoted to confirmed (seen in 2 ads)")


args = sys.argv[1:]
if not args: print(__doc__); sys.exit()
cmd = args.pop(0); d = load()
if cmd == "show":
    st = args[0] if args else None
    for l in d["lessons"]:
        if l["status"] == "retired" or (st and l["stage"] != st): continue
        print(f"L{l['id']:<3} {l['stage']:10s} {l['status']:9s} {l['rule']}")
    sys.exit()
ad = opt(args, "--ad"); confirmed = "--confirmed" in args
args = [a for a in args if a not in ("--confirmed", "--new")]
if cmd == "add":
    stage, rule, why, ev = args[:4]
    if stage not in STAGES: sys.exit(f"Unknown stage {stage}. Use one of: {', '.join(STAGES)}")
    best, score = None, 0
    for l in d["lessons"]:
        if l["status"] == "retired" or l["stage"] != stage: continue
        s = similar(l["rule"], rule)
        if s > score: best, score = l, s
    if best and score >= 0.5 and score < 0.8 and "--new" not in sys.argv:
        sys.exit(f"Possibly the same as L{best['id']} ({score:.2f}): {best['rule']}\n"
                 f"  Same lesson: lesson.py seen {best['id']} \"<evidence>\" --ad <AD>.  Different: repeat the add with --new.")
    if best and score >= 0.8:
        sighting(best, ev, ad)
        if confirmed and best["status"] != "confirmed": best["status"] = "confirmed"
        print(f"Similar to L{best['id']} ({score:.2f}): counted as a sighting, not added. Rule: {best['rule']}")
    else:
        l = {"id": d["next_id"], "stage": stage, "rule": rule, "why": why, "status": "confirmed" if confirmed else "candidate",
             "seen": 1, "ads": [ad] if ad else [], "created": today, "evidence": [{"date": today, "ad": ad or "", "text": ev}]}
        d["lessons"].append(l); d["next_id"] += 1
        print(f"Added L{l['id']} ({l['status']}): {rule}")
        if best and score >= 0.5: print(f"  note: related to L{best['id']} ({score:.2f}): {best['rule']}")
elif cmd == "seen":
    l = find(d, args[0]); sighting(l, args[1], ad); print(f"seen {l['seen']}x: {head(l)}")
elif cmd == "note":
    l = find(d, args[0]); l["evidence"].append({"date": today, "ad": ad or "", "text": "note: " + args[1]}); print(f"noted, not counted (seen {l['seen']}x, {l['status']}): {head(l)}")
elif cmd == "confirm":
    l = find(d, args[0]); l["status"] = "confirmed"
    l["evidence"].append({"date": today, "ad": ad or "", "text": "editor: " + args[1]}); print(f"confirmed: {head(l)}")
elif cmd == "retire":
    l = find(d, args[0]); l["status"] = "retired"
    l["evidence"].append({"date": today, "ad": ad or "", "text": "retired: " + args[1]}); print(f"retired: {head(l)}")
elif cmd == "render":
    print("lessons.md rewritten")
elif cmd == "edit":
    l = find(d, args[0]); l.setdefault("history", []).append(l["rule"]); print(f"was: {head(l)}"); l["rule"] = args[1]; print(f"reworded: {head(l)}")
else:
    sys.exit(__doc__)
save(d)
