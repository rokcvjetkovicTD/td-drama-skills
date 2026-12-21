#!/usr/bin/env python3
"""Raw clip against its take, before finish_clip: words with times, cuts, and each speaker's voice.

  python3 take_vs_clip.py <raw clip.mp4> <clip_id>      (run from the ad folder)

Prints the clip's words with timestamps (faster-whisper medium), the scene-cut times, and per script line the
speaker's median pitch and average spectrum in the clip against the same line in scenes/<clip_id>.mp3
(plan.json line_times). The clip's lines are found by splitting its words in script order by word count.
A pitch difference above 12 percent or a spectrum match under 0.9 is worth a listen."""
import json, os, re, subprocess, sys
import numpy as np

clip, cid = sys.argv[1], sys.argv[2]
plan = json.load(open('plan.json')); L = json.load(open('lines.json'))
locs = plan['locations']; locs = locs.values() if isinstance(locs, dict) else locs
C = next(c for l in locs for c in l.get('clips', []) if c['id'] == cid)

def pcm(f, a=None, b=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', f'{a:.2f}', '-to', f'{b:.2f}'] if a is not None else []) + \
        ['-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.int16).astype(np.float32) / 32768

def pitch(x, win=2048, hop=160):
    v = []; x = x.astype(float)
    for i in range(0, len(x) - win, hop):
        fr = x[i:i + win] * np.hanning(win)
        if np.sqrt((fr ** 2).mean()) < 0.01: continue
        ac = np.correlate(fr, fr, 'full')[win - 1:]; lo, hi = 16000 // 350, 16000 // 70
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]: v.append(16000 / k)
    return float(np.median(v)) if v else 0.0

def ltas(x, win=1024, hop=256):
    S = []; x = x.astype(float)
    for i in range(0, len(x) - win, hop):
        fr = x[i:i + win] * np.hanning(win)
        if np.sqrt((fr ** 2).mean()) < 0.01: continue
        S.append(np.abs(np.fft.rfft(fr)) ** 2)
    if not S: return np.zeros(24)
    S = np.mean(S, 0); f = np.fft.rfftfreq(win, 1 / 16000); e = np.geomspace(150, 6000, 25)
    v = np.array([10 * np.log10(S[(f >= a) & (f < b)].mean() + 1e-12) for a, b in zip(e[:-1], e[1:])])
    return v - v.mean()

from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
# the ad's language: plan.json "language", else project.json "lang" (as subs_tv.py and take_squeak.py), else Whisper
# detects it. A German default turned an English ad's words into a German translation (C20_GIFTTAG_EN L05b, L05d).
lang = plan.get('language') if isinstance(plan.get('language'), str) else None
if not lang and os.path.exists('project.json'): lang = json.load(open('project.json')).get('lang')
seg, _ = m.transcribe(pcm(clip), language=lang[:2].lower() if lang else None, word_timestamps=True)
W = [(w.word.strip(), w.start, w.end) for s in seg for w in (s.words or [])]
print('WORDS:', ' '.join(f"{a}[{b:.2f}-{c:.2f}]" for a, b, c in W))
cuts = re.findall(r'lavfi\.scd\.time: ([0-9.]+)', subprocess.run(
    ['ffmpeg', '-i', clip, '-vf', 'scdet=threshold=8', '-f', 'null', '-'], capture_output=True, text=True).stderr)
print('CUTS:', ' '.join(f'{float(c):.2f}' for c in cuts))
i = 0
for n in sorted(C.get('line_times', {}), key=int):
    a, b = C['line_times'][n]; txt = L[n].get('text') or L[n].get('line') or ''
    k = len(txt.split()); ws = W[i:i + k]; i += k
    if not ws: print(f'line {n}: no words found'); continue
    t0, t1 = ws[0][1], ws[-1][2]
    rp, cp = pitch(pcm(f'scenes/{cid}.mp3', a, b)), pitch(pcm(clip, t0, t1))
    r = float(np.corrcoef(ltas(pcm(f'scenes/{cid}.mp3', a, b)), ltas(pcm(clip, t0, t1)))[0, 1])
    d = 100 * (cp - rp) / rp if rp else 0
    flag = '  <-- listen' if abs(d) > 12 or r < 0.9 else ''
    print(f"line {n} {L[n].get('name','?'):8s} clip {t0:5.2f}-{t1:5.2f} | pitch take {rp:4.0f} clip {cp:4.0f} ({d:+.0f}%) | spectrum {r:.2f}{flag}")
