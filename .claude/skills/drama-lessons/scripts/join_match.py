#!/usr/bin/env python3
"""Make a clip that continues the one before it open as ONE shot with it: same framing at the cut, then its own.

    python3 join_match.py <previous.mp4> <next_raw.mp4> <out.mp4> [--hold 30] [--ease 50]

Why (C20_NEIGHBOUR_EN, editor 2026-12-18 at 35 s: "naj izgleda kot en sam shot ... vse to je en trenutek in mora biti
povezan"): S03 was told to open exactly on S02's last frame and did open on that moment, but 1.58 times wider, and then
pushed back in over about a second. In the cut it reads as a jump between two takes. scene_check.py seq measures every
join whose clip opens exactly on the last frame (WARN frame) and points here.

What it does, free and without generating: measures with ORB features and a similarity fit how the next clip's first
frames sit on the previous clip's last frame; holds that framing (an exponential fit of the scale, the shift from the
first half second) up to frame --hold; eases to the clip's own framing by frame --ease (smoothstep); sharpens the frames
it enlarges by more than 15 percent; dissolves the first three frames out of the previous last frame (0.75, 0.5, 0.25).
The sound is copied untouched, so finish_wan.sh on the result reuses the cached voice isolation.

<previous.mp4>: the previous clip's raw take, when it is finished whole to its end (tail "full"): its last frame is the
one on screen at the cut and it has no subtitles. Otherwise a file that ends on the frame that is on screen at the cut.
Run on the raw take of the next clip, then finish_wan.sh on <out.mp4>, then scene_check.py seq, and look at the join.
Prints the scale at frame 0 and, after the run, the scale at frames 3, 8 and 16 (about 1.00 when it worked). A clip
that already opens on the last frame (within 1 percent of scale and 0.8 percent of the width, scene_check's limits) is left alone. Every enlargement costs sharpness at 480p: when
the scale at frame 0 is over 1.8, frame the next clip again instead.

It repairs another FRAMING only: the people and the place behind them move together. When the clip was filmed from another
camera position (the people match, the background sits elsewhere) it stops with WARN parallax: a re-framing cannot join it
and the dissolve shows the lamp twice (C20_NEIGHBOUR_EN S07->S08, seen by the editor a week later). Put a silent
first/last-frame bridge in the pause (L520; tools.md, Edit lists and joins). --anyway writes the file all the same.
"""
import subprocess, sys

import cv2
import numpy as np

_orb = None


def _gray(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)


def features(im):
    global _orb
    _orb = _orb or cv2.ORB_create(4000)
    return _orb.detectAndCompute(_gray(im), None)


