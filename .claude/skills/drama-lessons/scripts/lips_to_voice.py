#!/usr/bin/env python3
"""A spoken shot is generated again, but the voice in the film is approved and stays: lay the new picture under the old voice (free).

    python3 lips_to_voice.py <raw.mp4> <voice.wav|film.mp4> <second of the shot's first frame in it> <frames of the shot> <out.mp4>
                             [--phrases 21-37:-10 45-61:-7 ...] [--sway 2.4] [--dry]

HappyWan speaks the same line in another rhythm every time (0.2 to 0.6 s off, L452), and a voice the editor approved is never cut or
stretched. Inside a phrase the two readings run at the same speed; what differs is the pauses. So: while he speaks the film shows the
clip's own frames, one by one, each phrase moved by whole frames (its lips within half a frame of the voice); only the lead-in
before the first word and the pauses are made longer or shorter, with frames made between two real ones (skip_smooth.py), never repeated.
How: both voices (300-3400 Hz, so a phone voice fits its clean twin) are matched sound by sound (time warping on their spectra); every
phrase gets the median offset; a phrase whose offset runs away by more than a frame is named (WARN speed: look at it, or give --phrases).
The plan is printed first: film frames (counted from the shot's first), offset, what is left. --dry stops there. --phrases a-b:offset sets
it by hand (clip frame = film frame + offset). --sway n: with a lead-in that is far too short the face would stand almost still on the
cut; the first 8 frames then run back over the clip's first n frames and on again (a smile, a breath; never with a walk or a raised hand).
Then: mouth_sheet.py on the shot with the approved voice, captions, colours, and the cut. The new voice of the clip is not used.
Made for C20_NEIGHBOUR_EN 6:26 and 6:32 (2026-12-29, James's close shots; 0.64 and 0.56 s early before, on the voice after)."""
import argparse, os, subprocess, sys, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.fft import dct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import skip_smooth as K
FPS, SR, H = 24, 16000, 160                                                                       # sound in steps of 10 ms

