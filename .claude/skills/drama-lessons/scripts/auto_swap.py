#!/usr/bin/env python3
"""Prepare (and run) word swaps for every word qa_gate calls a REAL ERROR in a raw clip.

  python3 auto_swap.py <raw clip.mp4> <clip_id> <first line> <last line> [--run <out.mp4>] [--skip w1,w2]

Run from the ad folder. For each error it finds the wrong word(s) in the clip and the right word(s) in
scenes/<clip_id>.mp3 (faster-whisper medium word times, edges snapped to the nearest energy dip), builds the
--voice lines per speaker (clip line windows against plan.json line_times) and prints the patch_match.py command.
With --run it runs patch_match.py and then qa_gate.py on the result. Check every swap with a tight transcription
and by ear; a fit under x0.75 or over x1.3 is flagged (the word would sound rushed or stretched).

R27 (editor 2026-12-16): only for speech whose mouth is not on screen (voice-over with closed lips, a speaker with
the back to the camera, a line under a listening shot); never over a generated mouth."""
import json, re, subprocess, sys, os
from difflib import SequenceMatcher
import numpy as np

clip, cid, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
run = sys.argv[sys.argv.index('--run') + 1] if '--run' in sys.argv else None
skip = set(sys.argv[sys.argv.index('--skip') + 1].lower().split(',')) if '--skip' in sys.argv else set()
HERE = os.path.dirname(os.path.abspath(__file__)); DA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'drama-ad/scripts')
plan = json.load(open('plan.json')); L = json.load(open('lines.json'))
locs = plan['locations']; locs = locs.values() if isinstance(locs, dict) else locs
C = next(c for l in locs for c in l.get('clips', []) if c['id'] == cid)
lt = C['line_times']
LT = {int(x['line']): (x['t0'], x['t1']) for x in lt} if isinstance(lt, list) else {int(k): tuple(v) for k, v in lt.items()}
ref = f'scenes/{cid}.mp3'
norm = lambda w: re.sub(r'[^a-zäöüß0-9]', '', w.lower())

def pcm(f, a=None, b=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', f'{a:.2f}', '-to', f'{b:.2f}'] if a is not None else []) + \
        ['-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.int16).astype(np.float32) / 32768

from faster_whisper import WhisperModel
M = WhisperModel('medium', device='cpu', compute_type='int8')
def words(f):
    seg, _ = M.transcribe(pcm(f), language='de', word_timestamps=True)
    out = []
    for s in seg:
        for w in (s.words or []):
            for part in re.split(r'[\s-]+', w.word.strip()):
                if norm(part): out.append([norm(part), w.start, w.end])
    return out
CW, TW = words(clip), words(ref)
def rms(f):
    x = pcm(f).astype(float); n = 160
    return np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(x) - n, n)])
RC, RT = rms(clip), rms(ref)
def snap(R, t, lo, hi):
    i0, i1 = max(0, int((t + lo) * 100)), min(len(R) - 1, int((t + hi) * 100))
    if i1 <= i0: return t
    seg = R[i0:i1 + 1]; k = int(np.argmin(seg))
    return (i0 + k) / 100 + 0.005 if seg.max() - seg[k] >= 6 else t

# script tokens with their line
ST = [(norm(w), n) for n in range(a, b + 1) for w in (L[str(n)].get('text') or L[str(n)].get('line')).split() if norm(w)]
def align(W):
    sm = SequenceMatcher(None, [t for t, _ in ST], [w[0] for w in W], autojunk=False)
    m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): m[i1 + k] = (j1 + k, j1 + k + 1)
        elif tag == 'replace':
            if i2 - i1 == j2 - j1:
                for k in range(i2 - i1): m[i1 + k] = (j1 + k, j1 + k + 1)
            else:
                for k in range(i1, i2): m[k] = (j1, j2)
    return m
MC, MT = align(CW), align(TW)
def span(W, m, idx):
    js = [m[i] for i in idx if i in m]
    if not js: return None
    j1, j2 = min(j for j, _ in js), max(j for _, j in js)
    return j1, j2, W[j1][1], W[j2 - 1][2]

