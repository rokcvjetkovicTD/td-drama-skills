"""Paint a small ring out of a hand in a held shot, without a new generation: in every frame the ring is found afresh near
where it was (a small band brighter than the skin round it), masked inside a 15 x 11 px window and filled from the skin
beside it (cv2.inpaint). Made for C20_OMA_DE S41 (2026-12-28): the wardrobe plan had taken the wedding band off, the model
put one on, and a second take brought it back because the first take's frames were its references.

    python3 ring_out.py <src.mp4> <out.mp4> <first frame> <last frame> <x> <y>      x, y: the ring in the first frame, in pixels

Read x and y from an enlarged crop with a pixel grid, not by eye from a contact sheet (6 px off and the first version
followed a knuckle). The sound is copied; the picture is encoded once at crf 12. It works for a hand that hangs or rests:
the ring 3 to 8 px wide, moving a few pixels from frame to frame. Afterwards look at the hand enlarged in a row of frames
from the start, the middle and the LAST frames of the range, and check that no frame of the range is left without a
retouched pixel (the first version lost the ring in the last frame, where the hand moved faster)."""
import sys, subprocess, cv2, numpy as np
src, out, f0, f1, x0, y0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
cap = cv2.VideoCapture(src); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
h, w = fr[0].shape[:2]; cx, cy = float(x0), float(y0); T = 7; R = 14
tmpl = fr[f0][y0 - T:y0 + T + 1, x0 - T:x0 + T + 1].astype(np.float32); track = []
for n in range(f0, f1 + 1):
    f = fr[n]; ix, iy = int(round(cx)), int(round(cy)); W = 12
    win = f[iy - W:iy + W + 1, ix - W:ix + W + 1]; L = cv2.cvtColor(win, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    Lc = L - cv2.medianBlur(L.astype(np.uint8), 9).astype(np.float32)          # the ring: a small band brighter than the skin round it
    cand = (Lc > 9) & (L > 95); ys, xs = np.where(cand)
    if len(xs) >= 3:
        d = np.hypot(xs - W - 0.0, ys - W - 0.0); k = d <= 9
        if k.sum() >= 3:
            cx, cy = ix - W + float(np.median(xs[k])), iy - W + float(np.median(ys[k]))
    jx, jy = int(round(cx)), int(round(cy)); track.append((n, jx, jy, int(cand.sum())))
    m = np.zeros((h, w), np.uint8)
    for y, x in zip(ys, xs):
        X, Y = ix - W + x, iy - W + y
        if abs(X - jx) <= 7 and abs(Y - jy) <= 5: m[Y, X] = 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    if m.any(): fr[n] = cv2.inpaint(f, m, 3, cv2.INPAINT_TELEA)
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
for f in fr: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
print(out, len(fr), 'frames; ring followed from', track[0][1:3], 'to', track[-1][1:3], '; fewest ring pixels found in a frame', min(t[3] for t in track))
