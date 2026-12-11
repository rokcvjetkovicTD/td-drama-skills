"""Slit-scan: see camera shake with your own eyes before steadying a shot.
One fixed line of pixels of every frame is laid side by side, so time becomes the second axis of a still image.
  c<x%> = a column at x percent of the width, time runs left to right: shows VERTICAL camera motion
  r<y%> = a row at y percent of the height, time runs top to bottom:   shows HORIZONTAL camera motion
Put the line through the room (wall edges, cabinets, a door frame), not through a person.
Reading it: a locked camera draws straight lines; a smooth push-in or slide draws straight slanted or gently curved
lines; a shaking camera draws wobbly lines. Anything that waves on its own while the room lines stay straight is a
person or an object moving, not the camera.
Why: the jitter numbers of shake_check.py go wrong when the measured area holds a person, a moving hand or a light
that changes (C20_TAILLE batch 7: two medium shots measured about 1 px and were perfectly steady).
usage: slit_scan.py <out.jpg> <clip.mp4> "<t0>-<t1>:c85" [<clip.mp4> "<t0>-<t1>:r10" ...]"""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camera_motion import read_gray

if len(sys.argv) < 4: sys.exit(__doc__)
out, args = sys.argv[1], sys.argv[2:]; cache = {}; cols, rows = [], []
for src, spec in zip(args[0::2], args[1::2]):
    if src not in cache: cache[src] = read_gray(src)
    frames, fps = cache[src]; h, w = frames[0].shape[:2]
    tr, sl = spec.split(':'); t0, t1 = [float(x) for x in tr.split('-')]
    a, b = int(round(t0 * fps)), min(int(round(t1 * fps)), len(frames)); k = float(sl[1:]) / 100
    label = f"{os.path.basename(src)} {spec}"
    if sl[0] == 'c':
        img = np.stack([f[:, int(k * (w - 1))] for f in frames[a:b]], axis=1)
        img = cv2.resize(img, (img.shape[1] * 4, h), interpolation=cv2.INTER_NEAREST)
        cv2.putText(img, label, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
        cols += [img, np.full((h, 6, 3), 255, np.uint8)]
    else:
        img = np.stack([f[int(k * (h - 1)), :] for f in frames[a:b]], axis=0)
        img = cv2.resize(img, (w * 2, img.shape[0] * 3), interpolation=cv2.INTER_NEAREST)
        cv2.putText(img, label, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
        rows += [img, np.full((5, w * 2, 3), 255, np.uint8)]
parts = []
if cols: parts.append(np.hstack(cols))
if rows: parts.append(np.vstack(rows))
if len(parts) == 2:                                   # columns above, rows below, padded to one width
    W = max(p.shape[1] for p in parts)
    parts = [cv2.copyMakeBorder(p, 0, 0, 0, W - p.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for p in parts]
cv2.imwrite(out, np.vstack(parts), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("written", out)
