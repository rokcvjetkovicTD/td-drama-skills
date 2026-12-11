"""Give the visible coffee a darker shade and keep everything else of the generated picture (editor 2026-12-10:
'spremeniva spet samo odtenek kot pri drugem oglasu'; rule L197: visible coffee is quite dark, brown-black, foam only a
little lighter). Like C20_FUENFZIG's coffee_dark.py in tint mode, but the cup may move: the liquid is found in every
frame by its colour (Lab: yellow-brown, little red; skin, robe, hair, shirt and worktop fall outside) and followed
from frame to frame, so a hand-held glass works.
usage: coffee_shade.py <in.mp4> <out.mp4> "<f0>-<f1>:<mode>[:key=value;...]" ... [--preview out.jpg]
  mode 'box:x0,y0,x1,y1' = the cup stands still, the liquid is looked for inside this box (480x854 pixels)
  mode 'track:x0,y0,x1,y1' = start from the biggest coffee-coloured patch inside the box, then follow it
  keys: amax (largest Lab a, default 8.5), bmin (smallest Lab b, default 9.5), ramp (frames the shade fades in, default 0)
The picture is encoded once (crf 12), the sound is copied."""
import subprocess, sys
import cv2, numpy as np

a = sys.argv[1:]; prev = None
if '--preview' in a: i = a.index('--preview'); prev = a[i + 1]; a = a[:i] + a[i + 2:]
src, out, specs = a[0], a[1], a[2:]
TINT = np.array([0.30, 0.34, 0.44], np.float32)            # B, G, R multipliers: latte (105,85,66) -> brown-black (46,29,20)
cap = cv2.VideoCapture(src); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
cap.release(); H, W = F[0].shape[:2]; O = [f.copy() for f in F]
ss = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1) ** 2 * (3 - 2 * np.clip((x - lo) / (hi - lo), 0, 1))
def key(f, amax, bmin):
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); L, A, B = lab[..., 0] * 100 / 255, lab[..., 1] - 128, lab[..., 2] - 128
    k = ss(B, bmin, bmin + 2.5) * (1 - ss(A, amax, amax + 3.0)) * ss(B - A, 4.5, 7.5) * ss(L, 12, 20) * (1 - ss(L, 72, 80))
    return cv2.GaussianBlur(k, (0, 0), 1.0)
shots = []
for s in specs:
    p = s.split(':'); f0, f1 = map(int, p[0].split('-')); mode = p[1]; box = list(map(int, p[2].split(',')))
    th = dict(amax=8.5, bmin=9.5, ramp=0)
    if len(p) > 3: th.update({k: float(v) for k, v in (q.split('=') for q in p[3].split(';'))})
    cx = cy = None; bb = box; areas = []
    for i in range(f0, min(f1, len(F))):
        k = key(O[i], th['amax'], th['bmin']); roi = np.zeros((H, W), np.float32)
        x0, y0, x1, y1 = [int(v) for v in bb]; roi[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] = 1
        m = k * roi
        n, lab_, st, cen = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), 8)
        if n > 1:
            if mode == 'track' and cx is not None: j = 1 + int(np.argmin([np.hypot(cen[q][0] - cx, cen[q][1] - cy) - 0.02 * st[q, 4] for q in range(1, n)]))
            else: j = 1 + int(np.argmax(st[1:, 4]))
            # the liquid is one body: take the hull of the found patch, so paler streaks, foam and sheen inside it get the
            # shade too (multiplied, they stay a little lighter); pure white glass reflections and skin stay out
            pts = cv2.findNonZero((lab_ == j).astype(np.uint8)); hull = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
            lab2 = cv2.cvtColor(O[i], cv2.COLOR_BGR2LAB).astype(np.float32); A2, B2 = lab2[..., 1] - 128, lab2[..., 2] - 128
            inside = ss(B2, 2.5, 5.5) * (1 - ss(A2, 10.5, 13.5))
            m = cv2.GaussianBlur(hull.astype(np.float32), (0, 0), 1.3) * np.maximum(k, cv2.GaussianBlur(inside, (0, 0), 1.0))
            if mode == 'box': m = m * roi
            if mode == 'track':
                x, y, w, h = st[j, :4]; ncx, ncy = cen[j]
                cx, cy = (ncx, ncy) if cx is None else (0.6 * ncx + 0.4 * cx, 0.6 * ncy + 0.4 * cy)
                bb = [x - 0.35 * w - 14, y - 0.35 * h - 14, x + 1.35 * w + 14, y + 1.35 * h + 14]            # where to look in the next frame
        else: m = m * 0
        m = cv2.GaussianBlur(m, (0, 0), 1.1) * (min(1.0, (i - f0 + 1) / th['ramp']) if th['ramp'] else 1.0)
        x = O[i].astype(np.float32); F[i] = np.clip(x * (1 - m[..., None]) + x * TINT[None, None, :] * m[..., None], 0, 255).astype(np.uint8); areas.append(float(m.sum()))
    shots.append((f0, f1)); print(f"frames {f0}-{f1} {mode}: shaded area median {np.median(areas):.0f} px (min {min(areas):.0f}, max {max(areas):.0f})")
if prev:
    tiles = []
    for f0, f1 in shots:
        for i in np.linspace(f0 + 2, min(f1, len(F)) - 2, 5).astype(int): tiles.append(np.vstack([O[i], F[i]]))
    cv2.imwrite(prev, cv2.resize(np.hstack(tiles), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-bf', '0', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
for f in F: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(timeout=600); print('written', out, len(F), 'frames')
