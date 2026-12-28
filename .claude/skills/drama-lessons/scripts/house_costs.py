#!/usr/bin/env python3
"""The jobs made with the task's house comfy.py written into the ad's costs.csv, so router.py report and its Slack line show
what the ad really cost (C20_NEIGHBOUR_EN, 2026-12-28: the report said $5.50, the ad had cost $45.72: 73 clips were missing).

    python3 house_costs.py <ad folder> [--dry]      before the last router.py report of the ad (standing step 10)

router.py and cc_comfy.py log their own jobs; the house script leaves <name>.mp4.comfy.json (or .png.comfy.json) beside the
file, with the billed "credits" (211 = 1 USD). Every such job that is done and not in costs.csv yet (by request id, then by
file) gets its row, in the order of time; the first run keeps the old file as costs_before_house.csv. The last line is the
total from the billed credits: that figure goes into the Slack line, because router.py's own rows hold its estimate (its
Seedream stills on that ad: $3.70 estimated, $4.24 billed). Free, no network."""
import csv, glob, json, os, re, shutil, sys
from datetime import datetime
if len(sys.argv) < 2 or sys.argv[1].startswith("-"): sys.exit(__doc__)
D, DRY = os.path.abspath(sys.argv[1]), "--dry" in sys.argv; LOG = os.path.join(D, "costs.csv")
F = ["time", "clip", "model", "est_min_usd", "est_max_usd", "request_id", "status", "file", "note"]
rows = list(csv.DictReader(open(LOG, encoding="utf-8", newline=""))) if os.path.exists(LOG) else []
if rows and list(rows[0]) != F: sys.exit(f"FAIL {LOG} has other columns than router.py writes: {list(rows[0])}")
ids, files, new, odd = {r["request_id"] for r in rows if r["request_id"]}, {r["file"] for r in rows if r["file"]}, [], []
for s in sorted(glob.glob(os.path.join(D, "**", "*.comfy.json"), recursive=True)):
    j = json.load(open(s, encoding="utf-8")); f = os.path.relpath(s[:-len(".comfy.json")], D); name = os.path.splitext(os.path.basename(f))[0]
    if not j.get("done") or not j.get("credits"): odd.append(f"{name} ({'no credits' if j.get('done') else 'not done'})"); continue
    if j.get("id") in ids or f in files: continue
    img = re.search(r"\.(png|jpe?g|webp)$", f, re.I); usd = float(j["credits"]) / 211; ids.add(j.get("id"))
    new.append(dict(zip(F, [datetime.fromtimestamp(os.path.getmtime(s)).isoformat(timespec="seconds"), name, j.get("model") or ("house image" if img else "wan/happywan"), f"{usd:.4f}", f"{usd:.4f}", j.get("id", ""), "done", f, f"house comfy.py; credits {j['credits']}"])))
print(f"{len(new)} jobs of the house script missing in costs.csv: ${sum(float(r['est_max_usd']) for r in new):.2f}" + (f"; left out: {', '.join(odd)}" if odd else ""))
if new and not DRY:
    if rows and not os.path.exists(os.path.join(D, "costs_before_house.csv")): shutil.copy(LOG, os.path.join(D, "costs_before_house.csv"))
    rows = sorted(rows + new, key=lambda r: r["time"])
    with open(LOG + ".tmp", "w", encoding="utf-8", newline="") as h: w = csv.DictWriter(h, F); w.writeheader(); w.writerows(rows)
    os.replace(LOG + ".tmp", LOG); print(f"written: {LOG} ({len(rows)} rows, all done jobs ${sum(float(r['est_max_usd'] or 0) for r in rows if r['status'] == 'done'):.2f})")
done = [r for r in rows if r["status"] == "done"]; cr = [re.search(r"credits ([\d.]+)", r["note"] or "") for r in done]
print(f"billed: ${sum(float(m[1]) / 211 if m else float(r['est_max_usd'] or 0) for r, m in zip(done, cr)):.2f} for {len(done)} jobs (from the credits; a job without credits at its list price)")
