"""Check the map between the editor's script and the reference (map.json), and print it as a table.
  python3 ref_map.py check
map.json (written by the operator in stage R2):
{
 "scenes": [{"id": "RS1", "shots": [1, 6], "where": "restaurant", "summary": "..."}],
 "lines":  {"1": {"mode": "follow", "ref_scene": "RS1", "ref_words": "what the reference says here"},
            "9": {"mode": "own", "reason": "the script adds the sister's call"}}
}
mode: follow (this line has a matching moment in the reference) or own (the script goes its own way here).
Every line in lines.json must be mapped; every ref_scene must exist."""
import json, os, sys
from common import PROJECT, lines
if sys.argv[1] != 'check': raise SystemExit(__doc__)
L = lines(); M = json.load(open(os.path.join(PROJECT, 'map.json')))
scenes = {s['id']: s for s in M.get('scenes', [])}; ml = {int(k): v for k, v in M.get('lines', {}).items()}
bad = []
for n in sorted(L):
    m = ml.get(n)
    if not m: bad.append(f"line {n}: not mapped"); continue
    if m.get('mode') not in ('follow', 'own'): bad.append(f"line {n}: mode must be follow or own")
    if m.get('mode') == 'own' and not m.get('reason'): bad.append(f"line {n}: own needs a reason")
    if m.get('mode') == 'follow' and m.get('ref_scene') not in scenes: bad.append(f"line {n}: ref_scene {m.get('ref_scene')} missing")
prev = None
for n in sorted(L):
    m = ml.get(n, {}); tag = m.get('ref_scene', '') if m.get('mode') == 'follow' else 'OWN ' + m.get('reason', '')
    if tag != prev: print(f"--- {tag}" + (f": {scenes[tag].get('summary', '')}" if tag in scenes else ''))
    prev = tag
    print(f"  {n:3d} {L[n]['name']:10s} {L[n]['text'][:70]}")
own = sum(1 for m in ml.values() if m.get('mode') == 'own')
print(f"\n{len(L)} lines: {len(L) - own} follow the reference, {own} own story")
if bad: print("MAP FAIL\n  " + "\n  ".join(bad)); sys.exit(1)
print("MAP OK")
