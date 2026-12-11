"""Script -> lines.json (one entry per spoken line).
  python3 parse_script.py parse script.txt          lines like 'WOMAN 1: Text (direction)' -> lines.json
  python3 parse_script.py cast cast.json            {"WOMAN 1": "Sabine", ...}  fills the character names
  python3 parse_script.py spoken spoken.json        {"3": "[small breath] [quietly, but firm] Ich kann selbst bestellen."}
                                                    the ElevenLabs text: audio tags + numbers and brand written out as spoken
  python3 parse_script.py show [first last]         prints the lines
Fields: n, label, name, text (script words, used for subtitles and the speech check), direction, spoken."""
import json, os, re, sys
from common import PROJECT
P = os.path.join(PROJECT, 'lines.json')
cmd = sys.argv[1]
if cmd == 'parse':
    out, n = {}, 0
    for raw in open(sys.argv[2], encoding='utf-8'):
        raw = raw.strip()
        m = re.match(r"^([^:]{1,40}):\s*(.+)$", raw)
        if not m: continue
        n += 1; label, t = m.group(1).strip(), m.group(2).strip()
        d = re.findall(r"\((.*?)\)", t)
        text = re.sub(r"\(.*?\)\s*", "", t).strip()
        out[n] = {"n": n, "label": label, "name": label, "text": text, "direction": d[0] if d else "", "spoken": ""}
    json.dump(out, open(P, 'w'), ensure_ascii=False, indent=1); print(f"{n} lines -> {P}")
else:
    L = json.load(open(P))
    if cmd == 'cast':
        c = json.load(open(sys.argv[2]))
        for v in L.values(): v['name'] = c.get(v['label'], v['name'])
    elif cmd == 'spoken':
        s = json.load(open(sys.argv[2]))
        for k, v in s.items(): L[str(k)]['spoken'] = v
    elif cmd == 'show':
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, len(L))
        for k in range(a, b + 1):
            v = L[str(k)]; print(f"{k:3d} {v['name']:10s} {v['text']}" + (f"   [spoken: {v['spoken']}]" if v['spoken'] else ""))
        sys.exit()
    json.dump(L, open(P, 'w'), ensure_ascii=False, indent=1); print("updated", P)
