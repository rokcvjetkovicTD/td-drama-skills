"""Every burned caption (tmp/<clip>_bold.ass) against the spoken word times (tmp/words/<clip>.json): prints captions
that start more than 0.35 s before or after their first word is spoken."""
import json, re, sys
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def ts(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
for c in sys.argv[1:]:
    W = json.load(open(f'tmp/words/{c}.json')); wn = [norm(w[2]) for w in W]; used = -1; bad = []
    for l in open(f'tmp/{c}_bold.ass'):
        if not l.startswith('Dialogue'): continue
        p = l.split(',', 9); a, b = ts(p[1]), ts(p[2]); txt = re.sub(r'\{[^}]*\}', '', p[9]).strip()
        toks = [norm(t) for t in txt.split() if norm(t)]
        if not toks: continue
        cands = [i for i, t in enumerate(wn) if i > used - 3 and (t == toks[0] or (len(t) > 3 and t.startswith(toks[0][:4])))]
        if not cands: bad.append(f'{a:.2f} "{txt}" no word'); continue
        i = min(cands, key=lambda i: abs(W[i][0] - a)); used = i
        if abs(W[i][0] - a) > 0.35: bad.append(f'{a:.2f}-{b:.2f} "{txt}" spoken {W[i][0]:.2f} ({W[i][0] - a:+.2f})')
    print(c, 'OK' if not bad else '\n   ' + '\n   '.join(bad))
