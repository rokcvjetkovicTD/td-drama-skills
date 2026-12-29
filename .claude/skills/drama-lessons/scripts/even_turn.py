#!/usr/bin/env python3
"""even_turn.py --check <clip or film.mp4> [...]          only looks: `WARN turn` for every place where a part of the picture stands still
                                                       on every 4th frame and moves on the three between (finish_wan.sh runs it)
even_turn.py <raw.mp4> <out.mp4> [--frames a-b] [--box x0,y0,x1,y1] [--jobs 3]        the same movement at an even speed
A HappyWan clip made from a first frame can move in fours: slow, double, slow, stop (its steps 2.5 / 4.8 / 2.2 / 0.0 px). A slow
head turn then stutters six times a second although every still of it is perfect and the picture as a whole looks calm, so
neither skip_smooth.py (one double step a second) nor a look at the frames finds it. Here the way the moving part has gone is
spread evenly over the same frames: each new frame is made between its two real neighbours (skip_smooth.make), the parts that
stand still keep the real bytes. Same number of frames, same length, same sound. For silent shots only: a frame moves by up to
one and a half, which lips on a word would show; order a spoken shot again when it reads.
--frames and --box: the stretch and the moving part in pixels, when the ones found by itself are not right.
C20_NEIGHBOUR_EN S29jF (2026-12-29, Sarah turns to the window): 1.9 4.9 2.4 0.0 2.5 4.8 2.1 0.0 became 2.1 2.3 2.4 2.5 2.4 2.3 2.3 2.1."""
import argparse, multiprocessing, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import even_slide as E, skip_smooth as K
W, TX, TY = 480, 6, 10

