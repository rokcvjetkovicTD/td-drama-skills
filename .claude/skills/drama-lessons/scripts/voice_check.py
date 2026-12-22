"""Voice check: does each speaker in a finished clip still sound like their cast voice?
Seedance re-voices every line with its own timing, so the clip is measured where its own subtitles say each person
speaks (logs/<clip>_subs.log, written by finish_clip.sh), and the cast voice is measured in the scene audio where
plan.json says each line is. Pitch is compared per speaker (median of all their speech in the clip).
Run from the ad folder after finish_clip.sh:  python3 voice_check.py <clip_id>
A difference above 12 percent is worth a listen; pitch is only a hint, the editor's ear decides."""
import json, re, subprocess, sys, numpy as np

cid = sys.argv[1]
plan = json.load(open('plan.json')); L = json.load(open('lines.json'))
clip = next(c for l in plan['locations'] for c in l.get('clips', []) if c['id'] == cid)

def pcm(f, a, b):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.2f}', '-to', f'{b:.2f}', '-i', f, '-ac', '1', '-ar', '16000',
                          '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(float) / 32768

def pitches(x, win=2048, hop=160):
    v = []
    for i in range(0, len(x) - win, hop):
        fr = x[i:i + win] * np.hanning(win)
        if np.sqrt((fr ** 2).mean()) < 0.01: continue
        ac = np.correlate(fr, fr, 'full')[win - 1:]; lo, hi = 16000 // 350, 16000 // 70
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]: v.append(16000 / k)
    return v

take, got = {}, {}
for n, (a, b) in clip.get('line_times', {}).items():
    take.setdefault(L[n]['name'], []).extend(pitches(pcm(f"scenes/{cid}.mp3", a, b)))
for row in open(f"logs/{cid}_subs.log", encoding='utf-8'):
    m = re.match(r"\s*([\d.]+)-\s*([\d.]+)\s+(\S+)\s", row)
    if m: got.setdefault(m.group(3), []).extend(pitches(pcm(f"clips/{cid}.mp4", float(m.group(1)), float(m.group(2)))))

flag = 0
print(f"{'name':10s} {'cast Hz':>8} {'clip Hz':>8} {'diff':>6}")
if not take or not got:   # no line_times in plan.json or no subtitle log: nothing was measured, so say so (C20 L07, 2026-12-22)
    print(f"{cid}: VOICE NOT CHECKED: " + ("plan.json has no line_times for this clip" if not take else f"logs/{cid}_subs.log names no speaker"))
    sys.exit(0)
for name in take:
    t, g = take[name], got.get(name, [])
    if len(t) < 20 or len(g) < 20:
        print(f"{name:10s} {'-':>8} {'-':>8}   (under 0.2 s of clear voice: listen instead)"); continue
    ref, val = float(np.median(t)), float(np.median(g)); d = (val - ref) / ref * 100
    mark = '  <- listen' if abs(d) > 12 else ''; flag += bool(mark)
    print(f"{name:10s} {ref:8.0f} {val:8.0f} {d:+5.0f}%{mark}")
print(f"{cid}: VOICE " + ("CHECK, listen to the marked speakers" if flag else "OK (pitch within 12 percent of the cast voice)"))
