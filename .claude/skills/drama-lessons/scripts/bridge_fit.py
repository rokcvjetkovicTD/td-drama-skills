#!/usr/bin/env python3
"""Fit a generated first/last-frame bridge between its two takes, free: its light, its small jumps in time and the way its camera leaves and stops.

    python3 bridge_fit.py <prev.mp4> <frame> <bridge.mp4> <next.mp4> <frame> <out.mp4> [--frames 40] [--bg x0,y0,x1,y1 ...]

<frame> = the frame of the previous take that was sent as first_frame and the frame of the next take that was sent as last_frame.
Run from the ad folder on the raw takes. Then: the previous clip to the frame before the first, <out.mp4>, the next clip from
the frame after the second, unscaled. Prints what it measured and both seams before and after.

Why (C20_NEIGHBOUR_EN S07->S08, editor 2026-12-28: "Se da oba kadra zdruziti v en neprekinjen kader"): the bridge met both pictures
to a tenth of a pixel, and three things would still have shown. (1) Light: the first and the last three or four frames of a bridge
come out 2 to 2.5 levels darker, in the dark and middle tones only, the frames between them do not: one gain (--lift in
bridge_retime.py) cannot match that. Here every frame is lifted by the difference of the two aligned pairs, level by level, as much
as the same things ask for in that frame. (2) Time: about once in 13 frames the model skips part of a frame, or repeats one; seen in
the camera as a step twice as long, or of none. (3) The camera moves at full speed into the next take, which stands still: a hard
stop. The bridge is read again on an even clock: it leaves softly, moves evenly and settles over the last eight frames. Every output
picture is one of the bridge's own, moved along its measured motion by at most about a pixel; nothing is drawn or laid over it.

--frames  length of the result (default: the bridge's own number). 49 frames read in 40 play the people at about 1.4 times, which
          standing people bear; blinks stay 2 to 3 frames. Under 34 a blink flashes.
--bg      where only the place is seen in the FIRST frame, not the people: one or more rectangles (default the top 120 rows). The
          camera is read there; when the people and the place move apart (another camera position, L488) the people would mislead it."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

W, H = 480, 854
cv2.setNumThreads(1)


def yuv(path, a, b):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vf", f"select=between(n\\,{a}\\,{b}),scale={W}:{H}", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True).stdout
    r = np.frombuffer(raw, np.uint8).reshape(-1, W * H * 3 // 2).astype(np.float32); q = W * H
    return [[x[:q].reshape(H, W), x[q:q * 5 // 4].reshape(H // 2, W // 2), x[q * 5 // 4:].reshape(H // 2, W // 2)] for x in r]


def u8(x):
    return np.clip(np.round(x), 0, 255).astype(np.uint8)


def camera(M, boxes):
    """the place's steps from frame to frame, in px along its main direction, followed on points inside the boxes (they travel with it)"""
    at = np.zeros(2); D = []
    for j in range(len(M) - 1):
        m = np.zeros((H, W), np.uint8)
        for x0, y0, x1, y1 in boxes:
            a, b = np.int32(np.round([x0 + at[0], y0 + at[1]])), np.int32(np.round([x1 + at[0], y1 + at[1]]))
            m[max(a[1], 0):max(b[1], 0), max(a[0], 0):max(b[0], 0)] = 255
        a, b = u8(M[j][0]), u8(M[j + 1][0]); k = dict(winSize=(25, 25), maxLevel=3, criteria=(3, 60, .003))
        p = cv2.goodFeaturesToTrack(a, 700, .008, 5, mask=m)
        if p is None or len(p) < 20:
            sys.exit("too few points of the place to follow: give --bg rectangles where only the background is seen in the first frame")
        q, s, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, **k); r, s2, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, **k)
        ok = (s.ravel() == 1) & (s2.ravel() == 1) & (np.linalg.norm((r - p).reshape(-1, 2), axis=1) < .15)
        d = np.median((q - p).reshape(-1, 2)[ok], axis=0); D.append(d); at += d
    D = np.array(D); way = D.sum(0); size = np.linalg.norm(way)
    return D @ (way / size) if size > 1 else np.zeros(len(D)), size