# qa_gate errors
q = subprocess.run(['python3', f'{DA}/qa_gate.py', clip, ref, str(a), str(b)], capture_output=True, text=True)
errs = re.findall(r"REAL ERROR line (\d+) ~([\d.]+)s: script '(.*?)'\s+heard '(.*?)'", q.stdout + q.stderr)
print(f'{len(errs)} error(s) from qa_gate')
patches, tagof = [], {}
for ln, t, sw, hw in errs:
    ln, t = int(ln), float(t); toks = [norm(x) for x in sw.split()]
    if any(x in skip for x in toks): print(f'  skip {sw}'); continue
    cand = [i for i in range(len(ST) - len(toks) + 1) if ST[i][1] == ln and [ST[i + k][0] for k in range(len(toks))] == toks]
    if not cand: print(f"  NOT FOUND in the script line {ln}: '{sw}'"); continue
    best = None
    for i in cand:
        sc = span(CW, MC, range(i, i + len(toks)))
        if sc and (best is None or abs(sc[2] - t) < abs(best[1][2] - t)): best = (i, sc)
    if not best: print(f"  NOT ALIGNED in the clip: '{sw}'"); continue
    i, (cj1, cj2, c0, c1) = best
    st = span(TW, MT, range(i, i + len(toks)))
    if not st: print(f"  NOT ALIGNED in the take: '{sw}'"); continue
    tj1, tj2, r0, r1 = st
    pc = CW[cj1 - 1][2] if cj1 > 0 else 0; nc = CW[cj2][1] if cj2 < len(CW) else 1e9
    pt = TW[tj1 - 1][2] if tj1 > 0 else 0; nt = TW[tj2][1] if tj2 < len(TW) else 1e9
    c0s = snap(RC, c0, max(-0.10, pc - c0 - 0.02), 0.03); c1s = snap(RC, c1, -0.03, min(0.12, nc - c1 + 0.03))
    r0s = snap(RT, r0, max(-0.10, pt - r0 - 0.02), 0.03); r1s = snap(RT, r1, -0.03, min(0.12, nt - r1 + 0.03))
    name = L[str(ln)].get('name', 'X'); tag = name[0].upper(); tagof[tag] = name
    fit = (c1s - c0s) / max(0.01, r1s - r0s)
    near = SequenceMatcher(None, norm(sw), norm(hw)).ratio() >= 0.75
    label = re.sub(r'[^A-Za-zäöüÄÖÜß]', '', sw.title())
    flag = '  <-- FIT' if fit < 0.75 or fit > 1.3 else ''
    print(f"  line {ln} {name:7s} '{hw}' -> '{sw}': clip {c0s:.2f}-{c1s:.2f} ({' '.join(w[0] for w in CW[cj1:cj2])}) | take {r0s:.2f}-{r1s:.2f} ({' '.join(w[0] for w in TW[tj1:tj2])}) | fit x{fit:.2f}{flag}")
    patches.append((c0s, f"{tag},{c0s:.2f},{c1s:.2f},{ref},{r0s:.2f},{r1s:.2f},{label}{'' if near else ',notilt'}"))
# voice lines: each speaker's lines, clip window against the take window, wrong words left in (averaged out)
voices = {}
for n in range(a, b + 1):
    idx = [i for i, (_, k) in enumerate(ST) if k == n]; sc = span(CW, MC, idx)
    if not sc or n not in LT: continue
    tag = L[str(n)].get('name', 'X')[0].upper()
    voices.setdefault(tag, ([], []))[0].append(f'{sc[2]:.2f}-{sc[3]:.2f}'); voices[tag][1].append(f'{LT[n][0]:.2f}-{LT[n][1]:.2f}')
used = {p.split(',')[0] for _, p in patches}
args = []
for tag, (cr, rr) in voices.items():
    if tag in used: args += ['--voice', f"{tag}|{','.join(cr)}|{ref}|{','.join(rr)}"]
args += [p for _, p in sorted(patches)]
print('ARGS:', ' '.join(f'"{x}"' if not x.startswith('--') else x for x in args))
if run and patches:
    r = subprocess.run(['python3', f'{HERE}/patch_match.py', clip, run] + args, capture_output=True, text=True)
    print('\n'.join(l[:230] for l in (r.stdout + r.stderr).strip().split('\n')[-(len(patches) + 3):]))
    q = subprocess.run(['python3', f'{DA}/qa_gate.py', run, ref, str(a), str(b)], capture_output=True, text=True)
    print('\n'.join(l for l in (q.stdout + q.stderr).split('\n') if 'ERROR' in l or 'SPEECH' in l))