def size(f): return [int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout.strip().strip(',').split(',')]
def count(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().strip(','))
def tiles(j):
    """the mean step of the edges in every tile (10 rows, 6 columns) and the change of the picture, from frame a to a + n"""
    f, a, n, H = j; cv2.setNumThreads(1); s = max(0, a - 30); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST); o, c, prev = [], [], None
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-ss', f'{max(0, (s - .5)) / 24:.6f}', '-i', f, '-an', '-vf', f"select='gte(n\\,{a - s})',scale={W}:{H},format=gray", '-frames:v', str(n + 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H)) == W * H:
        g = np.frombuffer(b, np.uint8).reshape(H, W)
        if prev is not None:
            m = np.hypot(*np.moveaxis(d.calc(prev, g, None), 2, 0)); h = H // TY; z = cv2.GaussianBlur(prev, (3, 3), 0); e = (np.abs(cv2.Sobel(z, cv2.CV_16S, 1, 0)) + np.abs(cv2.Sobel(z, cv2.CV_16S, 0, 1)) > 40).astype(np.float32)
            k = lambda x: x[:h * TY].reshape(TY, h, TX, W // TX).mean((1, 3)); q = k(e); o.append(np.where(q > .06, k(m * e) / np.maximum(q, .01), np.nan)); c.append(float(np.abs(g.astype(np.int16) - prev).mean()))      # only where there are edges to follow: a bare wall gives noise
        prev = g
    p.wait(); return a, np.array(o, np.float32), c
def look(f, jobs=4):
    """places that move in fours: (first, last frame, still / moving, px a step, the tiles)"""
    w, h = size(f); H = round(h * W / w / 2) * 2; n = count(f); J = [(f, a, min(520, n - 1 - a), H) for a in range(0, n - 1, 520)]; v, c = np.zeros((n, TY, TX), np.float32), np.zeros(n)
    with ProcessPoolExecutor(min(jobs, len(J)), mp_context=multiprocessing.get_context('spawn')) as ex:
        for a, x, y in (ex.map(tiles, J) if len(J) > 1 else map(tiles, J)): v[a + 1:a + 1 + len(x)] = x; c[a + 1:a + 1 + len(y)] = y
    cut = [0] + [i for i in range(1, n) if c[i] > 12 and c[i] > 3 * max(np.median(c[max(1, i - 6):i + 7]), .3)] + [n]; G = []
    for a, b in zip(cut, cut[1:]):
        for s in range(a + 1, b - 19, 2):
            x = v[s:s + 20].reshape(20, -1); m = np.nan_to_num(x.mean(0), nan=0.); hit = []      # a part without edges in one of its frames is left out
            for t in np.argsort(m)[::-1][:8]:
                if m[t] < .45: break
                ph = np.array([np.median(x[p::4, t]) for p in range(4)]); k = int(ph.argmin()); rest = np.delete(ph, k)
                if ph[k] < .12 * rest.mean() and (x[k::4, t] < .4 * np.median(rest)).all(): hit.append((int(t), (s + k) % 4, float(ph[k] / rest.mean()), float(m[t])))
            if hit:
                if G and G[-1]['cut'] == a and s <= G[-1]['b'] and hit[0][1] == G[-1]['ph']: g = G[-1]; g['b'] = s + 19; g['t'] |= {q[0] for q in hit}; g['r'].append(hit[0][2]); g['m'].append(hit[0][3])
                else: G.append(dict(cut=a, end=b, a=s, b=s + 19, ph=hit[0][1], t={q[0] for q in hit}, r=[hit[0][2]], m=[hit[0][3]]))
    return G, H, n
def motion(R, w, h, box):
    x0, y0, x1, y1 = box; F = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = [np.ascontiguousarray(r[:w * h].reshape(h, w)[y0:y1, x0:x1]) for r in R]
    return np.array([np.percentile(np.hypot(*np.moveaxis(F.calc(p, q, None), 2, 0)), 92) for p, q in zip(g, g[1:])])
def even(raw, out, places, jobs):
    R, w, h, rate = E.read(raw); n = len(R); T = np.arange(n, dtype=float); before = {}
    for a, b, box in places:
        v = np.maximum(motion(R, w, h, box) - .08, 0) + 1e-3; t = np.convolve(np.pad(v, 2, mode='edge'), np.array([.5, 1, 1, 1, .5]) / 4, 'valid'); t = np.convolve(np.pad(t, 1, mode='edge'), [.25, .5, .25], 'valid')      # the mean over a whole four
        P, Q = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(t)]; Q += P[a] - Q[a]; T[a:b + 1] = np.interp(Q[a:b + 1], P, np.arange(n)); before[a, b, box] = v
        if b < n - 1: T[b] = b
    T = np.maximum.accumulate(T); O = R.copy(); J = []
    for i, x in enumerate(T):
        if abs(x - round(x)) < .04: O[i] = R[int(round(x))]
        else: J.append((i, float(x)))
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as tmp:
        y = tmp + '/raw.yuv'; R.tofile(y)
        with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context('spawn'), initializer=K.setup, initargs=(y, w, h, K.model())) as ex:
            for i, z in ex.map(E.between, J): O[i] = z
    E.write(O, w, h, rate, raw, out); N = E.read(out)[0]
    for (a, b, box), v in before.items(): print(f'frames {a}-{b}, part {box}\n  before:', ' '.join(f'{x:.1f}' for x in v[a:b]), '\n  after: ', ' '.join(f'{x:.1f}' for x in motion(N, w, h, box)[a:b]))
    print(f'{out}: {len(J)} of {n} frames made between their neighbours, none moved by more than {np.abs(T - np.arange(n)).max():.1f} frames')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--check', action='store_true'); ap.add_argument('--frames'); ap.add_argument('--box'); ap.add_argument('--jobs', type=int, default=3); o = ap.parse_args(); at = lambda i: f'{int(i / 24 // 60)}:{i / 24 % 60:05.2f}'
    if o.check:
        for f in o.files:
            for g in look(f, o.jobs)[0]: print(f"WARN turn  {f}: frames {g['a']}-{g['b']} ({at(g['a'])}-{at(g['b'])}) a part of the picture stands still on every 4th frame ({np.mean(g['r']):.2f} of the steps between, {np.mean(g['m']):.1f} px a step): a slow turn stutters. Silent shot: python3 even_turn.py {f} <out.mp4> (standing step 7)")
        sys.exit()
    raw, out = o.files; (w, h), (G, H, n) = size(raw), look(raw, o.jobs)
    if not G and not (o.frames and o.box): sys.exit('nothing moves in fours: nothing to do (--frames and --box to force it)')
    P = []
    for g in G or [dict(a=0, b=n - 1, cut=0, end=n, t=set())]:
        r, c = [t // TX for t in g['t']] or [0], [t % TX for t in g['t']] or [0]; z = w / W
        box = tuple(int(x) for x in o.box.split(',')) if o.box else tuple(int(x * z) for x in (max(0, min(c) * 80 - 40), max(0, min(r) * (H // TY) - 40), min(W, max(c) * 80 + 120), min(H, max(r) * (H // TY) + H // TY + 40)))
        a, b = (int(x) for x in o.frames.split('-')) if o.frames else (max(g['cut'], g['a'] - 8), min(g['end'] - 1, g['b'] + 8)); P.append((a, min(b, n - 1), box))
        if o.frames: break
    even(raw, out, P, o.jobs)
