#!/usr/bin/env python3
"""even_slide.py <raw.mp4> <out.mp4> [--box x0,y0,x1,y1] [--half 12] [--jobs 3]
A camera slide or push-in at an even speed. HappyWan leaves one frame a second out; skip_smooth.py turns that double step
into three steps a third faster, which is enough for a hand or a head, but in a camera move of 3 px a frame or more it is
still seen as a small pulse. Here each double step is spread over 2 x half + 1 frames (Hann window, about 10 % faster at
most) and the frames of that stretch are made anew between their two real neighbours (skip_smooth.make); every other frame
stays the real one. Give it the untouched raw clip, not its _smooth version. Same number of frames, same length; for silent
clips only (lips would shift by up to half a frame).
--box: the part of the picture whose points are followed, in pixels (the table and the products); default the whole frame.
Prints the steps before and after: afterwards no step may differ from its neighbours by more than they do from theirs.
C20_NEIGHBOUR_EN S38a (2026-12-28): 4.8 / 10.0 / 5.1 px became 5.1 / 5.3 / 5.4; the label stayed as sharp as in the raw."""
import argparse, json, multiprocessing, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import skip_smooth as K

def read(f):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', f], capture_output=True, text=True, check=True).stdout)['streams'][0]; w, h = s['width'], s['height']
    return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, w * h * 3 // 2), w, h, s['r_frame_rate']
def write(frames, w, h, rate, src, out, sound=True):
    """same picture tags as the source; its sound copied when it has one, unless sound=False"""
    t = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_range,color_space,color_transfer,color_primaries', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
    tags = sum(([o, t[k]] for k, o in (('color_range', '-color_range'), ('color_space', '-colorspace'), ('color_transfer', '-color_trc'), ('color_primaries', '-color_primaries')) if t.get(k, 'unknown') != 'unknown'), [])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{w}x{h}', '-r', rate, '-i', '-', '-i', src, '-map', '0:v', *(['-map', '1:a?'] if sound else []), '-c:v', 'libx264', '-crf', '8', '-preset', 'medium', '-pix_fmt', 'yuv420p', *tags, '-c:a', 'copy', out], input=frames.tobytes(), check=True)
def steps(R, w, h, box):
    m = np.zeros((h, w), np.uint8); x0, y0, x1, y1 = box or (0, 0, w, h); m[y0:y1, x0:x1] = 255; g = [r[:w * h].reshape(h, w) for r in R]; o = []
    for a, b in zip(g, g[1:]):
        p = cv2.goodFeaturesToTrack(a, 250, .01, 5, mask=m)
        if p is None: o.append(0.); continue
        q, s, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=4); r, _, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, winSize=(21, 21), maxLevel=4)
        k = (s.ravel() == 1) & (np.abs(r - p).reshape(-1, 2).max(1) < .3); o.append(float(np.median(np.hypot(*(q - p).reshape(-1, 2)[k].T))) if k.sum() > 7 else 0.)
    return np.array(o)
def between(j):
    """the frame at x (not whole) between its two real neighbours"""
    i, x = j; k = int(x); A, B = K.Y(k), K.Y(k + 1); F = K.G['F']; f = K.G['flow']
    return i, K.make(dict(i=k, a=K.rgb(F[k]), b=K.rgb(F[k + 1]), fa=K.med(f.calc(A, B, None)), fb=K.med(f.calc(B, A, None))), float(x - k))[0]

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('out'); ap.add_argument('--box'); ap.add_argument('--half', type=int, default=12); ap.add_argument('--jobs', type=int, default=3); o = ap.parse_args()
    box = [int(v) for v in o.box.split(',')] if o.box else None; R, w, h, rate = read(o.raw); n = len(R); v = steps(R, w, h, box)
    print('steps before:', ' '.join(f'{x:.1f}' for x in v)); D = [k for k in range(2, len(v) - 2) if v[k] > max(1.35 * np.median([v[k - 2], v[k - 1], v[k + 1], v[k + 2]]), 1.)]
    if not D: sys.exit('no double step in the camera move: nothing to do')
    u = v.copy()
    for k in D: u[k] = (v[k - 1] + v[k + 1]) / 2
    f = np.hanning(9)[1:-1]; u = np.convolve(np.pad(u, 3, mode='edge'), f / f.sum(), 'valid'); t = v.copy()
    for k in D:
        a, b = max(0, k - o.half), min(len(v), k + o.half + 1); q = np.hanning(2 * o.half + 3)[1:-1][a - (k - o.half):][:b - a]; c = (v[a:b].sum() - u[a:b].sum()) / max((u[a:b] * q).sum(), 1e-6); t[a:b] = u[a:b] * (1 + c * q)
        print(f'  double step into frame {k + 1}: spread over frames {a}-{b}, at most {100 * c:.0f} % faster')
    P, Q = np.r_[0, np.cumsum(v)], np.r_[0, np.cumsum(t)]; T = np.interp(Q, P + np.arange(n) * 1e-6, np.arange(n)); T[0], T[-1] = 0, n - 1; O = R.copy(); J = []
    for i, x in enumerate(T):
        if abs(x - round(x)) < .02: O[i] = R[int(round(x))]
        else: J.append((i, float(x)))
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(o.out))) as tmp:
        raw = tmp + '/raw.yuv'; R.tofile(raw)
        with ProcessPoolExecutor(o.jobs, mp_context=multiprocessing.get_context('spawn'), initializer=K.setup, initargs=(raw, w, h, K.model())) as ex:   # spawn: a fork after OpenCV has run its threads hangs
            for i, y in ex.map(between, J): O[i] = y
    write(O, w, h, rate, o.raw, o.out); print(f'{o.out}: {len(J)} of {n} frames made between their neighbours'); print('steps after: ', ' '.join(f'{x:.1f}' for x in steps(read(o.out)[0], w, h, box)))
