"""Stage card: everything one stage of a drama ad needs, in one print (standing step 2).
    python3 stage.py <stage 0..10> [--no-lessons]
Prints, in this order: the thinking order (one line), the ad's look when run from an ad folder (plan.json "look"),
the team's text for the stage (drama-ad SKILL.md, with Money at stages 0 and 6) with every line we replace marked
[O<n>], the replacements from ../reference/overrides.md that belong to the stage, our standing steps of the stage, its
rules, the file sections to open, and its lessons with the confirmed ones first. Nothing is stored here: every line is
read from ../SKILL.md, ../reference/overrides.md, drama-ad's SKILL.md and ../lessons.json at the moment of the call, so
the card cannot drift from them. The card lists only the lessons a maker of this stage needs now (cleanup 2026-12-18,
when cards of 26 to 30 KB buried their own rules): confirmed lessons and candidates seen twice or more, without the
lessons a rule already names in its brackets (the rule speaks for them) and, run from an ad folder, without the
lessons for the other video model (plan.json "video_model": a lesson that names Seedance and not HappyWan is left out
of a HappyWan ad, and the reverse). The rest is counted in one line: `$L show <stage>` prints every lesson."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8").read()
TEAM = os.path.join(HERE, "..", "..", "drama-ad", "SKILL.md")


def stages_of(tag):
    """'stages 8 to 10' -> {8, 9, 10}; 'stage 2, refined at stage 5' -> {2, 5}; 'every stage' -> 0..10."""
    if "every stage" in tag: return set(range(11))
    out = set()
    for a, b in re.findall(r"(\d+) to (\d+)", tag): out |= set(range(int(a), int(b) + 1))
    return out | {int(n) for n in re.findall(r"\d+", tag)}


def norm(t):
    return re.sub(r"\s+", " ", t.replace("**", "")).strip()


def overrides():
    """reference/overrides.md as a list: id, title, stages, team quotes [(file, words)], we."""
    p = os.path.join(HERE, "..", "reference", "overrides.md")
    if not os.path.exists(p): return []
    out = []
    for m in re.finditer(r"^## (O\d+)\. (.+?) \((stages? [^)]*)\)\n(.*?)(?=^## |\Z)", open(p, encoding="utf-8").read(), re.M | re.S):
        body = m.group(4)
        we = re.search(r"^- We: (.*?)(?=^- |\Z)", body, re.M | re.S)
        out.append({"id": m.group(1), "title": m.group(2), "stages": stages_of(m.group(3)),
                    "team": re.findall(r'^- Team: `([^`]+)` "(.+)"$', body, re.M), "we": norm(we.group(1)) if we else ""})
    return out


def team_text(n):
    """The team's text for stage n from drama-ad SKILL.md (Pick the mode first at stage 0, Money at stages 0 and 6)."""
    if not os.path.exists(TEAM): return ""
    t = open(TEAM, encoding="utf-8").read()
    def sec(head):
        m = re.search(rf"^## {head}.*?\n(.*?)(?=^## |\Z)", t, re.M | re.S)
        return (m.group(0).rstrip() + "\n") if m else ""
    parts = ([sec("Pick the mode first")] if n == 0 else []) + ([sec("Money")] if n in (0, 6) else []) + [sec(f"Stage {n}:")]
    return "".join(p for p in parts if p)


def section(title):
    m = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", SKILL, re.M | re.S)
    return m.group(1) if m else ""


