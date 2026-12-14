"""Remove the handbag from a locked-off shot: the cleaned still (Seedream edit of one frame) is put back only where it
differs from that frame (the bag), with a soft edge and a per-frame colour match from a ring around the mask.
usage: bag_fix.py <clip> <plate name> <start_s> <end_s> [<start_s> <end_s> ...]   (works on tmp/<clip>_TV.mp4, keeps _TV_prebag)"""
import os, shutil, subprocess, sys
import cv2, numpy as np
c, name = sys.argv[1], sys.argv[2]; spans = [(float(sys.argv[i]), float(sys.argv[i + 1])) for i in range(3, len(sys.argv), 2)]
W, H = 480, 854; src = f'tmp/{c}_TV_prebag.mp4'
if not os.path.exists(src): shutil.copy(f'tmp/{c}_TV.mp4', src)
ref = cv2.resize(cv2.imread(f'refs/bag/{name}.jpg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
plate = cv2.resize(cv2.imread(f'images/bag_{name}.jpeg'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
d = np.abs(cv2.GaussianBlur(plate, (0, 0), 2) - cv2.GaussianBlur(ref, (0, 0), 2)).sum(axis=2)
TH = float(os.environ.get('BAG_TH', 45)); m = (d > TH).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); cx, cy = st[k, 0] + st[k, 2] / 2, st[k, 1] + st[k, 3] / 2
keep = [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= 15 and abs(st[j, 0] + st[j, 2] / 2 - cx) < 45 and abs(st[j, 1] + st[j, 3] / 2 - cy) < 60]
m = np.isin(lab, keep).astype(np.uint8); ys, xs = np.nonzero(m); x, y, w, h, area = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1, int(m.sum())
m = cv2.dilate(m, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]
ring = (cv2.dilate(m, np.ones((21, 21), np.uint8)) - m).astype(bool)
hole = cv2.dilate(((d > TH) & (cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0)).astype(np.uint8), np.ones((5, 5), np.uint8))
print(f'{c} {name}: bag box x{x} y{y} {w}x{h}, {area} px')
cv2.imwrite(f'tmp/bag/{c}_{name}_mask.png', (mf[..., 0] * 255).astype(np.uint8))
fps = 24; ranges = [(round(a * fps), round(b * fps)) for a, b in spans]
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', src,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', f'tmp/{c}_TV.mp4'], stdin=subprocess.PIPE)
i = 0; var = []
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    if any(a <= i < b for a, b in ranges):
        shift = f[ring].mean(axis=0) - plate[ring].mean(axis=0)      # the frame's light at this moment
        p = np.clip(plate + shift, 0, 255)
        var.append(np.abs(f - ref)[m.astype(bool)].mean())
        comp = f * (1 - mf) + p * mf
        rd = np.abs(f - ref)[ring].mean()                             # someone walks by the bag: the plate would erase them
        wgt = float(np.clip((rd - 6) / 8, 0, 1)) if os.environ.get('BAG_MODE') == 'auto' else 0.0
        if wgt > 0:                                                   # fill the bag's own outline from this frame instead
            ip = cv2.inpaint(f.astype(np.uint8), hole, 4, cv2.INPAINT_TELEA).astype(np.float32)
            hf = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
            ipc = f * (1 - hf) + ip * hf
            comp = comp * (1 - wgt) + ipc * wgt
        f = comp
    enc.stdin.write(f.astype(np.uint8).tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(f'{c}: {i} frames, bag replaced in {sum(b - a for a, b in ranges)}; change inside the mask vs the plate frame: mean {np.mean(var):.1f}, max {np.max(var):.1f}')
