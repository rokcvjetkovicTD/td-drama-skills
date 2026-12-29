#!/usr/bin/env python3
"""How strongly each time label really stands in the FINISHED film: (film - graded picture) against (label laid over the graded picture). 1.00 = once; clearly more = it stands there twice, as on
C20_GIFTTAG_EN's first export, where one part already carried its label burned in; less than 1 = a fade, or a wrong place.   python3 label_check.py <film.mp4>   (LABELS from finish.py)"""
import subprocess, numpy as np, cv2, sys
sys.path.insert(0, "tmp/final"); import finish
film = sys.argv[1]
def L(f, a, n=1):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, a / 24 - .001):.4f}", "-i", f, "-frames:v", str(n), "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 854, 480, 3).astype(np.float32)
for png, z, up, full, dn in finish.LABELS:
    p = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(np.float32); a = p[..., 3:] / 255; m = a[..., 0] > .05; o = []
    n = full + dn - z + 4; X, G = L(film, z - 2, n), L("tmp/final/graded.mp4", z - 2, n)
    for x, g in zip(X, G):
        d = (a * (p[..., :3] - g))[m]; o.append(float(((x - g)[m] * d).sum() / (d ** 2).sum()))
    print(png.split("/")[-1][:28].ljust(28), "frames", z - 2, "to", z - 3 + n, "|", " ".join(f"{v:.2f}" for v in o))
