"""Pace plan for the clips after the first 100 s (S07 to S31), made from the classified pauses in tmp/pace_plan.json
(dead / tension / beat, with the length to keep) and the shot changes. Writes tmp/pace_auto_plan.json in the format
of mk_pace.py's PLAN. Nothing is built here. Run from the ad folder.

WHERE SPEECH IS comes from the sound itself, never from the subtitle rows (their ends are display times: three cuts
planned from them would have clipped the last syllable of a word): the recogniser's words on the un-subtitled file,
each stretched to the end of its loud run. A cut may only take frames that are outside speech AND quiet.

Rules: a lead or tail is trimmed to its 'keep' counted from the real first or last word; a pause is shortened to its
'keep' around a shot change when one lies in its quiet part, otherwise in the middle of the quiet part with a punch-in
on what follows in that shot; a kept piece of a shot is never shorter than 12 frames; push-ins come from PUSH; zoom
never past 115 %."""
import json, math, os, re, subprocess, warnings
import cv2, numpy as np
warnings.filterwarnings('ignore')

edl = json.load(open('edl.json')); cand_all = json.load(open('tmp/pace_plan.json')); plan = json.load(open('plan.json'))
rng = {c['id']: (c['first'], c['last']) for loc in plan['locations'] for c in loc.get('clips', [])}
SPEED = {'S07': 1.06, 'S08': 1.06, 'S21': 1.06, 'S23': 1.06, 'S30': 1.05}           # voice-over without lips only
PUSH = {  # (clip, shot start in clip seconds): z0, z1, focus (None = find the face)
 ('S07', 0.0): (1.0, 1.08, (0.40, 0.42)), ('S08', 21.6): (1.0, 1.08, None), ('S11', 0.0): (1.0, 1.10, (0.50, 0.42)),
 ('S11', 18.7): (1.0, 1.08, None), ('S13', 5.7): (1.0, 1.08, (0.45, 0.42)), ('S20', 21.8): (1.0, 1.06, None),
 ('S31', 14.5): (1.0, 1.06, (0.42, 0.52))}
PUNCH_AT = {'S10': [(6.75, 1.12)]}                                                    # Sabine: tighter from 'Sie macht sich mehr Sorgen...'
KEEP_FULL = {('S11', 18.3), ('S28', 21.9), ('S31', 6.2), ('S23', 7.3), ('S07', 16.2), ('S16', 6.0), ('S26', 23.9), ('S26', 12.5), ('S13', 11.0)}   # tension inside one shot, a pour, a 1 s shot, the photo
FREEZE = {'S26': 25.6}                                                               # the family photo: flash and freeze on the shutter
face = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
MODEL = None
def speech_of(cid, tv):
    """[(start, end)] of speech in the clip, in seconds, and the 50 ms level curve relative to the speech level"""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', tv, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, timeout=120).stdout, np.float32)
    h = 800; env = np.array([np.sqrt(np.mean(x[i:i + h].astype(float) ** 2) + 1e-12) for i in range(0, len(x) - h, h)]); rel = 20 * np.log10(env / np.percentile(env, 95))
    cf = f'tmp/pace_words_{cid}.json'
    if os.path.exists(cf): words = json.load(open(cf))
    else:
        global MODEL
        if MODEL is None:
            from faster_whisper import WhisperModel
            MODEL = WhisperModel('medium', device='cpu', compute_type='int8')
        sg, _ = MODEL.transcribe(x, language='de', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        words = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in sg for w in (s.words or [])]; json.dump(words, open(cf, 'w'), ensure_ascii=False)
    loud = rel > -16; P = []
    for s, e, _w in words:
        i = int(e * 20); n = 0
        while i < len(loud) and loud[i] and n < 14: i += 1; n += 1                  # the word's real end: to the end of its loud run (at most 0.7 s)
        e2 = max(e, i / 20); j = int(s * 20); n = 0
        while j > 0 and loud[j - 1] and n < 4: j -= 1; n += 1
        s2 = min(s, j / 20)
        if P and s2 - P[-1][1] < 0.12: P[-1][1] = max(P[-1][1], e2)
        else: P.append([s2, e2])
    return P, rel

