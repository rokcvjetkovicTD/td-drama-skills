#!/usr/bin/env python3
"""Bring a generated still to the colours of the footage it must sit beside (C20_DUBAI_DE: the image model returns stills that are darker
and greyer than the live video, although its frame was attached as the look).

    python3 still_match.py aligned <still.png> <reference.png> <out.png>
        the still is an edit of the reference (the same place, shifted or changed in parts): the reference is laid over it by its
        features, and a smooth colour map is fitted on the pixels that still agree (people who moved are left out)
    python3 still_match.py regions <still.png> <reference.png> <out.png> name=sx0,sy0,sx1,sy1:rx0,ry0,rx1,ry1 [...]
        no pixel of the two pictures is the same: pairs of like areas (skin to skin, wall to wall, wood to wood), boxes in a 480x854
        frame; inside each pair the colours are matched from dark to light (five steps), and one gentle colour matrix is fitted to all pairs
        (--hold 0.1 keeps the matrix nearer to 'no change': use it when the default turns whites or the sky to another hue)

Colour and level only; shapes, faces and sharpness stay as the still has them. Prints the pairs before and after."""
import subprocess, sys
import cv2, numpy as np

W, H = 480, 854
LAM = 0.02          # how firmly the colour matrix is held near 'no change': --hold 0.1 for a gentler map when few areas are paired


def feats(x):
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b], 1)


def write_lut(fn, out, n=33):
    g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing="ij"); grid = np.stack([R.ravel(), G.ravel(), B.ravel()], 1)
    lut = np.clip(fn(grid), 0, 1)
    with open(out, "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n")
        for r_, g_, b_ in lut: f.write(f"{r_:.6f} {g_:.6f} {b_:.6f}\n")


def apply_lut(src, lut, out):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", src, "-vf", f"format=gbrp,lut3d=file={lut}:interp=tetrahedral,format=rgb24", out], check=True)


def lab_stats(p):
    lab = cv2.cvtColor(p.astype(np.float32) / 255, cv2.COLOR_BGR2Lab).reshape(-1, 3); return lab.mean(0)


