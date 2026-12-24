#!/usr/bin/env python3
"""Lip-sync proof on the closed sounds: at every m, b and p the lips must be shut. For short lines (under about 4 s), where
lip_offset.py finds no clear match (r under 0.8), this is the check that decides (L448).
usage: lip_closures.py <clip.mp4> <voice.wav> <words.json> [--face left|right] [--shift seconds] [t0 t1 ...]
  words.json: [[start, end, word], ...] (tmp/words/<clip>.json, written by finishing). --shift moves the voice on purpose (a self-test).
For each m/b/p: the moment the voice closes (the dip of its 800-4000 Hz band near the letter's place) and the moment the lips are nearest
to shut in the picture. Then all sounds together: the picture is moved against the voice from -0.4 to +0.4 s, and the move with the mouths
most shut is the lag (natural: lips 0 to 80 ms ahead of the voice). Verdict: OK when that lag is within -0.12 to +0.06 s and two thirds are
shut in time; WARN lips otherwise: look at those places with mouth_sheet.py 0.042. Fewer than 4 sounds: no verdict, look at the sheet.
Two people in the picture: give the speaker's side with --face and the seconds they speak (t0 t1 ...), one run per speaker; without it the
larger face is measured, which may be the listener, and there is no verdict (C20_NEIGHBOUR_EN S36). A word that Whisper stretched back
over the silence before it is cut to where the voice starts (S33j "Emma").
Self-test: a voice moved by 0.15 s and more is found."""
import sys, json, os, subprocess, warnings, numpy as np
warnings.filterwarnings("ignore"); os.environ.setdefault("GLOG_minloglevel", "3"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "drama-ad", "scripts"))
SR = 16000
def gaps(vid, face=None):
    """lip gap / mouth width for every frame (nan: no face), and the frame rate"""
    import cv2, mediapipe as mp
    from common import FACE_MODEL
    from mediapipe.tasks.python import vision, BaseOptions
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2, min_face_detection_confidence=.3))
    c = cv2.VideoCapture(vid); fps = c.get(cv2.CAP_PROP_FPS); g = []; gaps.two = 0
    while True:
        ok, f = c.read()
        if not ok: break
        if f.shape[1] > 720: f = cv2.resize(f, (540, round(540 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
        h, w = f.shape[:2]; r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB))).face_landmarks
        if not r: g.append(np.nan); continue
        gaps.two += len(r) > 1; L = (min if face == "left" else max)(r, key=lambda q: q[13].x) if face else max(r, key=lambda q: max(p.y for p in q) - min(p.y for p in q)); P = lambda k: np.array([L[k].x * w, L[k].y * h])
        g.append(np.mean([np.linalg.norm(P(a) - P(b)) for a, b in ((13, 14), (82, 87), (312, 317))]) / np.linalg.norm(P(78) - P(308)))
    lm.close(); return np.array(g), fps
