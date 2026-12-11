#!/usr/bin/env python3
"""Three-way merge of drama-lessons/lessons.json when two sessions added lessons at the same time.

    python3 scripts/merge_lessons.py <base.json> <ours.json> <theirs.json> <out.json>

theirs = main (the foundation, kept as it is); ours = this session's changes, laid on top:
- a lesson only we changed (seen, confirm, edit, retire) takes our version;
- a lesson both changed keeps every evidence line of both, the union of ads, the stronger status
  (retired > confirmed > candidate), and our rewording if we reworded it;
- a lesson we added gets the next free id on main (printed as "L213 -> L215"), so ids never collide.
"""
import copy, json, sys

RANK = {"candidate": 0, "confirmed": 1, "retired": 2}


def by_id(d):
    return {l["id"]: l for l in d["lessons"]}


def main(base_p, ours_p, theirs_p, out_p):
    B, O, T = (json.load(open(p, encoding="utf-8")) for p in (base_p, ours_p, theirs_p))
    b, t = by_id(B), by_id(T)
    res = copy.deepcopy(T)
    r = by_id(res)
    next_id = max(T["next_id"], max(r, default=0) + 1)
    for o in O["lessons"]:
        i = o["id"]
        if i in b:
            if o == b[i]:
                continue
            if i not in t or t[i] == b[i]:
                if i in r:
                    r[i].clear()
                    r[i].update(copy.deepcopy(o))
                else:
                    res["lessons"].append(copy.deepcopy(o))
                continue
            m = r[i]
            known = m["evidence"]
            new_ev = [e for e in o["evidence"] if e not in b[i]["evidence"] and e not in known]
            m["evidence"] = known + new_ev
            m["seen"] = m.get("seen", 1) + max(0, o.get("seen", 1) - b[i].get("seen", 1))
            m["ads"] = m.get("ads", []) + [a for a in o.get("ads", []) if a not in m.get("ads", [])]
            if RANK.get(o["status"], 0) > RANK.get(m["status"], 0):
                m["status"] = o["status"]
            if o["rule"] != b[i]["rule"]:
                hist = m.get("history", [])
                for h in o.get("history", []) + [m["rule"]]:
                    if h not in hist and h != o["rule"]:
                        hist.append(h)
                m["history"], m["rule"] = hist, o["rule"]
            print(f"L{i}: merged both sessions' changes")
        else:
            n = copy.deepcopy(o)
            n["id"] = next_id
            res["lessons"].append(n)
            print(f"L{i} -> L{next_id} (new lesson, renumbered after main)" if i != next_id else f"L{i}: new lesson kept")
            next_id += 1
    res["next_id"] = next_id
    json.dump(res, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