def sound(f, a, d):
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, a):.5f}", "-t", f"{d:.5f}", "-i", f, "-vn", "-ac", "1", "-af", "highpass=f=300,lowpass=f=3400", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, np.float32); n = round(d * SR); return np.pad(x[:n], (0, max(0, n - len(x))))
def feat(x):
    n = 400; w = np.hanning(n); X = np.pad(x, (n // 2, n // 2)); P = np.array([np.abs(np.fft.rfft(X[i:i + n] * w, 1024)) ** 2 for i in range(0, len(x), H)])
    f = np.fft.rfftfreq(1024, 1 / SR); q = 700 * (10 ** (np.linspace(*[2595 * np.log10(1 + h / 700) for h in (280, 3500)], 22) / 2595) - 1)
    B = np.array([np.clip(np.minimum((f - q[i]) / (q[i + 1] - q[i]), (q[i + 2] - f) / (q[i + 2] - q[i + 1])), 0, None) for i in range(20)])
    E = 10 * np.log10(P @ B.T + 1e-12); top = np.percentile(E.max(1), 97); E = np.clip(E, top - 42, None) - top + 42; lev = E.mean(1)
    return np.hstack([dct(E, axis=1, norm="ortho")[:, 1:12] / 9, (lev / 6)[:, None], (np.gradient(lev) * 1.2)[:, None]]), lev
def warp(A, B):
    """for every step of A its place in B (time warping, a step sideways costs a little; silence goes with silence for nothing more)"""
    d = np.sqrt(((A[:, None] - B[None]) ** 2).sum(-1)); n, m = d.shape; D = np.full((n + 1, m + 1), 1e9); D[0] = np.arange(m + 1) * .06; T = np.zeros((n + 1, m + 1), np.int8)
    for i in range(1, n + 1):
        up, dg = D[i - 1, 1:] + .12, D[i - 1, :-1]; q = np.where(dg <= up, 0, 1); v = np.minimum(dg, up) + d[i - 1]; r = D[i]; left = 1e9
        for j in range(m):
            s = left + .12 + d[i - 1, j]
            if s < v[j]: left = s; T[i, j + 1] = 2
            else: left = v[j]; T[i, j + 1] = q[j]
            r[j + 1] = left
    i, j = n, int(np.argmin(D[n] + (m - np.arange(m + 1)) * .06)); P = []
    while i > 0 and j > 0: P.append((i - 1, j - 1)); t = T[i, j]; i, j = (i - 1, j - 1) if t == 0 else (i - 1, j) if t == 1 else (i, j - 1)
    P = np.array(P[::-1]); return np.array([P[P[:, 0] == k][:, 1].mean() if (P[:, 0] == k).any() else np.nan for k in range(n)])
def phrases(raw, voice, t0, n, nr):
    a, lev = feat(sound(voice, t0, n / FPS)); b, _ = feat(sound(raw, 0, nr / FPS)); w = warp(a, b); s = np.arange(len(w)) / 100; ok = ~np.isnan(w); t = np.arange(n) / FPS
    off = np.interp(t, s[ok], w[ok] / 100) * FPS - np.arange(n); L = np.interp(t, s, lev); on = L > .3 * np.percentile(L, 95); runs = []
    for i in np.flatnonzero(on):
        if runs and i - runs[-1][-1] <= 5 and abs(np.median(off[runs[-1][-6:]]) - off[i]) <= 1.6: runs[-1].append(int(i))
        else: runs.append([int(i)])
    out = []
    for r in runs:
        if len(r) < 4: continue                                                                    # a click, a breath
        o = off[r]; k = int(np.floor(np.median(o) + .5)); out.append([r[0], r[-1], k, float(np.median(o)), float(np.percentile(np.abs(o - np.median(o)), 80))])
    return out
def glide(c0, c1, n, left=True, right=True):
    """the n-1 places between c0 and c1: at speed 1 where it touches the clip's own frames (left, right), in between one even speed, never a standstill"""
    for k in range(min(4, n // 3), -1, -1):
        w = np.zeros(n); r = (1 + np.cos(np.pi * (np.arange(k) + .5) / max(k, 1))) / 2
        if left: w[:k] = np.maximum(w[:k], r)
        if right: w[n - k:] = np.maximum(w[n - k:], r[::-1])
        v = (c1 - c0 - w.sum()) / (n - w.sum())
        if v >= .6 * (c1 - c0) / n: break
    return c0 + np.cumsum(v + (1 - v) * w)[:-1]
def plan(Q, n, nr, sway):
    m = np.full(n, np.nan); W = []
    for i, (a, b, k) in enumerate(Q):                                                              # a little of the clip's own frames on both sides of every phrase: the lips lead and close
        a0 = max(0, -k, a - 2, (Q[i - 1][1] + a) // 2 + 1 if i else 0); b0 = min(n - 1, nr - 1 - k, b + 2, (b + Q[i + 1][0]) // 2 if i + 1 < len(Q) else n - 1); m[a0:b0 + 1] = np.arange(a0, b0 + 1) + k
    have = np.flatnonzero(~np.isnan(m)); f, l = int(have[0]), int(have[-1])
    if f:
        if m[f] >= f: m[:f] = m[f] - np.arange(f, 0, -1)                                            # enough of the clip before the first word: its own frames
        elif sway and f > 11: m[:8] = sway * (1 - np.sin(np.pi / 2 * np.arange(8) / 7)); m[8:f] = glide(0., m[f], f - 7, False)
        else: m[:f] = np.r_[0., glide(0., m[f], f, False)] if m[f] > 0 else 0.; W.append(f"lead-in: {m[f]:.0f} clip frames for {f} film frames" + ("; --sway keeps the face alive" if m[f] < .6 * f else ""))
    if l < n - 1:
        left = nr - 1 - m[l]; need = n - 1 - l; m[l + 1:] = m[l] + np.arange(1, need + 1) if left >= need else np.r_[glide(m[l], nr - 1., need, True, False), nr - 1.]
        if left < need: W.append(f"end: {left:.0f} clip frames for {need} film frames")
    for x, y in zip(have, have[1:]):
        if y - x > 1: m[x + 1:y] = glide(m[x], m[y], y - x)
    d = np.diff(m)[8 if sway else 0:]
    if d.min() < -.01: W.append(f"the picture runs backwards at film frame {int(np.argmin(d)) + (8 if sway else 0)}: the clip's pause there is too short for its two phrases; split or move a phrase with --phrases")
    if d.max() > 2: W.append(f"{d.max():.1f} clip frames a film frame at {int(np.argmax(d)) + (8 if sway else 0)}: the clip's pause is far longer than the film's, look whether he hurries there")
    return m, W
def one(c):
    i = int(np.floor(c + 1e-6)); t = float(c - i)
    if t < .06 or t > .94: return K.G["F"][i + (t > .5)].tobytes(), 0., 0
    A, B = K.Y(i), K.Y(i + 1); o, only = K.make(dict(i=i, a=K.rgb(K.G["F"][i]), b=K.rgb(K.G["F"][i + 1]), fa=K.med(K.G["flow"].calc(A, B, None)), fb=K.med(K.G["flow"].calc(B, A, None))), t); return o.tobytes(), only, 1

if __name__ == "__main__":
    ap = argparse.ArgumentParser(usage=__doc__); ap.add_argument("raw"); ap.add_argument("voice"); ap.add_argument("at", type=float); ap.add_argument("frames", type=int); ap.add_argument("out")
    ap.add_argument("--phrases", nargs="+"); ap.add_argument("--sway", type=float, default=0); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    w, h, nr = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", a.raw], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(","))
    if a.phrases: Q = [(int(p.split(":")[0].split("-")[0]), int(p.split(":")[0].split("-")[1]), int(p.split(":")[1])) for p in a.phrases]
    else:
        Q = []
        for x, y, k, o, r in phrases(a.raw, a.voice, a.at, a.frames, nr): Q.append((x, y, k)); print(f"phrase {x}-{y} (film +{x / FPS:.2f}-{(y + 1) / FPS:.2f} s): clip frame = film frame {k:+d} (sound by sound {o:+.1f}, spread {r:.1f})" + ("   WARN speed: the two readings do not run alike here" if r > 1.2 else ""))
    if not Q: sys.exit("FAIL no phrase found: is the second right, and is the line in both?")
    m, W = plan(Q, a.frames, nr, a.sway); print("clip frame of every film frame:", " ".join(f"{x:.2f}".rstrip("0").rstrip(".") for x in m)); [print("LOOK", x) for x in W]
    if a.dry or any("backwards" in x for x in W): sys.exit(1 if not a.dry else 0)
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", a.raw, "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True, check=True).stdout
    with tempfile.NamedTemporaryFile(delete=False) as t: t.write(raw)
    try:
        with ProcessPoolExecutor(4, initializer=K.setup, initargs=(t.name, w, h, K.model())) as ex: R = list(ex.map(one, [float(x) for x in m]))
    finally: os.unlink(t.name)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-qp", "0", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a.out], input=b"".join(r[0] for r in R)); assert p.returncode == 0
    far = [i for i, r in enumerate(R) if r[1] > .0015]; print(f"{a.out}: {len(R)} frames, {sum(r[2] for r in R)} made between two real ones, none while he speaks" + (f"; LOOK at {far}: parts there come from the network alone" if far else ""))
