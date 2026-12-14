"""Check a focus pull (rack focus, craft.md section 3, R44): does sharpness move from target A to target B, and when?
    python3 focus_check.py <clip>.mp4 --a x,y,w,h --b x,y,w,h [--from 3.0 --to 8.0] [--step 0.1]
Boxes are fractions of the frame (0..1, from the top left): A is where the focus starts, B where it should end.
Sharpness = variance of the Laplacian inside each box, divided by its value at the start of the span, so the two
boxes compare on their own scale. A good pull: A falls, B rises, they cross once, and B stays up to the end.
Prints a 10-step curve and PULL OK (with the crossing time) or NO PULL / PULL BACK / B DOES NOT HOLD."""
import argparse, sys
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
ap.add_argument("--from", dest="t0", type=float, default=0.0); ap.add_argument("--to", dest="t1", type=float, default=None)
ap.add_argument("--step", type=float, default=0.1)
o = ap.parse_args()
box = lambda s: [float(v) for v in s.split(",")]
A, B = box(o.a), box(o.b)
cap = cv2.VideoCapture(o.video)
if not cap.isOpened(): sys.exit(f"cannot open {o.video}")
fps = cap.get(cv2.CAP_PROP_FPS) or 24; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); dur = n / fps
t1 = o.t1 if o.t1 is not None else dur

def sharp(img, b):
    h, w = img.shape[:2]
    x, y, bw, bh = int(b[0] * w), int(b[1] * h), max(8, int(b[2] * w)), max(8, int(b[3] * h))
    g = cv2.cvtColor(img[y:y + bh, x:x + bw], cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(g, cv2.CV_64F).var())

ts, sa, sb = [], [], []
t = o.t0
while t <= t1 + 1e-6:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, fr = cap.read()
    if not ok: break
    ts.append(t); sa.append(sharp(fr, A)); sb.append(sharp(fr, B)); t += o.step
if len(ts) < 5: sys.exit("too few frames in the span")
sm = lambda v: np.convolve(np.pad(np.array(v), 1, mode="edge"), np.ones(3) / 3, "valid")   # edge-padded, no dip at the ends
ka, kb = sm(sa), sm(sb)
ra, rb = ka / max(ka[1], 1e-6), kb / max(kb[1], 1e-6)      # relative to the start of the span
d = rb - ra
print("time   A(rel)  B(rel)")
for i in np.linspace(0, len(ts) - 1, 10).astype(int):
    print(f"{ts[i]:5.1f}  {ra[i]:6.2f}  {rb[i]:6.2f}")
cross = [i for i in range(1, len(d)) if d[i - 1] <= 0 < d[i]]
back = [i for i in range(1, len(d)) if d[i - 1] > 0 >= d[i]]
tail = rb[int(len(rb) * 0.8):]
if not cross or (ra[-1] > 0.8 and rb[-1] < 1.2):
    print("NO PULL: sharpness does not move from A to B; check the boxes, or the depth between the targets (craft.md 3)")
elif back and back[-1] > cross[-1]:
    print(f"PULL BACK: the focus reaches B at {ts[cross[0]]:.1f} s and returns to A at {ts[back[-1]]:.1f} s")
elif tail.min() < 0.7 * tail.max():
    print(f"B DOES NOT HOLD: the pull happens at {ts[cross[-1]]:.1f} s but B softens again before the end")
else:
    print(f"PULL OK at {ts[cross[-1]]:.1f} s: A x{ra[-1]:.2f}, B x{rb[-1]:.2f} at the end")