def fit(ref, img, ref_feat=None):
    """How img sits on ref: (scale, tx, ty) of the similarity that maps img onto ref (scale over 1: img is wider than
    ref), or None when the two frames do not show the same view."""
    kr, dr = ref_feat or features(ref)
    k, d = features(img)
    if d is None or dr is None:
        return None
    good = [m[0] for m in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d, dr, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
    if len(good) < 10:
        return None
    M, inl = cv2.estimateAffinePartial2D(np.float32([k[m.queryIdx].pt for m in good]), np.float32([kr[m.trainIdx].pt for m in good]),
                                         method=cv2.RANSAC, ransacReprojThreshold=4)
    if M is None or inl is None or inl.sum() < 8:
        return None
    return float(np.hypot(M[0, 0], M[1, 0])), float(M[0, 2]), float(M[1, 2])


def parallax(ref, img, ref_feat=None):
    """Was img filmed from another camera position than ref? (px, matches) when a large group of points moves together, but
    2 percent of the width or more apart from the rest (the background against the people); None when all of it moves as one."""
    kr, dr = ref_feat or features(ref); k, d = features(img)
    if d is None or dr is None:
        return None
    good = [m[0] for m in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d, dr, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
    if len(good) < 40:
        return None
    A, B = np.float32([k[m.queryIdx].pt for m in good]), np.float32([kr[m.trainIdx].pt for m in good]); cv2.setRNGSeed(1)
    M, _ = cv2.estimateAffinePartial2D(A, B, method=cv2.RANSAC, ransacReprojThreshold=4)
    if M is None:
        return None
    off = B - (A @ M[:, :2].T + M[:, 2]); rest = np.where(np.linalg.norm(off, axis=1) > 8)[0]
    if len(rest) < 20:
        return None
    M2, inl = cv2.estimateAffinePartial2D(A[rest], B[rest], method=cv2.RANSAC, ransacReprojThreshold=4)
    if M2 is None or inl.sum() < max(20, 0.4 * len(rest)):
        return None
    px = float(np.linalg.norm(np.median(off[rest][inl.ravel() == 1], axis=0)))
    return (px, int(inl.sum())) if px >= 0.02 * ref.shape[1] else None


def last_frame(path):
    cap = cv2.VideoCapture(path); last = None
    while True:
        ok, f = cap.read()
        if not ok:
            return last
        last = f


def first_frames(path, n):
    cap = cv2.VideoCapture(path); fr = []
    while len(fr) < n:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    return fr, cap.get(cv2.CAP_PROP_FPS)


def main(prev, nxt, out, H, E):
    from scipy.optimize import curve_fit
    last = last_frame(prev)
    head, fps = first_frames(nxt, E + 25)
    feat = features(last)
    rows = [(i,) + r for i, f in enumerate(head) if (r := fit(last, f, feat))]
    if len(rows) < 6:
        sys.exit("too few matching frames: the next clip does not open on the previous clip's last view (generate it again)")
    I, S, TX, TY = (np.array(c) for c in zip(*rows))
    w0 = head[0].shape[1]
    far = parallax(last, head[0], feat)
    if far:
        print(f"WARN parallax: the background of {nxt} sits {far[0]:.0f} px elsewhere than in {prev}'s last frame while the people match "
              f"({far[1]} points): another camera position, not another framing. A re-framing leaves a visible jump: put a silent "
              "first/last-frame bridge in the pause (L520) or cut to another setup")
        if "--anyway" not in sys.argv:
            sys.exit("nothing written (--anyway writes it all the same)")
    # the same limits as scene_check.py's frame check (1 percent scale, 0.8 percent of the width): C20 S07->S08 opened at
    # 1.024 and 12 px off, which the old 3 percent limit left alone while the sequence check warned (2026-12-21)
    if I[0] == 0 and abs(S[0] - 1) <= 0.01 and abs(TX[0]) <= 0.008 * w0 and abs(TY[0]) <= 0.008 * w0:
        print(f"{nxt} already opens on {prev}'s last frame (scale {S[0]:.3f}): nothing to do"); return
    sel = I <= H
    try:
        (a, tau, c), _ = curve_fit(lambda i, a, t, c: a * np.exp(-i / t) + c, I[sel], S[sel], p0=(S[0] - 1, 8, 1.0), maxfev=20000)
    except RuntimeError:
        a, tau, c = 0.0, 1.0, float(np.median(S[sel]))
    early = I <= 12
    ptx, pty = np.polyfit(I[early], TX[early], 1), np.polyfit(I[early], TY[early], 1)

    def params(i):
        s = a * np.exp(-i / tau) + c
        tx, ty = np.polyval(ptx, min(i, 12)), np.polyval(pty, min(i, 12))
        if i > 12:
            k = min(1, (i - 12) / (E - 12)); w = 1 - (3 * k * k - 2 * k ** 3); tx *= w; ty *= w
        if i > H:
            k = min(1, (i - H) / (E - H)); w = 3 * k * k - 2 * k ** 3; s = s * (1 - w) + w
        return s, tx, ty

    print(f"{nxt}: frame 0 sits at scale {S[0]:.3f} of {prev}'s last frame; held to frame {H}, eased to its own framing by frame {E}")
    if S[0] > 1.8:
        print("WARN more than 1.8 times: the held frames lose sharpness at 480p; better frame the clip again")
    cap = cv2.VideoCapture(nxt); w, h = int(cap.get(3)), int(cap.get(4))
    tmp = out + ".video.mp4"; vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h)); i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i <= E:
            s, tx, ty = params(i)
            if abs(s - 1) > 1e-3 or abs(tx) > 0.5 or abs(ty) > 0.5:
                f = cv2.warpAffine(f, np.float32([[s, 0, tx], [0, s, ty]]), (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
                if s > 1.15:
                    f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.2), -0.35, 0)
            if i < 3:
                al = (0.75, 0.5, 0.25)[i]; f = cv2.addWeighted(last, al, f, 1 - al, 0)
        vw.write(f); i += 1
    vw.release()
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-i", nxt, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", out], check=True)
    subprocess.run(["rm", "-f", tmp])
    chk = first_frames(out, 20)[0]
    vals = [fit(last, chk[j], feat) for j in (3, 8, 16)]
    print(f"{out}: {i} frames; scale on the previous last frame at frames 3, 8, 16: "
          + ", ".join(f"{v[0]:.3f}" if v else "?" for v in vals) + " (about 1.00 when it worked)")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(1)
    opt = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    main(*sys.argv[1:4], opt("--hold", 30), opt("--ease", 50))
