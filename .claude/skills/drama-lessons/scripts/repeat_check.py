#!/usr/bin/env python3
"""Before a final goes out: does the cut show the same footage twice, a frozen picture or black? (CC rejection of C20
video 15: ten closing shots replayed scene footage.)
    python3 repeat_check.py <video.mp4>
Repeat: at least 8 frames in a row that match another place of the cut (same offset, at least 2 s apart; 60x106 gray,
the caption band left out, correlation above 0.995). Frozen: 12 or more frames in a row that hardly change (mean step
under 0.12 levels; a push-in over a still picture is not caught, look at the last shot). Black: 2 or more frames under
level 20. Every second frame is compared, about a minute for a 9 minute film. A deliberate later product shot shows up
as a repeat too: look at the frames before you judge. Proved on C20 v38: it named every scene shot the reviewer had
listed, at the same times."""
import subprocess, sys, numpy as np
f = sys.argv[1]; W, H = 60, 106
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
G = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32); n = len(G)
want = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
if want.isdigit() and n < int(want) - 2: print(f'FAIL {f}: only {n} of {want} frames could be read (is it still being written?): the rest was not checked'); sys.exit(2)
k = np.ones((H, W), bool); k[int(H * .55):int(H * .80)] = False
X = G[:, k]; step = np.abs(np.diff(X, axis=0)).mean(1); mean = X.mean(1)
t = lambda i: f'{int(i / 1440)}:{i / 24 % 60:05.2f}'
def runs(mask, least):
    i = np.where(mask)[0]
    return [(r[0], r[-1]) for r in np.split(i, np.where(np.diff(i) > 1)[0] + 1) if len(r) >= least] if len(i) else []
V = X - mean[:, None]; V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-6
found = []; open_ = {}
for a in range(0, n, 800):                                        # every second frame against all; blocks keep it small
    S = V[a:a + 800:2] @ V.T
    for r in range(S.shape[0]):
        i = a + 2 * r; m = np.where(S[r] > 0.995)[0]; m = m[m > i + 48]; now = {int(j - i) for j in m}
        for d in list(open_):
            if d not in now:
                s0, e0 = open_.pop(d)
                if e0 - s0 >= 6: found.append((s0, e0 + 1, d))
        for d in now: open_[d] = (open_[d][0], i) if d in open_ else (i, i)
found += [(s, e + 1, d) for d, (s, e) in open_.items() if e - s >= 6]
best = []                                                          # one line per pair of places
for s, e, d in sorted(found, key=lambda r: -(r[1] - r[0])):
    if not any(abs(s - b[0]) < 60 and abs((s + d) - (b[0] + b[2])) < 60 for b in best): best.append((s, e, d))
print(f'{f}: {n} frames ({t(n)})')
for s, e, d in sorted(best): print(f'REPEAT {t(s)}-{t(e + 1)} is shown again at {t(s + d)}-{t(e + d + 1)} ({e - s + 1} frames)')
for s, e in runs(step < 0.12, 12): print(f'FROZEN {t(s)}-{t(e + 1)} ({e - s + 2} frames)')
for s, e in runs(mean < 20, 2): print(f'BLACK {t(s)}-{t(e + 1)} ({e - s + 1} frames)')
print(f'{len(best)} repeat(s), {len(runs(step < 0.12, 12))} frozen, {len(runs(mean < 20, 2))} black')
