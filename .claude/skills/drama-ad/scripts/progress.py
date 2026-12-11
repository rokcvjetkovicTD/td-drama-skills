"""Progress file for resuming in a new chat, plus the regeneration caps (2 per reason per scene).
  python3 progress.py show
  python3 progress.py stage <stage_name> <done|running|blocked> "<note>"
  python3 progress.py clip <clip_id> <field> <value>          e.g. job_id, status, notes
  python3 progress.py regen <clip_id> <speech|visual>          counts one regeneration; exit code 3 when the cap (2) is reached
Stored in <ad folder>/progress.json."""
import json, os, sys, datetime
from common import PROJECT
P = os.path.join(PROJECT, 'progress.json')
d = json.load(open(P)) if os.path.exists(P) else {"stages": {}, "clips": {}, "log": []}
cmd = sys.argv[1]; now = datetime.datetime.now().isoformat(timespec='seconds')
if cmd == 'show':
    print(json.dumps(d, ensure_ascii=False, indent=1)); sys.exit()
if cmd == 'stage':
    d['stages'][sys.argv[2]] = {"status": sys.argv[3], "note": sys.argv[4] if len(sys.argv) > 4 else "", "at": now}
elif cmd == 'clip':
    d['clips'].setdefault(sys.argv[2], {})[sys.argv[3]] = sys.argv[4]
elif cmd == 'regen':
    c = d['clips'].setdefault(sys.argv[2], {}); k = 'regen_' + sys.argv[3]
    if int(c.get(k, 0)) >= 2:
        print(f"CAP REACHED: {sys.argv[2]} already regenerated 2 times for {sys.argv[3]}. Stop and report (speech: swap words instead)."); sys.exit(3)
    c[k] = int(c.get(k, 0)) + 1; print(f"{sys.argv[2]}: {sys.argv[3]} regeneration {c[k]} of 2")
d['log'].append(f"{now} " + " ".join(sys.argv[1:]))
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
