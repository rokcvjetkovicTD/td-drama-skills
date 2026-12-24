#!/usr/bin/env python3
"""skip_check.py <video> [--from S] [--to S] [--jobs 4]
Small jumps inside a shot, where there is no cut: the model (or a splice) left a frame of motion out, so a person or the
whole picture moves about twice as far in one step as in the step before it and the step after it. Points are followed
over four frames; a place is listed when most points of one area agree. Cuts are skipped, caption rows are ignored.
HappyWan delivers its clips with one frame a second left out (the step into frames 24, 48, 72 ... of the raw clip is
double), so inside a shot the places come 24 frames apart; it shows only where something moves fast at that moment.
Strongest first. Look at the frames before changing anything: a fast hand or a nod can measure the same.
About 40 s for a 9-minute video. The repair: skip_smooth.py on the raw clip before the cut; on a finished film tools.md, "Small jumps
inside a shot"."""
import argparse, json, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
W, H = 240, 426
LK = dict(winSize=(15, 15), maxLevel=3)

def probe(path):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate,nb_frames',
                                   '-of', 'json', path], capture_output=True, text=True).stdout)['streams'][0]
    a, b = s['r_frame_rate'].split('/'); return float(a) / float(b), int(s['nb_frames'])

def part(job):
    path, first, n, fps = job; cv2.setNumThreads(1)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{first / fps:.6f}', '-i', path, '-frames:v', str(n), '-vf',
                          f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W); d = [np.abs(F[i + 1].astype(np.int16) - F[i]).mean() for i in range(len(F) - 1)]
    mask = np.full((H, W), 255, np.uint8); mask[int(.6 * H):int(.72 * H)] = 0; out = []
    for t in range(1, len(F) - 2):
        if max(d[t - 1], d[t], d[t + 1]) > 16 or d[t] < .3: continue
        p = cv2.goodFeaturesToTrack(F[t], 260, .01, 4, mask=mask)
        if p is None or len(p) < 15: continue
        a, s1, _ = cv2.calcOpticalFlowPyrLK(F[t], F[t + 1], p, None, **LK); b, s0, _ = cv2.calcOpticalFlowPyrLK(F[t], F[t - 1], p, None, **LK)
        c, s2, _ = cv2.calcOpticalFlowPyrLK(F[t + 1], F[t + 2], a, None, **LK); ok = (s0 & s1 & s2).ravel() == 1
        P, now, bef, aft = p[ok, 0], (a - p)[ok, 0], (p - b)[ok, 0], (c - a)[ok, 0]
        n0, near = np.hypot(*now.T), np.maximum(np.hypot(*bef.T), np.hypot(*aft.T))
        hit = (n0 > 1) & (n0 > 1.6 * near + .25) & ((now * (bef + aft)).sum(1) > -.2)
        if hit.sum() < 12: continue
        m = np.median(P[hit], 0); area = np.hypot(*(P - m).T) < 45; share = hit[area].mean() if area.any() else 0
        if share >= .5: out.append((first + t + 1, float(np.median(n0[hit])) * 2, float(np.median(near[hit])) * 2, int(hit.sum()), float(share), m[0] / W, m[1] / H))
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--from', dest='a', type=float, default=0); ap.add_argument('--to', type=float)
    ap.add_argument('--jobs', type=int, default=4); o = ap.parse_args(); fps, total = probe(o.video)
    lo, hi = int(o.a * fps), min(total, int(o.to * fps) if o.to else total); k = -(-(hi - lo) // o.jobs)
    with ProcessPoolExecutor(o.jobs) as ex: L = sum(ex.map(part, [(o.video, max(lo, s - 3), min(k, hi - s) + 3, fps) for s in range(lo, hi, k)]), [])
    best = {}
    for x in sorted(set(L), key=lambda x: -(x[1] - x[2]) * x[4]):
        if not any(abs(x[0] - n) <= 3 for n in best): best[x[0]] = x
    for n, s, r, c, sh, x, y in best.values():
        print(f'{int(n / fps // 60)}:{n / fps % 60:05.2f} frame {n}: moves {s:.1f} px, {r:.1f} px around it ({s / (r + .1):.1f}x), {c} points ({sh:.0%} of the area) at {x:.0%}/{y:.0%}')
    print(f'{len(best)} place(s) in {hi - lo} frames')