def card(n, lessons=True):
    out = []
    names = dict(re.findall(r"^## Stage (\d+): (.+)$", open(TEAM, encoding="utf-8").read(), re.M)) if os.path.exists(TEAM) else {}
    out.append(f"STAGE {n}: {names.get(str(n), '')}".rstrip(": "))
    think = re.findall(r"^\d+\. \*\*([^*]+?)\.?\*\*", section("Think in this order"), re.M)
    if think: out.append("THINK  " + " > ".join(t.lower() for t in think) + "   (SKILL.md, Think in this order)")
    if os.path.exists("plan.json"):
        try: look = json.load(open("plan.json", encoding="utf-8")).get("look") or {}
        except (OSError, ValueError): look = {}
        out.append("LOOK   " + (look.get("thesis") or "plan.json has no \"look\" yet (R46, craft.md 9)"))

    team, ovs = team_text(n), overrides()
    if team:
        lines = team.rstrip("\n").split("\n"); starts, ns = [], ""
        for l in lines: starts.append(len(ns)); ns += norm(l) + " "
        marks = {}
        for o in ovs:
            for f, words in o["team"]:
                if f != "drama-ad/SKILL.md": continue
                pos = ns.find(norm(words))
                if pos < 0: continue
                i = max(k for k, s0 in enumerate(starts) if s0 <= pos)
                marks.setdefault(i, []).append(o["id"])
        out += ["", "TEAM   drama-ad SKILL.md for this stage; a line marked [O<n>] is replaced (REPLACED below, reference/overrides.md)"]
        out += [("  " + l + ("   [" + ", ".join(sorted(set(marks[i]), key=lambda x: int(x[1:]))) + "]" if i in marks else "")).rstrip() for i, l in enumerate(lines)]
    mine_ov = [o for o in ovs if n in o["stages"]]
    if mine_ov:
        out += ["", "REPLACED (reference/overrides.md: what we do instead of the team's line, also in its reference files)"]
        out += [f"{o['id']:<4} {o['title']}: {o['we']}" for o in mine_ov]

    steps = re.findall(r"^(\d+)\. \*\*(.+?)\*\*(.*?)(?=^\d+\. \*\*|^\S|\Z)", section("Standing steps (on top of drama-ad, in every ad)"), re.M | re.S)
    mine = []
    for num, title, body in steps:
        tag = re.match(r"\s*\(([^)]*)\)", body)
        if tag and n in stages_of(tag.group(1)): mine.append(f"{num}. {title}{body.rstrip()}")
    out += ["", "STEPS"] + (mine or ["(no standing step names this stage)"])

    rules = []
    for head, tag, body in re.findall(r"^### (.+?) \(([^)]*)\)\n(.*?)(?=^### |^## |\Z)", section("Core rulebook"), re.M | re.S):
        if n in stages_of(tag): rules.append(f"[{head}]\n" + "\n".join(l for l in body.strip().split("\n") if l.strip()))
    out += ["", "RULES"] + (rules or ["(none)"])

    rows = re.findall(r"^\| (.+?) \| (.+?) \|$", section("What to read when"), re.M)
    read, also, shows = [], [], []
    for when, what in rows:
        if when in ("When", "---"): continue
        if re.match(r"Stages? \d", when):
            if n in stages_of(when.split("(")[0]): read.append(what); shows += re.findall(r"\$L show (\w+)", what)
        else: also.append(f"{when}: {what}")
    out += ["", "READ   " + " | ".join(read)] + ["IF     " + a for a in also]

    if lessons and shows:
        d = json.load(open(os.path.join(HERE, "..", "lessons.json"), encoding="utf-8"))["lessons"]
        rows = [l for l in d if l["stage"] in shows and l["status"] != "retired"]
        folded = {int(x) for b in re.findall(r"^- \*\*R\d+\.\*\*.*\[([^\]]*)\]\s*$", SKILL, re.M) for x in re.findall(r"L(\d+)", b)}
        model = ""
        if os.path.exists("plan.json"):
            try: model = (json.load(open("plan.json", encoding="utf-8")).get("video_model") or "").lower()
            except Exception: model = ""
        def other_model(l):
            sd, hw = re.search(r"seedance", l["rule"], re.I), re.search(r"happywan", l["rule"], re.I)
            return bool(("happywan" in model and sd and not hw) or ("seedance" in model and hw and not sd))   # "happywan", "wan/happywan", "seedance_2_5"
        keep = [l for l in rows if l["id"] not in folded and not other_model(l)
                and (l["status"] == "confirmed" or l.get("seen", 1) >= 2)]
        keep.sort(key=lambda l: (l["status"] != "confirmed", shows.index(l["stage"]), l["id"]))
        n_f = sum(l["id"] in folded for l in rows); n_m = sum(other_model(l) and l["id"] not in folded for l in rows)
        n_c = len(rows) - len(keep) - n_f - n_m
        out += ["", f"LESSONS ({', '.join(shows)}): {sum(l['status'] == 'confirmed' for l in keep)} confirmed, "
                    f"{sum(l['status'] != 'confirmed' for l in keep)} candidates seen twice or more. Not shown: {n_f} named in a rule above, "
                    f"{n_m} for the other video model{' (' + model + ' ad)' if model else ''}, {n_c} candidates seen once "
                    f"($L show <stage> prints them all)"]
        for l in keep:
            s = "S" if re.search(r"seedance", l["rule"], re.I) and not re.search(r"happywan", l["rule"], re.I) else " "
            out.append(f"L{l['id']:<3} {l['status']:9s} {s} {l['rule']}")
    return "\n".join(out)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 1 or not a[0].isdigit() or not 0 <= int(a[0]) <= 10: sys.exit(__doc__)
    print(card(int(a[0]), "--no-lessons" not in sys.argv))