def flow(a, b, fine=0):
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f.setFinestScale(fine); f.setPatchSize(12); f.setPatchStride(4); f.setGradientDescentIterations(40); f.setVariationalRefinementIterations(8)
    return f.calc(u8(a), u8(b), None)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def needs(m, r):
    """how much brighter (share of the level above black) the same things are in r than in m"""
    f, g = flow(m, r, 1), flow(r, m, 1); at = lambda z: cv2.remap(z, XX + f[..., 0], YY + f[..., 1], cv2.INTER_LINEAR)
    k = (np.linalg.norm(f + at(g), axis=2) < .7) & (m > 40) & (m < 200)
    return float(np.median((cv2.GaussianBlur(at(r), (0, 0), 3) - 16)[k] / (cv2.GaussianBlur(m, (0, 0), 3) - 16)[k])) - 1 if k.mean() > .05 else np.nan


def curve(m, r):
    """r - m of an aligned pair, for every level"""
    m, r = cv2.GaussianBlur(m, (0, 0), 2), cv2.GaussianBlur(r, (0, 0), 2); lev = np.arange(16, 236, 8.)
    c = np.array([np.median((r - m)[(m >= a - 8) & (m < a + 8)]) if ((m >= a - 8) & (m < a + 8)).sum() > 400 else np.nan for a in lev]); k = ~np.isnan(c)
    return cv2.GaussianBlur(np.interp(np.arange(256), lev[k], c[k]).reshape(1, -1).astype(np.float32), (0, 0), 8, borderType=cv2.BORDER_REPLICATE).ravel()


def even(x):
    return np.convolve(np.pad(x, 2, "edge"), [.1, .2, .4, .2, .1], "valid")