def band(voice, shift=0.0):
    """level of the 800-4000 Hz band every 5 ms, dB"""
    from scipy.signal import butter, sosfiltfilt
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
    if shift: n = int(abs(shift) * SR); x = np.concatenate([np.zeros(n), x]) if shift > 0 else x[n:]
    y = sosfiltfilt(butter(4, [800, 4000], "band", fs=SR, output="sos"), x); k = 80; m = 240
    e = np.array([np.sqrt((y[max(0, i - m // 2):i + m // 2] ** 2).mean()) if i + 1 < len(y) else 0 for i in range(0, len(y), k)]); return 20 * np.log10(e + 1e-6)
def sounds(words, shift=0.0, spans=None):
    """(letter, word, expected second) of every m, b, p that is spoken with shut lips"""
    out = []
    for a, b, w in words:
        t = "".join(c for c in w.lower() if c.isalpha() or c == "'"); a, b = a + shift, b + shift
        if spans and not any(s <= (a + b) / 2 <= e for s, e in spans): continue
        for i, c in enumerate(t):
            if c not in "mbp" or (c == "p" and t[i + 1:i + 2] == "h") or (i and t[i - 1] == c) or (c == "b" and t[i - 1:i] == "m" and i == len(t) - 1): continue
            out.append((c, w.strip(), a + (b - a) * i / max(1, len(t)), i == 0))
    return out
def check(vid, voice, words, shift=0.0, spans=None, say=True, face=None):
    g, fps = gaps(vid, face); e = band(voice, shift); rows = []; op = np.nanpercentile(g, 85); two = not face and gaps.two > len(g) / 3
    def trim(w):                            # a first word stretched back over the silence before it: cut to 80 ms before the voice starts
        s = e[max(0, int((w[0] + shift) / .005)):int((w[1] + shift) / .005)]; on = int(np.argmax(s > s.max() - 30)) * .005 if len(s) else 0
        return [w[0] + on - .08 if on > .15 else w[0], *w[1:3]]
    words = [trim(w) for w in words]
    for c, w, t, first in sounds(words, shift, spans):
        r = .13 if first else .16; i0, i1 = max(0, int((t - r) / .005)), int((t + r) / .005); s = e[i0:i1]
        if len(s) < 10: continue
        x = np.arange(i0, i1) * .005; ta = x[np.argmin(s + 60 * np.abs(x - t))]                     # the dip nearest to the letter's place
        f0, f1 = max(0, int((ta - .25) * fps)), min(len(g), int((ta + .25) * fps) + 1); v = g[f0:f1]
        if len(v) < 6 or np.isnan(v).any(): continue
        y = np.arange(f0, f1) / fps + .5 / fps; k = int(np.argmin(v + .12 * np.abs(y - ta))); near = v[np.abs(y - ta) <= 2.5 / fps]
        rows.append((c, w, ta, y[k] - ta, near.min(), v[k]))
    if not rows: print("no m, b or p with a visible mouth"); return None
    ta = np.array([r[2] for r in rows]); gg = np.where(np.isnan(g), op, g); S = np.arange(-.4, .401, 1 / fps / 2); fr = np.arange(len(g)) / fps + .5 / fps
    cost = np.array([np.mean([min(op, np.interp(t + s, fr, gg)) for t in ta]) for s in S]); cost = np.convolve(np.pad(cost, 1, "edge"), [.25, .5, .25], "valid"); best = float(S[np.argmin(cost + .02 * np.abs(S))])
    d = np.array([r[3] for r in rows]); shut = np.array([r[4] < .06 for r in rows])
    if say:
        for r in rows: print(f"  {r[0]} {r[1]:14s} voice shut {r[2]:6.2f} s | lips {r[3] * 1000:+5.0f} ms | gap within 2 frames {r[4]:.3f}{'' if r[4] < .06 else '  <- not shut there'}")
    ok = shut.mean() >= .66 and (-.125 <= best <= .065 or shut.all() and abs(np.median(d)) <= .065); few = len(rows) < 4 or two
    print(f"{os.path.basename(vid)}{f' (voice moved {shift:+.2f} s)' if shift else ''}: {len(rows)} closed sounds, lips against voice {best * 1000:+.0f} ms, shut in time {shut.mean():.0%} -> "
          f"{'two faces, the larger one was measured: give --face left|right and the seconds of each speaker' if two else 'too few sounds for a verdict: mouth_sheet.py' if few else 'OK' if ok else 'WARN lips'}"); return True if few else ok
if __name__ == "__main__":
    a = sys.argv[1:]; sh = 0.0
    if "--shift" in a: i = a.index("--shift"); sh = float(a[i + 1]); del a[i:i + 2]
    fc = None
    if "--face" in a: i = a.index("--face"); fc = a[i + 1]; del a[i:i + 2]
    q = "--quiet" in a; a = [x for x in a if x != "--quiet"]
    T = [float(x) for x in a[3:]]; W = json.load(open(a[2])); W = [x[:3] if not isinstance(x, dict) else [x.get("start", x.get("t0")), x.get("end", x.get("t1")), x.get("word", x.get("w"))] for x in W]
    r = check(a[0], a[1], W, sh, list(zip(T[::2], T[1::2])) or None, not q, fc); sys.stdout.flush(); os._exit(0 if r is not False else 1)
