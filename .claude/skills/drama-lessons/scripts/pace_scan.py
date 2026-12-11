"""Pace scan of the current rough cut (read only): per edit-list entry the silences, the lead and tail, the shot
lengths with their motion, the speech rate, and which pauses sit next to a marked hit. Writes tmp/pace_scan.json."""
import json, math, os, re, subprocess, numpy as np
edl = json.load(open('edl.json')); st = json.load(open('tmp/asm_starts.json')); plan = json.load(open('plan.json')); L = json.load(open('lines.json'))
norm = lambda s: re.sub(r'[^a-zäöüß0-9]', '', s.lower())
hits = {norm(L[str(h['line'])]['text'])[:40]: h['line'] for h in plan['hits_detail']}
vo = {norm(v['text'])[:30] for v in L.values() if 'VO' in v.get('label', '')}
SRC = {'S01_hook2': ('S01', 3.0), 'S01_a': ('S01', 0.0), 'S09_a': ('S09', 0.0)}
cache = {}
def scan(f):
    if f in cache: return cache[f]
    raw = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-vf','scale=96:170,format=gray','-f','rawvideo','-'],capture_output=True,timeout=300).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1,170,96).astype(float); d = np.abs(np.diff(a, axis=0)).mean(axis=(1,2))
    x = np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,timeout=300).stdout, np.float32).astype(float)
    h = 800; e = np.array([np.sqrt(np.mean(x[i:i+h]**2)+1e-12) for i in range(0, len(x)-h, h)])     # 50 ms
    cache[f] = (len(a), d, e); return cache[f]
out = []
for (f, a, b), c in zip(st, edl['clips']):
    name = os.path.basename(f)[:-4]; cid, off = SRC.get(name, (name, 0.0)); n, d, e = scan(f)
    k1 = max(0, math.ceil(c['in']*24 - 1e-6)); k2 = k1 + round((b - a)*24) - 1; t_in, t_out = k1/24, (k2 + 1)/24
    rows = []
    for r in open(f'logs/{cid}_subs.log'):
        m = re.match(r'^ *([0-9.]+)- *([0-9.]+) +(\S+) +(.*?)(?:  \[y=.*)?$', r)
        if m:
            r0, r1 = float(m.group(1)) - off, float(m.group(2)) - off
            if r1 > t_in + 0.1 and r0 < t_out - 0.1: rows.append([round(r0,2), round(r1,2), m.group(3), m.group(4).replace(' / ', ' ')])
    cuts = [i+1 for i in range(k1, min(k2, len(d))) if d[i] > 20 and d[i] > 4*np.median(d[max(0,i-8):i+8])]
    edges = [k1] + cuts + [k2 + 1]; shots = [[round((edges[i]-k1)/24,2), round((edges[i+1]-edges[i])/24,2), round(float(np.median(d[edges[i]:max(edges[i]+1, edges[i+1]-1)])),2)] for i in range(len(edges)-1)]
    sp = e[int(t_in*20):int(t_out*20)]; ref = np.percentile(e, 95); quiet = sp < ref*10**(-26/20)
    sil = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i)/20 >= 0.6: sil.append([round(t_in + i/20, 2), round((j - i)/20, 2)])
            i = j
        else: i += 1
    words = sum(len(r[3].split()) for r in rows); spk = sum(min(r[1], t_out) - max(r[0], t_in) for r in rows)
    text = norm(' '.join(r[3] for r in rows))
    out.append(dict(name=name, clip=cid, cut=[round(a,2), round(b,2)], t_in=round(t_in,2), t_out=round(t_out,2), dur=round(b-a,2), rows=rows, shots=shots, silences=sil,
                    speech_share=round(spk/(b-a),2), wps=round(words/max(spk,0.1),2), lead=round(rows[0][0]-t_in,2) if rows else None, tail=round(t_out-rows[-1][1],2) if rows else None,
                    vo=any(v and v in text for v in vo), hits=[ln for k, ln in hits.items() if k[:25] in text]))
json.dump(out, open('tmp/pace_scan.json','w'), indent=1, ensure_ascii=False)
tot = sum(o['dur'] for o in out); sil_tot = sum(s[1] for o in out for s in o['silences'])
print(f"total {tot:.1f} s | silence (>=0.6 s, 26 dB under speech) {sil_tot:.1f} s = {100*sil_tot/tot:.0f}% | speech share {100*sum(o['speech_share']*o['dur'] for o in out)/tot:.0f}%")
for o in out:
    cm = lambda t: f"{int((o['cut'][0]+t-o['t_in'])//60)}:{(o['cut'][0]+t-o['t_in'])%60:04.1f}"
    print(f"\n{o['name']:9s} {cm(o['t_in'])}-{cm(o['t_out'])} {o['dur']:5.1f}s {'VO ' if o['vo'] else ''}speech {int(100*o['speech_share'])}% {o['wps']} w/s lead {o['lead']} tail {o['tail']} hits {o['hits']}")
    print('   shots (start,len,motion):', ' '.join(f"{s[0]:.1f}/{s[1]:.1f}/{s[2]:.1f}" for s in o['shots']))
    print('   silences (clip t, len):', ' '.join(f"{s[0]:.1f}+{s[1]:.1f}" for s in o['silences']))
    print('   lines:', ' | '.join(f"{r[0]:.1f}-{r[1]:.1f} {r[2][:3]} {len(r[3].split())}w" for r in o['rows']))