def warp(im, f, k):
    h, w = im.shape; s = W / w; f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) / s if s != 1 else f
    return cv2.remap(im, XX[:h, :w] - k * f[..., 0], YY[:h, :w] - k * f[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def main(prev, ka, bridge, nxt, kb, out, N, boxes):
    from scipy.optimize import minimize
    A, B, M = yuv(prev, ka, ka)[0], yuv(nxt, kb, kb)[0], yuv(bridge, 0, 9999); n = len(M); N = N or n; ex = ThreadPoolExecutor(4)
    seam = lambda a, b: f"{(b - a).mean():+.2f} levels, {np.abs(b - a).mean():.2f} px by px"
    print(f"{bridge}: {n} frames. Before: first {seam(A[0], M[0][0])}; last {seam(B[0], M[-1][0])}")
    dx, size = camera(M, boxes); print("the place moves", " ".join(f"{v:.2f}" for v in dx), f"= {size:.0f} px")
    # 1. light
    g = np.array(list(ex.map(lambda x: np.nanmean([needs(x[0], A[0]), needs(x[0], B[0])]), M))); g0, g1 = g[0], g[-1]; gs = even(g); gs[0], gs[-1] = g0, g1
    C0, C1 = curve(M[0][0], A[0]), curve(M[-1][0], B[0]); share = lambda v, e: v / e if abs(e) > .004 else 1.0
    for j in range(n):
        w = np.clip((j / (n - 1) - 1 / 3) * 3, 0, 1); c = share(gs[j], g0) * C0 * (1 - w) + share(gs[j], g1) * C1 * w
        M[j][0] = M[j][0] + np.interp(M[j][0], np.arange(256), c).astype(np.float32)
    print("light it needed:", " ".join(f"{j}:{100 * g[j]:+.1f}%" for j in sorted({*range(0, n, 6), n - 1})))
    # 2. clock: a step much longer or shorter than its neighbours is a jump in time, not of the camera
    dt = np.ones(n - 1)
    if size > 5:
        ref = np.array([np.median(np.r_[dx[max(0, j - 4):j], dx[j + 1:j + 5]]) for j in range(n - 1)]); bad = (np.abs(dx - ref) > .3) & (np.abs(dx - ref) > .3 * np.abs(ref))
        v = even(np.interp(np.arange(n - 1), np.flatnonzero(~bad), dx[~bad])); dt[bad] = np.clip(dx[bad] / np.maximum(v[bad], .05), .1, 2.5)
        print("jumps in time after frame:", ", ".join(f"{j} ({dt[j]:.1f} frames)" for j in np.flatnonzero(bad)) or "none")
    s = np.r_[0, np.cumsum(dt)]; T = s[-1]; p = np.r_[0, np.cumsum(dx)]; cam = lambda t: np.interp(t, np.r_[-1, s], np.r_[0, p])

    def cost(q):
        t = np.r_[-2, -1, q, T, T + 1]; P = cam(np.minimum(t, T)); r = np.diff(t[1:-1])
        return 30 * np.sum(np.diff(np.r_[P[0], P, P[-1]], 2) ** 2) + 4 * np.sum(np.diff(r) ** 2) + 200 * np.sum(np.clip(.08 - r, 0, None) ** 2) + 60 * np.sum(np.clip(r - 1.75, 0, None) ** 2)
    q = np.interp((np.arange(N) + 1) / (N + 1), [0, .8, 1], [0, T * .93, T - .02]) if size > 5 else np.linspace(0, T, N)
    if size > 5:
        q = np.maximum.accumulate(minimize(cost, q, method="L-BFGS-B", bounds=[(0, T)] * N, options={"maxiter": 4000, "maxfun": 400000}).x)
        print("camera now, px per frame:", " ".join(f"{v:.1f}" for v in np.diff(np.r_[0, cam(q), p[-1]])))
    # 3. pictures: its own nearest one, moved to the right moment
    F = list(ex.map(lambda j: tuple(cv2.GaussianBlur(flow(a, b), (0, 0), 2) for a, b in ((M[j][0], M[j + 1][0]), (M[j + 1][0], M[j][0]))), range(n - 1)))

    def picture(i):
        j = int(np.clip(np.searchsorted(s, q[i], "right") - 1, 0, n - 2)); f = float(np.clip((q[i] - s[j]) / (s[j + 1] - s[j]), 0, 1))
        z = .02 if (q[min(i + 1, N - 1)] - q[max(i - 1, 0)]) / 2 > .9 else .5; w = float(np.clip((f - .5 + z) / (2 * z), 0, 1))   # soft hand-over only where it runs slowly
        return [(warp(M[j][c], F[j][0], f) * (1 - w) if w < 1 else 0) + (warp(M[j + 1][c], F[j][1], 1 - f) * w if w > 0 else 0) for c in range(3)]
    O = list(ex.map(picture, range(N)))
    e = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "12",
                          "-preset", "slow", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out], stdin=subprocess.PIPE)
    for o in O:
        e.stdin.write(b"".join(u8(x).tobytes() for x in o))
    e.stdin.close(); e.wait()
    print(f"{out}: {N} frames, {N / 24:.2f} s. After: first {seam(A[0], O[0][0])}; last {seam(B[0], O[-1][0])}")


if __name__ == "__main__":
    a = sys.argv[1:]; N, boxes = None, []
    if "--frames" in a:
        i = a.index("--frames"); N = int(a[i + 1]); del a[i:i + 2]
    if "--bg" in a:
        i = a.index("--bg"); boxes = [tuple(float(v) for v in x.split(",")) for x in a[i + 1:]]; del a[i:]
    if len(a) != 6:
        print(__doc__); sys.exit(1)
    main(a[0], int(a[1]), a[2], a[3], int(a[4]), a[5], N, boxes or [(10, 0, W - 10, 120)])
