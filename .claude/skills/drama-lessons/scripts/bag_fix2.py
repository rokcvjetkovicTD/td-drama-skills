"""Two cleaned stills for one locked-off shot where a person walks behind the prop: plate A (before they arrive) and plate B
(the person standing behind it, drawn by the edit), crossfaded over the walk. usage: bag_fix2.py <clip> <nameA> <nameB> <end_s> <t_fade0> <t_fade1>"""
import os, shutil, subprocess, sys
import cv2, numpy as np
c, na, nb_, end, f0, f1 = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
W, H = 480, 854; src = f'tmp/{c}_TV_prebag.mp4'
if not os.path.exists(src): shutil.copy(f'tmp/{c}_TV.mp4', src)
def load(p): return cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
def mask(ref, plate):
    d = np.abs(cv2.GaussianBlur(plate, (0, 0), 2) - cv2.GaussianBlur(ref, (0, 0), 2)).sum(axis=2)
    m = (d > 30).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    cx, cy = st[k, 0] + st[k, 2] / 2, st[k, 1] + st[k, 3] / 2
    keep = [j for j in range(1, n) if st[j, 4] >= 15 and abs(st[j, 0] + st[j, 2] / 2 - cx) < 45 and abs(st[j, 1] + st[j, 3] / 2 - cy) < 60]
    return np.isin(lab, keep).astype(np.uint8)
ra, pa, rb, pb = load(f'refs/bag/{na}.jpg'), load(f'images/bag_{na}.jpeg'), load(f'refs/bag/{nb_}.jpg'), load(f'images/bag_{nb_}.jpeg')
m = np.maximum(mask(ra, pa), mask(rb, pb))
m = cv2.dilate(m, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]; ring = (cv2.dilate(m, np.ones((21, 21), np.uint8)) - m).astype(bool)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', src,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', f'tmp/{c}_TV.mp4'], stdin=subprocess.PIPE)
i = 0; ch = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32); t = i / 24
    if t < end:
        w = float(np.clip((t - f0) / (f1 - f0), 0, 1))
        p = pa * (1 - w) + pb * w; r = ra * (1 - w) + rb * w
        p = np.clip(p + (f[ring].mean(axis=0) - p[ring].mean(axis=0)), 0, 255)
        ch.append((round(t, 2), round(float(np.abs(f - r)[m.astype(bool)].mean()), 1)))
        f = f * (1 - mf) + p * mf
    enc.stdin.write(f.astype(np.uint8).tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(c, 'mask', int(m.sum()), 'px; change inside the mask vs the blended plate frame (t, value):', ch[::8])
