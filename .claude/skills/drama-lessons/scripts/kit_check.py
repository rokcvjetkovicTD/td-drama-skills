#!/usr/bin/env python3
"""Ask the task's own kit whether it takes the jobs: free, nothing is sent. Run it BEFORE a price goes to the editor: the kit
refuses the whole batch when one job breaks a rule of the start text, and the words of a spoken line count too
(C20_NEIGHBOUR_EN S37: "It came with three free gifts." was refused because our three gifts were not among its images; the
price of 14 clips had already been quoted and approved).

    python3 kit_check.py comfy-<task>/jobs_S37.json [...]      each job alone, so every fault is named, not only the first

Download the kit again first (process.md 10). A refusal is a rule of the team: change the clip or ask the team, never word it
round the check. Prices printed: HappyWan at 480p only (10.55 credits a second, 211 credits = 1 USD)."""
import importlib.util, json, os, sys
if len(sys.argv) < 2: sys.exit(__doc__)
bad = tot = 0; kits = {}
for f in sys.argv[1:]:
    d = os.path.dirname(os.path.abspath(f)); kit = os.path.join(d, "comfy.py")
    if d not in kits:
        if not os.path.exists(kit): sys.exit(f"{kit} is missing: download the task's kit first")
        s = importlib.util.spec_from_file_location("kit" + str(len(kits)), kit); kits[d] = importlib.util.module_from_spec(s); s.loader.exec_module(kits[d])
    for j in json.load(open(f, encoding="utf-8")):
        r = kits[d].check([j]); bad += bool(r); c = j["seconds"] * 10.55 if j.get("model") == "happywan" and j.get("res") == "480p" else None; tot += c or 0
        print(f"{os.path.basename(j.get('out', f)):28s} {j.get('model')} {j.get('seconds', '')} s  " + (f"{c:.2f} credits  " if c else "") + ("REFUSED: " + str(r) if r else "taken"))
print(f"{tot:.2f} credits = {tot / 211:.2f} USD" + (f"; {bad} REFUSED: the whole batch would stop" if bad else "; KIT OK")); sys.exit(bool(bad))
