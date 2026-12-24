#!/usr/bin/env python3
"""Checks of merge_lessons.py: what a lesson keeps when two sessions changed it, and the WARN when both reworded it.

    python3 scripts/test_merge_lessons.py

Builds small base / ours / theirs stores in a temp folder, runs the merge on each case and prints PASS or FAIL per
case. Run it after every change to merge_lessons.py. Exit code 1 when a case fails.
"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_RULE = "Check the body at stage 0."
OURS_RULE = "Check the body at stage 0 and find the frame where it starts."
MAIN_RULE = "Check the body at stage 0; another market's body is made first."


def lesson(i, rule, **kw):
    l = {"id": i, "stage": "workflow", "rule": rule, "why": "why", "status": "candidate", "seen": 1, "ads": ["AD_A"],
         "created": "2026-12-22", "evidence": [{"date": "2026-12-22", "ad": "AD_A", "text": "first"}]}
    l.update(kw)
    return l


def store(*lessons):
    return {"next_id": max(l["id"] for l in lessons) + 1, "lessons": [copy.deepcopy(l) for l in lessons]}


def reworded(l, rule):
    n = copy.deepcopy(l)
    n.setdefault("history", []).append(n["rule"])
    n["rule"] = rule
    return n


def seen(l, ad, text):
    n = copy.deepcopy(l)
    n["seen"] += 1
    n["evidence"].append({"date": "2026-12-24", "ad": ad, "text": text})
    if ad not in n["ads"]: n["ads"].append(ad)
    return n


def run(base, ours, theirs):
    d = tempfile.mkdtemp()
    paths = [os.path.join(d, n + ".json") for n in ("base", "ours", "theirs", "out")]
    for p, s in zip(paths, (base, ours, theirs)):
        json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, os.path.join(HERE, "merge_lessons.py")] + paths, capture_output=True, text=True)
    if r.returncode: raise SystemExit("merge_lessons.py failed: " + r.stderr[-400:])
    return r.stdout, {l["id"]: l for l in json.load(open(paths[3], encoding="utf-8"))["lessons"]}


failed = 0
def check(name, cond, detail=""):
    global failed
    failed += not cond
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  <- " + detail))


b1 = lesson(1, BASE_RULE)
other = lesson(2, "Another rule.")

# 1. both sessions reworded the same rule, each in its own words: ours stays, main's is in the history, WARN printed
out, res = run(store(b1, other), store(seen(reworded(b1, OURS_RULE), "AD_B", "ours saw it"), other),
               store(seen(reworded(b1, MAIN_RULE), "AD_C", "main saw it"), other))
check("both reworded: WARN names the lesson", "WARN L1: both sessions reworded this rule" in out, out)
check("both reworded: main's wording is printed", "  main's wording: " + MAIN_RULE in out, out)
check("both reworded: our wording is the rule", res[1]["rule"] == OURS_RULE, res[1]["rule"])
check("both reworded: base and main's wording are in the history",
      BASE_RULE in res[1].get("history", []) and MAIN_RULE in res[1].get("history", []), str(res[1].get("history")))
check("both reworded: every evidence line and ad of both is kept",
      [e["text"] for e in res[1]["evidence"]] == ["first", "main saw it", "ours saw it"]
      and res[1]["ads"] == ["AD_A", "AD_C", "AD_B"] and res[1]["seen"] == 3, json.dumps(res[1])[:300])

# 2. only we reworded (main added a sighting): no WARN, our wording
out, res = run(store(b1), store(reworded(b1, OURS_RULE)), store(seen(b1, "AD_C", "main saw it")))
check("only ours reworded: no WARN", "WARN" not in out, out)
check("only ours reworded: our wording, main's evidence kept",
      res[1]["rule"] == OURS_RULE and res[1]["evidence"][-1]["text"] == "main saw it", json.dumps(res[1])[:300])

# 3. only main reworded (we added a sighting): no WARN, main's wording stays
out, res = run(store(b1), store(seen(b1, "AD_B", "ours saw it")), store(reworded(b1, MAIN_RULE)))
check("only main reworded: no WARN", "WARN" not in out, out)
check("only main reworded: main's wording, our evidence kept",
      res[1]["rule"] == MAIN_RULE and res[1]["evidence"][-1]["text"] == "ours saw it", json.dumps(res[1])[:300])

# 4. both reworded it to the very same words: nothing is displaced, no WARN
out, res = run(store(b1), store(seen(reworded(b1, OURS_RULE), "AD_B", "ours saw it")), store(reworded(b1, OURS_RULE)))
check("both reworded alike: no WARN", "WARN" not in out, out)
check("both reworded alike: the rule once, not in its own history",
      res[1]["rule"] == OURS_RULE and OURS_RULE not in res[1].get("history", []), str(res[1].get("history")))

# 5. a lesson only we changed, and a new lesson of ours beside a new one on main: no WARN, renumbered after main's
ours_new, main_new = lesson(3, "Our new rule."), lesson(3, "Main's new rule.")
out, res = run(store(b1, other), store(reworded(b1, OURS_RULE), other, ours_new), store(b1, other, main_new))
check("only ours changed: no WARN", "WARN" not in out, out)
check("new lessons: main keeps L3, ours becomes L4",
      "L3 -> L4" in out and res[3]["rule"] == "Main's new rule." and res[4]["rule"] == "Our new rule.", out)
check("only ours changed: our version of the lesson", res[1]["rule"] == OURS_RULE and res[1]["history"] == [BASE_RULE],
      json.dumps(res[1])[:300])

print("ALL PASS" if not failed else f"{failed} FAILED")
sys.exit(1 if failed else 0)
