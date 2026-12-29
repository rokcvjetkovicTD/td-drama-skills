#!/usr/bin/env python3
"""Before a final goes out: does the cut show the same footage twice, a frozen picture or black? (CC rejection of C20
video 15: ten closing shots replayed scene footage.)
    python3 repeat_check.py <video.mp4> [--lists edl_a.json edl_b.json edl_c.json@270.125 ...]
    python3 repeat_check.py <final.mp4> --lists final/package.json
    python3 repeat_check.py <film.mp4> --lists edl_final.json       the edit list of assemble_sync.py / roughcut.py ("clips"), from the ad folder
--lists: the shot lists of the film's parts in their order (@ = the part's second in the film, else it follows the one
before). Then every repeat says what it is: THE SAME FOOTAGE (a fault: two places show the same frames of one clip) or two
moments of someone who keeps still (no fault). Run it so on every rough cut, not only at the end: C20_GIFTTAG_EN had two
memory inserts from act 2 in an approved scene (2026-12-28), found eight versions later.
With --lists the shots are also compared by their source: SAME FRAMES names every two shots that use the same 8 or more
frames of one clip, for certain. The picture alone is not enough: a label over the shot or another grade hides a repeat
(C20_GIFTTAG_EN: the zip of the dress at 2:58 and 6:09, on the edge of the threshold, was in the film the editor had
approved). The final's own list is package.json, it covers every shot.
Repeat: at least 8 frames in a row that match another place of the cut (same offset, at least 2 s apart; 60x106 gray,
the caption band left out, correlation above 0.995). Frozen: 12 or more frames in a row that hardly change (mean step
under 0.12 levels; a push-in over a still picture is not caught, look at the last shot). Still: for 1.2 s or more less than 2.5
percent of the picture moves, the camera neither: an insert that reads as a photo although it is a clip (C20_NEIGHBOUR_EN 8:30, three
gifts with a thread of steam, 3 s: the editor saw 'a static picture instead of an insert'; the pouch at 5:42 was the second). Give it a
hand or a camera move: a free one is still_move.py. Black: 2 or more frames under level 20. Every second frame is compared, about a minute for a 9 minute film. A deliberate later product shot shows up
as a repeat too: look at the frames before you judge. Proved on C20 v38: it named every scene shot the reviewer had
listed, at the same times."""
import argparse, json, os, re, subprocess, sys, numpy as np
ap = argparse.ArgumentParser(usage=__doc__); ap.add_argument('video'); ap.add_argument('--lists', nargs='+', default=[]); a_ = ap.parse_args(); f = a_.video; W, H = 60, 106; SRC = []; at = 0
def cut(C):                                                        # assemble_sync.py's edit list: its out frame is shown too; an out behind the clip's end is its last frame
    nb = lambda c: int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', c['file']], capture_output=True, text=True).stdout.strip().strip(',') or 10 ** 6)
    return [dict(c, out=(min(nb(c) - 1, round(c['out'] * 24)) + 1) / 24) for c in C]
TAKE = []                                                          # film frame, frames, clip with its take, first source frame
for x in a_.lists:                                                 # which frame of which clip every film frame shows
    p, _, s = x.partition('@'); at = round(float(s) * 24) if s else at; L = json.load(open(p, encoding='utf-8'))
    for q in L['shots'] if 'shots' in L else cut(L['clips']) if 'clips' in L else [q for v in L['parts'].values() for q in v]:
        if 'from' in q: at = round(q['from'] * 24)
        fa, fb = round(q['in'] * 24), round(q['out'] * 24); SRC.append((at, fb - fa, re.sub(r'(_t\d+x?)?(_smooth|_clean|_pic|_steady)*(\.\w+)?$', '', os.path.basename(q.get('pic') or q.get('clip') or q.get('file') or '?')), fa))
        TAKE.append((at, fb - fa, re.sub(r'(_smooth|_clean|_pic|_steady)*(\.\w+)?$', '', os.path.basename(q.get('pic') or q.get('clip') or q.get('file') or '?')), fa)); at += fb - fa
def what(i, j):
    if not SRC: return ''
    (k, u), (m, v) = (next(((k, fa + x - t0) for t0, n_, k, fa in SRC if t0 <= x < t0 + n_), ('?', -9999)) for x in (int(i), int(j)))
    if k == m != '?' and abs(u - v) <= 3: return f': THE SAME FOOTAGE, {k} from {u / 24:.2f} s'
    return f': two moments of {k} ({u / 24:.2f} and {v / 24:.2f} s), someone keeps still: no fault' if k == m else f': {k} {u / 24:.2f} s and {m} {v / 24:.2f} s look alike: look at both'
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
for s, e, d in sorted(best): print(f'REPEAT {t(s)}-{t(e + 1)} is shown again at {t(s + d)}-{t(e + d + 1)} ({e - s + 1} frames){what((s + e) // 2, (s + e) // 2 + d)}')
for s, e in runs(step < 0.12, 12): print(f'FROZEN {t(s)}-{t(e + 1)} ({e - s + 2} frames)')
still = np.zeros(n, bool); w = 29                                  # near-still shots: in 1.2 s fewer than 2.5 % of the pixels change by more than 6 levels
from scipy.ndimage import maximum_filter1d, minimum_filter1d
for a in range(0, n - w + 1, 1000):
    q = X[a:a + 1000 + w - 1]; m = len(q) - w + 1; share = ((maximum_filter1d(q, w, axis=0) - minimum_filter1d(q, w, axis=0))[w // 2:w // 2 + m] > 6).mean(1)
    for i in np.where(share < .025)[0]:
        if mean[a + i:a + i + w].min() >= 20: still[a + i:a + i + w] = True
for s, e in runs(still, w): print(f'STILL {t(s)}-{t(e + 1)} ({e - s + 1} frames): nothing moves there, the camera neither; it reads as a photo')
for s, e in runs(mean < 20, 2): print(f'BLACK {t(s)}-{t(e + 1)} ({e - s + 1} frames)')
same = 0                                                           # the same source frames in two shots, whatever lies over them
for x, (t0, n0, k0, f0) in enumerate(TAKE):
    for t1, n1, k1, f1 in TAKE[x + 1:]:
        o = min(f0 + n0, f1 + n1) - max(f0, f1); one = k0 == k1 or k0.split('_t')[0] == k1.split('_t')[0] and ('_t' in k0) != ('_t' in k1)
        if one and k0 != '?' and o >= 8: same += 1; u = max(f0, f1); print(f'SAME FRAMES {k0} {u / 24:.2f}-{(u + o) / 24:.2f} s is used twice: {t(t0 + u - f0)} and {t(t1 + u - f1)} ({o} frames)')
if TAKE:
    c = np.zeros(n, bool)
    for t0, n0, _, _ in TAKE: c[t0:t0 + n0] = True
    for s, e in runs(~c, 2): print(f'WARN no shot list for {t(s)}-{t(e + 1)}: there only the picture was compared')
print(f'{same} time(s) the same source frames, ' if TAKE else '', end=''); print(f'{len(best)} repeat(s), {len(runs(step < 0.12, 12))} frozen, {len(runs(still, w))} still, {len(runs(mean < 20, 2))} black')