out = {}; report = []
for c in edl['clips']:
    name = os.path.basename(c['file'])[:-4]; m = re.match(r'S(\d\d)', name)
    if not m or int(m.group(1)) < 7 or name == 'S27b': continue
    cid = name[:3]; tv = f'tmp/{cid}_TV.mp4'
    cap = cv2.VideoCapture(tv); F = []
    while True:
        ok, f = cap.read()
        if not ok: break
        F.append(f)
    cap.release()
    nb = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', c['file']], capture_output=True, text=True, timeout=30).stdout.strip().strip(','))
    k1 = max(0, math.ceil(c['in'] * 24 - 1e-6)); k2 = min(nb - 1, len(F) - 1, math.ceil(c['out'] * 24 - 1e-6)); src = F
    g = [cv2.cvtColor(cv2.resize(f, (96, 170)), cv2.COLOR_BGR2GRAY).astype(float) for f in src[:k2 + 1]]
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)])
    cuts = [i + 1 for i in range(k1, k2) if d[i] > 20 and d[i] > 4 * np.median(d[max(0, i - 8):i + 8])]
    P, rel = speech_of(cid, tv)
    for r_ in open(f'logs/{cid}_subs.log'):           # the subtitle rows too: the recogniser can miss a quiet line, a row never does
        mm = re.match(r'^ *([0-9.]+)- *([0-9.]+) +\S+ +', r_)
        if mm: P.append([float(mm.group(1)), float(mm.group(2))])
    P.sort(); M2 = []
    for a_, b_ in P:
        if M2 and a_ - M2[-1][1] < 0.12: M2[-1][1] = max(M2[-1][1], b_)
        else: M2.append([a_, b_])
    P = [p for p in M2 if p[1] > k1 / 24 and p[0] < (k2 + 1) / 24]
    quiet = lambda f: rel[min(len(rel) - 1, int(f / 24 * 20))] < -18 and not any(a - 0.06 < f / 24 < b + 0.10 for a, b in P)
    rem = []; punch = []                              # removals [f0, f1), punch-ins (frame, zoom)
    for r in [x for x in cand_all if x['clip'] == cid]:
        t, L, keep = r['clip_t'], r['len'], min(r['keep'], r['len'])
        if (cid, round(t, 1)) in KEEP_FULL or not P: continue
        if r['part'] == 'lead':
            x = int((P[0][0] - keep) * 24)
            if x - k1 >= 10: rem.append([k1, x])
        elif r['part'] == 'tail':
            y = int(math.ceil((P[-1][1] + keep) * 24))
            if k2 + 1 - y >= 10: rem.append([y, k2 + 1])
        elif r['part'] == 'gap':
            mid_t = t + L / 2; pr = [(a, b) for a, b in zip(P, P[1:]) if a[1] - 0.3 < mid_t < b[0] + 0.3]
            if not pr: report.append(f'{cid}: no real pause at {t:.1f} s (speech runs through)'); continue
            p0, p1 = pr[0][0][1], pr[0][1][0]; ex = int(round((p1 - p0 - keep) * 24))
            if ex < 12: continue                      # under half a second is not worth a cut
            qf = [f for f in range(int(math.ceil((p0 + 0.12) * 24)), int((p1 - 0.10) * 24)) if quiet(f)]
            runs = []; r0 = None; prev = None
            for f in qf + [None]:
                if r0 is None: r0 = prev = f
                elif f is None or f != prev + 1: runs.append((r0, prev + 1)); r0 = prev = f
                else: prev = f
            runs = [q for q in runs if q[0] is not None and q[1] - q[0] >= 6]
            if not runs: report.append(f'{cid}: pause at {p0:.1f} s is not quiet (a breath or a sound): kept'); continue
            with_cut = [(q, x) for q in runs for x in cuts if q[0] <= x <= q[1]]
            if with_cut:
                (lo, hi), x = max(with_cut, key=lambda v: v[0][1] - v[0][0]); ex = min(ex, hi - lo); r2 = min(ex, hi - x); r1 = min(ex - r2, x - lo)
                if r1 + r2 >= 10: rem.append([x - r1, x + r2])
            else:
                lo, hi = max(runs, key=lambda q: q[1] - q[0]); ex = min(ex, hi - lo)
                if ex < 12: continue
                mid = (lo + hi) // 2; a0 = max(lo, mid - ex // 2); rem.append([a0, a0 + ex]); punch.append((a0 + ex, 1.12))
    for t, z in PUNCH_AT.get(cid, []): punch.append((int(round(t * 24)), z))
    kept = np.ones(k2 + 1, bool); kept[:k1] = False
    for a, b in rem: kept[a:b] = False
    edges = [k1] + cuts + [k2 + 1]; segs = []
    for s0, s1 in zip(edges, edges[1:]):
        if kept[s0:s1].sum() == 0: continue
        runs = []; r0 = None                           # pieces of this shot that stay
        for f in range(s0, s1 + 1):
            if f < s1 and kept[f]: r0 = f if r0 is None else r0
            elif r0 is not None: runs.append((r0, f)); r0 = None
        for a, b in runs:
            if b - a >= 12: continue
            spoken = any(p0 * 24 - 2 < b and p1 * 24 + 3 > a for p0, p1 in P)
            edge = (a == k1 and s0 == k1) or (b == k2 + 1)
            if not spoken and (edge or len(runs) > 1): kept[a:b] = False          # a silent sliver goes
            else:                                      # words in a short piece, or the whole shot would be short: give the cut beside it back
                for ra, rb in rem:
                    if ra == b or rb == a:
                        kept[max(ra, k1):rb] = True; punch = [(f, z) for f, z in punch if f != rb]; report.append(f'{cid}: cut at {ra/24:.1f} s given back (it would leave a {b-a}-frame piece' + (' with speech)' if spoken else ')'))
        if kept[s0:s1].sum() == 0: continue
        punch = [(f, z) for f, z in punch if not (s0 <= f < s1) or (kept[s0:f].sum() >= 12 and kept[f:s1].sum() >= 24)]   # a punch-in needs the shot on both sides of it
        key = [k for k in PUSH if k[0] == cid and abs(k[1] - s0 / 24) < 0.35]
        z0, z1, fo = PUSH[key[0]] if key else (1.0, 1.0, None)
        pz = [(f, z) for f, z in punch if s0 <= f < s1]
        if fo is None and (key or pz):
            fr = src[(s0 + s1) // 2]; fs = face.detectMultiScale(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), 1.1, 5, minSize=(50, 50))
            if len(fs): q = max(fs, key=lambda v: v[2] * v[3]); fo = ((q[0] + q[2] / 2) / 480, (q[1] + q[3] / 2) / 854)
            else: fo = (0.5, 0.36)
        fo = fo or (0.5, 0.4); ki = np.where(kept[s0:s1])[0] + s0; nk = len(ki); pos = {int(f): i for i, f in enumerate(ki)}
        zf = lambda f: min(1.15, (z0 + (z1 - z0) * (pos[int(f)] / max(1, nk - 1))) * max([z for pf, z in pz if f >= pf] or [1.0]))   # 480p: never past 115 %
        run0 = ki[0]
        for i in range(1, nk + 1):
            if i == nk or ki[i] != ki[i - 1] + 1 or any(pf == ki[i] for pf, _ in pz):
                a, b = int(run0), int(ki[i - 1]) + 1; segs.append([a, b, round(zf(a), 4), round(zf(b - 1), 4), round(float(fo[0]), 3), round(float(fo[1]), 3), None])
                if i < nk: run0 = ki[i]
    # last safety: nothing that is cut may touch speech
    bad = [(round(a1 / 24, 2), round(b0 / 24, 2)) for (a0, a1, *_), (b0, b1, *_) in zip(segs, segs[1:]) if b0 > a1 and any(p0 < b0 / 24 and p1 > a1 / 24 for p0, p1 in P)]
    if bad: report.append(f'{cid}: A CUT TOUCHES SPEECH {bad}')
    if P and not (segs[0][0] / 24 <= max(P[0][0], k1 / 24) and segs[-1][1] / 24 >= min(P[-1][1], (k2 + 1) / 24)): report.append(f'{cid}: LEAD OR TAIL CUT TOUCHES SPEECH')
    was = (k2 + 1 - k1) / 24; now = sum(s[1] - s[0] for s in segs) / 24 / SPEED.get(cid, 1.0)
    out[cid] = dict(lines=rng[cid], src_entry=name, speed=SPEED.get(cid, 1.0), segs=segs, mode='tv', freeze=FREEZE.get(cid))
    gaps = [(round(a1 / 24, 1), round((b0 - a1) / 24, 1)) for (a0, a1, *_), (b0, b1, *_) in zip(segs, segs[1:]) if b0 > a1]
    lead = round((segs[0][0] - k1) / 24, 1); tail = round((k2 + 1 - segs[-1][1]) / 24, 1)
    report.append(f"{cid} {was:5.1f} -> {now:5.1f} s | lead -{lead} tail -{tail} | cuts {gaps} | zooms {[(round(s[0]/24,1), s[2], s[3]) for s in segs if s[2] != 1 or s[3] != 1]}" + (f" | x{SPEED[cid]}" if cid in SPEED else ''))
json.dump(out, open('tmp/pace_auto_plan.json', 'w'), indent=1)
print('\n'.join(report))
print('clips', len(out), '| total after', round(sum(sum(x[1] - x[0] for x in s['segs']) / 24 / s['speed'] for s in out.values()), 1), 's')
