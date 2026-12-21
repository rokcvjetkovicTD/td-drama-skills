#!/usr/bin/env python3
"""Lay a patch shot's PICTURE over frames [f0, f1) of a raw HappyWan clip, aligned to the clip's own speech; the raw
sound stays untouched, so finish_wan.sh on the result reuses the cached voice isolation.

    python3 splice_raw.py <raw.mp4> <patch.mp4> <f0> <f1> <out.mp4> --speech <a> <b> [--warp "<t>:<offset>,..."]

f0, f1: the old shot's own frames in the raw at 24 fps (end exclusive; scene_check.shots() or a frame sheet gives them).
--speech a b: clip seconds of the line spoken inside the span; its 20 ms energy envelope is cross-correlated with the
patch's sound to find where the patch speaks it (HappyWan speaks later than its Audio 1: 0.5 to 0.9 s in the S01
patches). An r of 0.85 or more with the next best far below is a clean match. A DTW of the two lines then prints the
offset (clip time minus patch time) every 0.25 s: when its parts differ by more than 2 frames (the patch pauses where
the clip does not), give them as --warp anchors, e.g. --warp "6.6:3.87,7.4:3.72": the offset holds before the first
anchor and after the last and runs linearly between them, so the picture runs a little faster or slower there (keep
a ramp over at least 0.6 s, at a moment without a big move). When the patch starts too late for f0, the cut moves later
(the shot before runs longer); a patch too short at the end stops the run. Then finish_wan.sh <clip> <out.mp4> <first>
<last> full, the review copy and scene_check.py seq.

Why (C20_NEIGHBOUR_EN S01, 2026-12-21): splice_patch.py works on the Seedance TV file; a HappyWan clip is finished
from its raw. Whisper's word starts put the patch's line 0.3 to 0.5 s early and once made it look 30 percent slower than
the clip; the envelope match and the DTW showed the same pace (x1.04) and, in the second patch, a 0.15 s longer pause
before "Don't move". lip_offset.py cannot judge a medium wide shot (r under 0.4 even on approved clips): trust the
speech match and look at the last words.
"""
import subprocess, sys

import cv2
import numpy as np

raw, patch, f0, f1, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
a, b = (float(x) for x in sys.argv[sys.argv.index("--speech") + 1:][:2])
warp = sys.argv[sys.argv.index("--warp") + 1] if "--warp" in sys.argv else ""
FPS = 24


def pcm(path, ss=0.0, t=None, sr=8000):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def env(x):
    return np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, mode="same")) + 1e-4)


ref = env(pcm(raw, a, b - a)); ref -= ref.mean()
pat = env(pcm(patch))
best, lag, scores = -1e9, 0, []
for k in range(0, len(pat) - len(ref), 8):
    w = pat[k:k + len(ref)] - pat[k:k + len(ref)].mean()
    c = float(np.dot(ref, w) / (np.linalg.norm(ref) * np.linalg.norm(w) + 1e-9))
    scores.append(c)
    if c > best:
        best, lag = c, k
p_a = lag / 8000.0                                   # patch time where the clip's second a is spoken
off0 = a - p_a
print(f"line {a:.2f}-{b:.2f} s of the clip is spoken at {p_a:.2f} s of the patch (r {best:.2f}; next best "
      f"{sorted(scores)[-int(len(scores) * 0.05) - 1]:.2f}): offset {off0:.2f} s")
try:                                                 # the pace inside the line: DTW of the two lines' MFCCs
    import librosa
    sa, sb = pcm(raw, a - 0.15, b - a + 0.3, 16000), pcm(patch, max(0, p_a - 0.35), b - a + 0.85, 16000)
    mf = lambda x: (lambda m: (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6))(
        librosa.feature.mfcc(y=x.astype(np.float32), sr=16000, n_mfcc=20, hop_length=160, n_fft=512)[1:])
    _, wp = librosa.sequence.dtw(X=mf(sa), Y=mf(sb), metric="cosine")
    last, offs = -1.0, []
    for i, j in wp[::-1] * 0.01:
        ta, tb = a - 0.15 + i, max(0, p_a - 0.35) + j
        if a <= ta <= b and ta - last >= 0.25:
            offs.append((ta, ta - tb)); last = ta
    print("DTW offsets: " + ", ".join(f"{t:.2f}:{o:.2f}" for t, o in offs))
    if offs and max(o for _, o in offs) - min(o for _, o in offs) > 2 / FPS and not warp:
        print("WARN the offset changes by more than 2 frames inside the line: consider --warp anchors from the DTW offsets")
except ImportError:
    pass

anchors = sorted((float(t), float(o)) for t, o in (x.split(":") for x in warp.split(",") if x)) if warp else [(a, off0)]


def offset(t):
    if t <= anchors[0][0]:
        return anchors[0][1]
    if t >= anchors[-1][0]:
        return anchors[-1][1]
    for (t1, o1), (t2, o2) in zip(anchors, anchors[1:]):
        if t1 <= t <= t2:
            return o1 + (o2 - o1) * (t - t1) / (t2 - t1)


cap = cv2.VideoCapture(patch); P = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    P.append(f if f.shape[:2] == (854, 480) else cv2.resize(f, (480, 854), interpolation=cv2.INTER_LANCZOS4))
idx = {i: round((i / FPS - offset(i / FPS)) * FPS) for i in range(f0, f1)}
first = next(i for i in range(f0, f1) if idx[i] >= 0)
if first > f0:
    print(f"the patch starts {first - f0} frames late for frame {f0}: the cut moves to frame {first} (the shot before runs longer)")
    f0 = first
if idx[f1 - 1] > len(P) - 1:
    sys.exit(f"the patch has {len(P)} frames, the span needs patch frame {idx[f1 - 1]}: too short at the end")
cap = cv2.VideoCapture(raw); tmp = out + ".video.mp4"
vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (480, 854)); i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    vw.write(P[idx[i]] if f0 <= i < f1 else f); i += 1
vw.release()
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-i", raw, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16",
                "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", out], check=True)
subprocess.run(["rm", "-f", tmp])
used = [idx[k] for k in range(f0, f1)]
skips = sum(1 for x, y in zip(used, used[1:]) if y - x > 1); holds = sum(1 for x, y in zip(used, used[1:]) if y == x)
print(f"{out}: frames 0-{f0 - 1} raw, {f0}-{f1 - 1} patch frames {used[0]}-{used[-1]} ({skips} skipped, {holds} doubled), "
      f"{f1}- raw; sound copied from {raw}; {i} frames")
