"""Steady the camera of chosen shots of a clip without generating again: the background of each shot is tracked
on boxes that show only the room, the shake is removed and the shot sits like the locked-off shots next to it.
A small zoom hides the edges.
usage: steady_shots.py <src.mp4> <out.mp4> "<t0>-<t1>:<region>[:<seconds of smoothing>]" ...
  region: ring = the outer ring of the frame (wide shots: people in the middle)
          topNN = the top NN percent (medium shots: the wall or cabinets ABOVE the head; keep the hair out of it)
          full = the whole frame (empty rooms, inserts)
          bX0,Y0,X1,Y1+X0,Y0,X1,Y1 = your own boxes in percent of the frame
  smoothing: default 9 = locked (for shots meant to be held); for a shot with an intended camera move give 0.6 to 1.0:
             the smooth move stays and only the shake is removed
A fourth field 'move' ("t0-t1:region:0.7:move") is for a shot with an intended camera move (push-in, pull-back, slide):
the move stays, only the shake around it is removed; it also prints the shake it found (px around the smooth path).
Shots that are not listed pass through untouched. Sound is copied. Check the result with shake_check.py.
The output keeps every frame of the source at its own number (until 2026-12-28 "-shortest" dropped the last 2 to 4 frames: a cut that
ran to the end of the clip came up short and every later join of an intercut.py list moved by those frames)."""
import os, subprocess, sys
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camera_motion import read_gray, path
src, out = sys.argv[1:3]
frames, fps = read_gray(src); h, w = frames[0].shape[:2]
def sim_steady(a, b, region, sig):
    """a shot with an intended move (push-in, pull-back, slide): background features are tracked, the path of scale,
    turn and position is smoothed, and only the difference to the smooth path is removed"""
    from camera_motion import boxes
    g8 = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames[a:b]]; mask = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in boxes(region, h, w): mask[y0:y1, x0:x1] = 255
    cum = [np.eye(3)]
    for u, v in zip(g8[:-1], g8[1:]):
        pts = cv2.goodFeaturesToTrack(u, 300, 0.005, 4, mask=mask); M = None
        if pts is not None and len(pts) >= 6:
            q, st, _ = cv2.calcOpticalFlowPyrLK(u, v, pts, None, winSize=(21, 21), maxLevel=2); ok = st.ravel() == 1
            if ok.sum() >= 6: M, _ = cv2.estimateAffinePartial2D(pts[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
        cum.append((np.vstack([M, [0, 0, 1]]) if M is not None else np.eye(3)) @ cum[-1])
    c0 = np.array([w / 2, h / 2, 1.0]); P = np.array([[np.hypot(C[0, 0], C[1, 0]), np.arctan2(C[1, 0], C[0, 0]), *(C @ c0)[:2]] for C in cum])
    S = gaussian_filter1d(P, sigma=fps * sig, axis=0, mode='nearest'); K = []
    for (s, th, cx, cy), C in zip(S, cum):
        R = np.array([[s * np.cos(th), -s * np.sin(th), 0], [s * np.sin(th), s * np.cos(th), 0], [0, 0, 1.0]])
        R[:2, 2] = np.array([cx, cy]) - (R @ c0)[:2]; K.append(R @ np.linalg.inv(C))
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1.0]]).T
    off = max(np.abs((k @ corners)[:2] - corners[:2]).max() for k in K); z = 1 + 2 * (off + 1.0) / min(w, h)
    Z = np.array([[z, 0, w / 2 * (1 - z)], [0, z, h / 2 * (1 - z)], [0, 0, 1.0]])
    for i, k in enumerate(K):
        frames[a + i] = cv2.warpAffine(frames[a + i], (Z @ k)[:2].astype(np.float32), (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    res = P[:, 2:] - gaussian_filter1d(P[:, 2:], sigma=fps * 0.25, axis=0, mode='nearest')
    return float(np.sqrt((res ** 2).sum(axis=1).mean())), off, z

for spec in sys.argv[3:]:
    p = spec.split(':'); t0, t1 = [float(x) for x in p[0].split('-')]; region = p[1]; sig = float(p[2]) if len(p) > 2 else 9.0
    a, b = int(round(t0 * fps)), min(int(round(t1 * fps)), len(frames))
    if len(p) > 3 and p[3] == 'move':
        j, off, z = sim_steady(a, b, region, sig if sig < 9 else 0.7)
        print(f"  {t0:.2f}-{t1:.2f} {region} (move kept): shake before {j:.2f} px, moved up to {off:.1f} px, zoom {100 * (z - 1):.1f} percent"); continue
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames[a:b]]
    P = path(g, region); sm = gaussian_filter1d(P, sigma=fps * sig, axis=0, mode='nearest') if sig < 9 else np.repeat(((P.max(0) + P.min(0)) / 2)[None], len(P), 0)      # locked at the middle of its travel: smallest zoom
    corr = sm - P; z = 1 + 2 * (np.abs(corr).max() + 1.0) / min(w, h)
    for i in range(len(g)):
        M = np.float32([[z, 0, w / 2 * (1 - z) + corr[i, 0]], [0, z, h / 2 * (1 - z) + corr[i, 1]]])
        frames[a + i] = cv2.warpAffine(frames[a + i], M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    print(f"  {t0:.2f}-{t1:.2f} {region}: moved up to {np.abs(corr).max():.1f} px, zoom {100 * (z - 1):.1f} percent")
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', src,
                        '-map', '0:v', '-map', '1:a?', '-vf', 'format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709', '-c:v', 'libx264', '-crf', '13', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
for f in frames: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print('written', out)