def aligned(still, ref, out):
    s = cv2.imread(still); r = cv2.imread(ref); h, w = s.shape[:2]; sw = 720; sh = round(h * sw / w)
    a = cv2.resize(s, (sw, sh), interpolation=cv2.INTER_AREA); b = cv2.resize(r, (sw, sh), interpolation=cv2.INTER_AREA)
    orb = cv2.ORB_create(6000); ka, da = orb.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None); kb, db = orb.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
    m = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(db, da, k=2); good = [x for x, y in m if x.distance < 0.75 * y.distance]
    if len(good) < 12: sys.exit(f"only {len(good)} matching features: the still is not an edit of this reference")
    src = np.float32([kb[x.queryIdx].pt for x in good]); dst = np.float32([ka[x.trainIdx].pt for x in good])
    A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4.0)
    sc = float(np.hypot(A[0, 0], A[0, 1])); print(f"reference laid over the still: {int(inl.sum())} of {len(good)} features agree; scale {sc:.3f}, shift {A[0, 2] / sw * 100:+.1f} percent of the width, {A[1, 2] / sh * 100:+.1f} percent of the height")
    bw = cv2.warpAffine(b, A, (sw, sh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0)); valid = cv2.warpAffine(np.full((sh, sw), 255, np.uint8), A, (sw, sh)) > 250
    x = cv2.GaussianBlur(a, (9, 9), 0)[valid][:, ::-1].astype(np.float64) / 255; y = cv2.GaussianBlur(bw, (9, 9), 0)[valid][:, ::-1].astype(np.float64) / 255
    keep = np.ones(len(x), bool); print("mean colour difference on the overlap before: %.4f" % np.abs(x - y).mean())
    for it in range(5):
        C, *_ = np.linalg.lstsq(feats(x[keep]), y[keep], rcond=None); err = np.abs(feats(x) @ C - y).sum(1)
        if it < 4: keep = err <= np.quantile(err, 0.55)          # people who moved, new glasses, the tilted edge: the worse half stays out
    print("after: %.4f on the %d percent of the overlap that agrees (before, on the same pixels: %.4f)" % (np.abs(feats(x[keep]) @ C - y[keep]).mean(), round(keep.mean() * 100), np.abs(x[keep] - y[keep]).mean()))
    sub = x[keep][:: max(1, keep.sum() // 4000)]
    def fn(grid):
        d = np.sqrt(((grid[:, None, :] - sub[None, :, :]) ** 2).sum(2)).min(1); wgt = np.exp(-(d / 0.15) ** 2)[:, None]
        return wgt * (feats(grid) @ C) + (1 - wgt) * grid
    write_lut(fn, out + ".cube"); apply_lut(still, out + ".cube", out); print(out)


def regions(still, ref, out, pairs):
    s = cv2.resize(cv2.imread(still), (W, H), interpolation=cv2.INTER_AREA); r = cv2.resize(cv2.imread(ref), (W, H), interpolation=cv2.INTER_AREA)
    X, Y, names = [], [], []
    for p in pairs:
        name, boxes = p.split("=", 1); sb, rb = (tuple(int(v) for v in q.split(",")) for q in boxes.split(":"))
        ps = s[sb[1]:sb[3], sb[0]:sb[2]].reshape(-1, 3)[:, ::-1].astype(np.float64) / 255; pr = r[rb[1]:rb[3], rb[0]:rb[2]].reshape(-1, 3)[:, ::-1].astype(np.float64) / 255
        ls, lr = ps @ [0.2126, 0.7152, 0.0722], pr @ [0.2126, 0.7152, 0.0722]
        for q0, q1 in ((0.05, 0.25), (0.25, 0.45), (0.45, 0.65), (0.65, 0.85), (0.85, 0.97)):        # from the dark to the light part of each area
            ms = ps[(ls >= np.quantile(ls, q0)) & (ls <= np.quantile(ls, q1))].mean(0); mr = pr[(lr >= np.quantile(lr, q0)) & (lr <= np.quantile(lr, q1))].mean(0)
            X.append(ms); Y.append(mr)
        names.append((name, sb, rb))
    X, Y = np.array(X), np.array(Y); F = np.c_[np.ones(len(X)), X]; I = np.r_[np.zeros((1, 3)), np.eye(3)]; lam = LAM
    C = np.linalg.solve(F.T @ F + lam * np.eye(4), F.T @ Y + lam * I)                             # a colour matrix, held near "no change"
    print("colour matrix (offset, then R, G, B in rows):"); print(np.round(C, 3))
    write_lut(lambda g: np.c_[np.ones(len(g)), g] @ C, out + ".cube"); apply_lut(still, out + ".cube", out)
    o = cv2.resize(cv2.imread(out), (W, H), interpolation=cv2.INTER_AREA)
    print(f"{'area':10s} {'reference  L   a   b':>24s} {'still before':>22s} {'still after':>22s}")
    for name, sb, rb in names:
        t, b0, b1 = lab_stats(r[rb[1]:rb[3], rb[0]:rb[2]]), lab_stats(s[sb[1]:sb[3], sb[0]:sb[2]]), lab_stats(o[sb[1]:sb[3], sb[0]:sb[2]])
        print(f"{name:10s} " + "   ".join("%6.1f %+5.1f %+5.1f" % tuple(v) for v in (t, b0, b1)))
        if abs(t[1] - b0[1]) > 6 or abs(t[2] - b0[2]) > 6:
            print(f"WARN box {name}: the reference area reads a {t[1]:+.1f} b {t[2]:+.1f}, the still's a {b0[1]:+.1f} b {b0[2]:+.1f}: 6 or more apart, so one of the two boxes may lie on "
                  f"another thing (hair for a cabinet); the whole picture is pulled to it. Look at {out}.boxes.jpg before the still is used")
    # both pictures with their boxes drawn: a box on the wrong thing is seen at once (C20_OMA_DE 2026-12-29: a 'cabinet' box lay on the
    # woman's hair in the reference frame, the still turned red, and a clip that opened on it was generated before anyone looked)
    v = np.hstack([s.copy(), r.copy()])
    for k, (name, sb, rb) in enumerate(names):
        col = [(0, 0, 255), (0, 255, 255), (255, 255, 0), (0, 255, 0), (255, 0, 255)][k % 5]
        cv2.rectangle(v, (sb[0], sb[1]), (sb[2], sb[3]), col, 2); cv2.rectangle(v, (W + rb[0], rb[1]), (W + rb[2], rb[3]), col, 2); cv2.putText(v, name, (sb[0], max(12, sb[1] - 4)), cv2.FONT_HERSHEY_SIMPLEX, .45, col, 1); cv2.putText(v, name, (W + rb[0], max(12, rb[1] - 4)), cv2.FONT_HERSHEY_SIMPLEX, .45, col, 1)
    cv2.imwrite(out + ".boxes.jpg", v); print(f"LOOK at {out}.boxes.jpg (the still left, the reference right) and at the matched still before it opens a clip")
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--hold" in a: i = a.index("--hold"); LAM = float(a[i + 1]); del a[i:i + 2]
    if len(a) < 4: sys.exit(__doc__)
    if a[0] == "aligned": aligned(a[1], a[2], a[3])
    elif a[0] == "regions": regions(a[1], a[2], a[3], a[4:])
    else: sys.exit(__doc__)
