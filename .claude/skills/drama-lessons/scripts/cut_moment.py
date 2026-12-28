#!/usr/bin/env python3
"""cut_moment.py <raw.mp4> <a> <b> <out.mp4> [--n 4] [--box x0,y0,x1,y1] [--sheet sheet.jpg]
cut_moment.py <raw.mp4> --find <a0>-<a1> <b0>-<b1> [--box x0,y0,x1,y1]
Takes one moment out of a SILENT shot of one take: the frames up to a, n in-between frames (skip_smooth.make), the frames
from b on. No cut is seen, because the person stands the same way in a and in b. Made for a silent face under a
voice-over whose lips part for a second although the prompt keeps them closed: it reads as if she spoke the voice-over.
Look at the mouth on a strip first (every third frame), choose a and b on both sides of the moment, let --find name the
pair with the least movement in the box (the face), then look at --sheet. Up to about 6 px on the face is not seen;
more: another pair, or the shot again. Only time is changed: nothing is painted into a frame.
C20_NEIGHBOUR_EN S38b (2026-12-28): frames 23-45 out (lips open), 5 px on the face, 4 new frames, no join visible."""
import argparse, os, sys, tempfile
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import skip_smooth as K; from even_slide import read, write

def moved(a, b, w, h, box, flow):
    f = flow.calc(a[:w * h].reshape(h, w), b[:w * h].reshape(h, w), None); x0, y0, x1, y1 = box or (w // 6, h // 12, w * 5 // 6, h // 2); return float(np.median(np.hypot(f[..., 0], f[..., 1])[y0:y1, x0:x1]))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('rest', nargs='*'); ap.add_argument('--find', nargs=2); ap.add_argument('--n', type=int, default=4); ap.add_argument('--box'); ap.add_argument('--sheet'); o = ap.parse_args()
    box = [int(v) for v in o.box.split(',')] if o.box else None; R, w, h, rate = read(o.raw); flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    if o.find:
        (a0, a1), (b0, b1) = ([int(v) for v in s.split('-')] for s in o.find); r = sorted((moved(R[a], R[b], w, h, box, flow), a, b) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)); print('least movement in the box:', ' | '.join(f'{a} > {b}: {m:.1f} px' for m, a, b in r[:6])); sys.exit()
    if len(o.rest) != 3: ap.error('give <a> <b> <out.mp4>, or --find')
    a, b, out = int(o.rest[0]), int(o.rest[1]), o.rest[2]
    if not 0 <= a < b < len(R): sys.exit(f'FAIL frames {a} and {b}: the clip has {len(R)}')
    m = moved(R[a], R[b], w, h, box, flow); print(f'movement in the box between {a} and {b}: {m:.1f} px' + ('' if m <= 6 else '   WARN more than 6 px: look at the join closely, or take another pair (--find)'))
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as tmp:
        raw = tmp + '/two.yuv'; R[[a, b]].tofile(raw); K.setup(raw, w, h, K.model()); F = K.G['F']; A, B = K.Y(0), K.Y(1)
        p = dict(i=0, a=K.rgb(F[0]), b=K.rgb(F[1]), fa=K.G['flow'].calc(A, B, None), fb=K.G['flow'].calc(B, A, None)); new = [K.make(p, (k + 1) / (o.n + 1))[0] for k in range(o.n)]
    O = np.concatenate([R[:a + 1]] + ([np.stack(new)] if new else []) + [R[b:]]); write(O, w, h, rate, o.raw, out, sound=False)   # the raw's own sound would no longer fit; finish_wan.sh lays the place's air
    print(f'{out}: {len(O)} frames ({len(R)} before, {b - a - 1} taken out, {o.n} made); the join lies at frames {a}-{a + o.n + 1}')
    if o.sheet: cv2.imwrite(o.sheet, np.hstack([cv2.resize(np.clip(K.rgb(O[i]), 0, 255).astype(np.uint8)[..., ::-1], (240, 240 * h // w), interpolation=cv2.INTER_AREA) for i in range(max(0, a - 1), min(len(O), a + o.n + 3))]))
