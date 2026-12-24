"""Flash frames in a cut: finds shots shorter than <min frames> (default 12 = 0.5 s) in an assembled video.
A one or two frame shot at a join means an edit point sat too close to a shot change inside a clip.
usage: flash_check.py <video.mp4> [min_frames]"""
import sys, numpy as np, cv2
f = sys.argv[1]; mn = int(sys.argv[2]) if len(sys.argv) > 2 else 12
cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 24; prev = None; i = 0; cuts = []; want = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
while True:
    ok, x = cap.read()
    if not ok: break
    g = cv2.resize(x, (96, 170)).astype(np.float32)
    if prev is not None:
        d = float(np.abs(g - prev).mean())
        if d > 22: cuts.append(i)
    prev = g; i += 1
if i < want - 2: print(f"FAIL {f}: only {i} of {want} frames could be read (is it still being written?): nothing after {i / fps:.1f} s was checked"); sys.exit(2)
bad = [(a, b) for a, b in zip(cuts[:-1], cuts[1:]) if b - a < mn]
print(f"{f}: {i} frames, {len(cuts)} cuts, {len(bad)} shot(s) shorter than {mn} frames")
for a, b in bad: print(f"   frames {a}-{b - 1} ({a / fps:.2f} s, {int(a / fps // 60)}:{a / fps % 60:05.2f}): {b - a} frame(s)")
