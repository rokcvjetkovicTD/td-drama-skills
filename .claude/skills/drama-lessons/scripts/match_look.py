#!/usr/bin/env python3
"""Bring a generated clip back to the colours of the frame it opened on, and read colours by region.

A clip that opens "exactly on" a reference frame comes back a little off it (C20_DUBAI_DE: paler skin, a cooler table: Lab b -1.2 to
-2.4, saturation -2). Its first frame and the reference are the same picture, pixel on pixel, so the shift can be measured and undone.

    python3 match_look.py fit   <clip.mp4> <reference.png> <out.cube> [--t 0.0]
    python3 match_look.py apply <clip.mp4> <lut.cube> <out.mp4>
    python3 match_look.py stats <a.png|a.mp4@t> <b.png|b.mp4@t> [...] [--regions face=80,215,215,395 dress=30,400,230,560 ...]

fit    first lays the reference over the clip's frame by its features, because a clip can open a little tighter or higher than its opening
       frame (then the worse two fifths of the overlap are left out); then
       a smooth RGB to RGB map (second-order polynomial, robust: the worst tenth of the pixels is left out, so a mouth that already moved
       does not count), written as a 3D LUT of 33 points a side. Colours the frame does not hold are left alone (the map fades to identity
       away from the colours it was fitted on). Prints the mean error before and after. Fit only on a clip that opens on the reference.
apply  the LUT on the whole clip, BT.709 in and out and written into the file; sound copied. Colour and level only, never a shape.
stats  Lab L (0 to 100), saturation (0 to 100), Lab a and b per region, one row per picture: regions as x0,y0,x1,y1 in a 480x854 frame;
       without --regions the whole frame and its upper, middle and lower third.

Every video frame is decoded with BT.709, as players show it. ffmpeg alone decodes an untagged file with BT.601 whatever its size, so a
frame pulled from an untagged HD master with plain ffmpeg is cooler and duller than the master is seen (L 0.5 to 1.3 lower, b 1 to 2.4
lower, saturation 2 lower): a reference made that way hands the model the wrong colours, and the clip then differs from the footage beside it.
"""
import sys, subprocess, numpy as np, cv2

W, H = 480, 854
REG = {"frame": (0, 0, 480, 854), "upper third": (0, 0, 480, 285), "middle third": (0, 285, 480, 570), "lower third": (0, 570, 480, 854)}


def grab(spec):
    """One picture as BGR at 480x854. A video frame is decoded with BT.709, as players show it: ffmpeg alone decodes an untagged file
    with BT.601 whatever its size, and an untagged HD master then comes out cooler and duller than it is seen (C20_DUBAI_DE)."""
    path, t = (spec.rsplit("@", 1) + ["0"])[:2] if "@" in spec else (spec, None)
    if t is None and path.lower().endswith((".png", ".jpg", ".jpeg")):
        im = cv2.imread(path)
    else:
        b = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(t or 0), "-i", path, "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=rgb24",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
    if im is None: sys.exit(f"cannot read {spec}")
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[:2] != (H, W) else im


def feats(x):
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b], 1)


def region_stats(im, roi):
    x0, y0, x1, y1 = roi; p = im[y0:y1, x0:x1]
    hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV).astype(np.float32); lab = cv2.cvtColor(p, cv2.COLOR_BGR2LAB).astype(np.float32)
    return lab[..., 0].mean() * 100 / 255, hsv[..., 1].mean() / 2.55, lab[..., 1].mean() - 128, lab[..., 2].mean() - 128


def stats(specs, regions=REG):
    print(f"{'picture':34s} " + " | ".join(f"{k:^24s}" for k in regions)); print(" " * 35 + " | ".join("  L    sat    a     b   " for _ in regions))
    for s in specs:
        im = grab(s); print(f"{s[-34:]:34s} " + " | ".join("%5.1f %5.1f %+5.1f %+5.1f " % region_stats(im, r) for r in regions.values()))


