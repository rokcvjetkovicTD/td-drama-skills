"""Stage card: everything one stage of a drama ad needs, in one print (standing step 2).
    python3 stage.py <stage 0..10> [--no-lessons]
Prints, in this order: the thinking order (one line), the ad's look when run from an ad folder (plan.json "look"),
the standing steps of the stage, its rules, the file sections to open, and its lessons with the confirmed ones first.
Nothing is stored here: every line is read from ../SKILL.md and ../lessons.json at the moment of the call, so the
card cannot drift from them. A lesson marked S names Seedance only: check it against the model of this ad."""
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
        rows.sort(key=lambda l: (l["status"] != "confirmed", shows.index(l["stage"]), l["id"]))
        out += ["", f"LESSONS ({', '.join(shows)}): {sum(l['status'] == 'confirmed' for l in rows)} confirmed, then "
                    f"{sum(l['status'] != 'confirmed' for l in rows)} candidates. S = names Seedance only: check it against this ad's model"]
        for l in rows:
            s = "S" if re.search(r"seedance", l["rule"], re.I) and not re.search(r"happywan", l["rule"], re.I) else " "
            out.append(f"L{l['id']:<3} {l['status']:9s} {s} {l['rule']}")
    return "\n".join(out)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 1 or not a[0].isdigit() or not 0 <= int(a[0]) <= 10: sys.exit(__doc__)
    print(card(int(a[0]), "--no-lessons" not in sys.argv))