def lay_over(fa, fb):
    """The reference fb laid over the clip's frame fa by its features (shift and scale): a clip does not always open exactly on its opening
    frame (C20_DUBAI_DE I3W1: 6 percent tighter and 10 percent higher). Returns the warped reference and the mask of the overlap."""
    orb = cv2.ORB_create(4000); ka, da = orb.detectAndCompute(cv2.cvtColor(fa, cv2.COLOR_BGR2GRAY), None); kb, db = orb.detectAndCompute(cv2.cvtColor(fb, cv2.COLOR_BGR2GRAY), None)
    if da is None or db is None: return fb, np.ones(fa.shape[:2], bool), None
    good = [x for x, y in (p for p in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(db, da, k=2) if len(p) == 2) if x.distance < 0.75 * y.distance]
    if len(good) < 12: return fb, np.ones(fa.shape[:2], bool), None
    A, inl = cv2.estimateAffinePartial2D(np.float32([kb[x.queryIdx].pt for x in good]), np.float32([ka[x.trainIdx].pt for x in good]), method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if A is None or inl.sum() < 10: return fb, np.ones(fa.shape[:2], bool), None
    h, w = fa.shape[:2]; sc = float(np.hypot(A[0, 0], A[0, 1]))
    if abs(sc - 1) < 0.004 and abs(A[0, 2]) < 1.5 and abs(A[1, 2]) < 1.5: return fb, np.ones((h, w), bool), (sc, 0.0, 0.0)      # it opened on the frame
    return cv2.warpAffine(fb, A, (w, h), flags=cv2.INTER_LINEAR), cv2.warpAffine(np.full((h, w), 255, np.uint8), A, (w, h)) > 250, (sc, A[0, 2] / w * 100, A[1, 2] / h * 100)


def fit(clip, ref, out, t=0.0):
    fa, fb = grab(f"{clip}@{t}"), grab(ref); fb, valid, moved = lay_over(fa, fb); trim = 0.90
    if moved is None: print("WARN the reference could not be laid over the frame by its features: fitted pixel on pixel; look at the result")
    elif moved[1:] != (0.0, 0.0):
        trim = 0.60          # what moved inside the frame (a hand, a head) stays out of the fit
        print("the clip did not open exactly on the reference: scale %.3f, shift %+.1f percent of the width, %+.1f percent of the height; fitted on the overlap" % moved)
    a = cv2.GaussianBlur(fa, (5, 5), 0)[valid][:, ::-1].astype(np.float64) / 255      # RGB
    b = cv2.GaussianBlur(fb, (5, 5), 0)[valid][:, ::-1].astype(np.float64) / 255
    keep = np.ones(len(a), bool); print("mean colour error before: %.4f" % np.abs(a - b).mean())
    for it in range(4):
        C, *_ = np.linalg.lstsq(feats(a[keep]), b[keep], rcond=None)
        err = np.abs(feats(a) @ C - b).sum(1)
        if it < 3: keep = err <= np.quantile(err, trim)
    print("mean colour error after:  %.4f (on the %d percent of pixels kept: %.4f)" % (np.abs(feats(a) @ C - b).mean(), round(keep.mean() * 100), np.abs(feats(a[keep]) @ C - b[keep]).mean()))
    n = 33; g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing="ij"); grid = np.stack([R.ravel(), G.ravel(), B.ravel()], 1)   # R fastest
    mapped = feats(grid) @ C
    # fade to identity away from the colours the frame holds
    sub = a[keep][:: max(1, keep.sum() // 4000)]
    d = np.sqrt(((grid[:, None, :] - sub[None, :, :]) ** 2).sum(2)).min(1) if len(sub) * len(grid) < 2e8 else np.zeros(len(grid))
    w = np.exp(-(d / 0.12) ** 2)[:, None]; lut = np.clip(w * mapped + (1 - w) * grid, 0, 1)
    with open(out, "w") as f:
        f.write(f'TITLE "match_look {clip} -> {ref}"\nLUT_3D_SIZE {n}\n')
        for r_, g_, b_ in lut: f.write(f"{r_:.6f} {g_:.6f} {b_:.6f}\n")
    print(f"{out}: {n}-point LUT; share of the grid moved by the fit: {float((w > 0.5).mean()) * 100:.0f} percent")


def apply(clip, lut, out):
    # BT.709 in and out, said out loud and written into the file: left to itself ffmpeg goes back to YUV with BT.601 and drops the tag
    vf = f"scale=in_color_matrix=bt709:in_range=tv,format=gbrp,lut3d=file={lut}:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", clip, "-vf", vf, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "iec61966-2-1", "-color_range", "tv", "-c:a", "copy", out], check=True); print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "fit": fit(a[1], a[2], a[3], float(a[a.index("--t") + 1]) if "--t" in a else 0.0)
    elif a[0] == "apply": apply(a[1], a[2], a[3])
    elif a[0] == "stats":
        if "--regions" in a:
            i = a.index("--regions"); reg = {k: tuple(int(v) for v in s.split(",")) for k, s in (x.split("=", 1) for x in a[i + 1:])}; stats(a[1:i], reg)
        else: stats(a[1:])
    else: sys.exit(__doc__)
