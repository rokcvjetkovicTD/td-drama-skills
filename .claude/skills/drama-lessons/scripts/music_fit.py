#!/usr/bin/env python3
"""Fit a finished music track to the picture (free, after the order; made on C20_NEIGHBOUR_EN act 2, 2026-12-28: the first chord on the title, the bloom on the cut to the new face, the strongest chord on
the kiss, the last chord 0.1 s after the last word, with three cuts and 1.8 percent slower). A generated track is a chain of phrases of equal length, so whole phrases can be left out or repeated.

  music_fit.py beats <track> [--at <film s of the track's start>]
        every beat with its chord, bass note and level, four to a line: read off the phrase (the chords that return), the beat where the theme blooms, the strongest chord and the beat of the closing chord
  music_fit.py cut <fit.json> <out.wav>
        cuts, joins and stretches; prints where every named beat lands in the film and writes <out>.json with the start
fit.json: {"track": "music/A2.mp3",
           "keep": [[0, 8], [16, 48], [80, 92], [48, null]],          beats kept, in this order (null = to the end)
           "anchors": [[36, 441.223], [112, 518.0]],                  one or two beats and the film second each must fall on; two give the stretch (at most 2 percent: over that it stops)
           "show": [0, 68]}                                           more beats to print
A beat that is kept twice counts where it sounds the last time.
Where a cut is allowed: the chord BEFORE the join is the same on both sides (G | D and G | D), or the join is a plain cadence (A > D) under a line. The join lies 12 ms before the attack of the next chord,
120 ms crossfade: the attack covers it. Check after it: the level in 0.1 s steps and a spectrogram around every join next to the same chord change without a cut.
Aim: a chord 0.01 to 0.02 s after a picture cut, on the touch of a kiss (not on the lean in), just after the last word; never a chord on a word. Stretch: Rubber Band R3 (pip install --target <dir>
pylibrb, then PYTHONPATH=<dir>), else ffmpeg's rubberband filter; the pitch stays."""
import json, os, subprocess, sys
import numpy as np
SR, N = 48000, ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
db = lambda x: 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, 2)
def beats(y):
    """[time in the track, chord/bass, level dB] per beat"""
    import librosa
    hop, sr = 256, 22050; lo = librosa.resample(y.mean(1), orig_sr=SR, target_sr=sr); H = librosa.effects.harmonic(lo, margin=2.0)
    C = librosa.feature.chroma_cqt(y=H, sr=sr, hop_length=hop, fmin=librosa.note_to_hz("C2"), n_octaves=6); B = np.abs(librosa.cqt(lo, sr=sr, hop_length=hop, fmin=librosa.note_to_hz("C1"), n_bins=30))
    o = librosa.onset.onset_strength(y=lo, sr=sr, hop_length=hop); tempo = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=o, sr=sr, hop_length=hop))[0])
    while tempo > 100: tempo /= 2
    b = librosa.beat.beat_track(onset_envelope=o, sr=sr, hop_length=hop, start_bpm=tempo, tightness=300, trim=False)[1]; T = librosa.frames_to_time(b, sr=sr, hop_length=hop); T = np.append(T, T[-1] + np.median(np.diff(T)))
    Q = [(np.array([float((i - r) % 12 in k) for i in range(12)]), N[r] + m) for r in range(12) for k, m in (((0, 4, 7), ""), ((0, 3, 7), "m"))]; R = []
    for i in range(len(T) - 1):
        a, z = int(T[i] * sr / hop), max(int(T[i] * sr / hop) + 1, int(T[i + 1] * sr / hop)); c = C[:, a:z].mean(1); c = c / (np.linalg.norm(c) + 1e-9)
        R.append((float(T[i]), max(Q, key=lambda q: q[0] @ c)[1] + "/" + N[int(np.argmax(B[:, a:z].mean(1))) % 12], float(db(y[int(T[i] * SR):int(T[i + 1] * SR)]))))
    return R
def stretch(x, r):
    if abs(r - 1) < 1e-5: return x
    try:
        import pylibrb as rb
        O = rb.Option; s = rb.RubberBandStretcher(sample_rate=SR, channels=2, options=O.PROCESS_OFFLINE | O.ENGINE_FINER | O.CHANNELS_TOGETHER | O.THREADING_NEVER, initial_time_ratio=r, initial_pitch_scale=1.0)
        d = np.ascontiguousarray(x.T.astype(np.float32)); n, bs, o = d.shape[1], 4096, []; s.set_max_process_size(bs)
        for i in range(0, n, bs): s.study(d[:, i:i + bs], final=i + bs >= n)
        for i in range(0, n, bs):
            s.process(d[:, i:i + bs], final=i + bs >= n)
            while s.available() > 0: o.append(s.retrieve_available().copy())
        return np.concatenate(o, axis=1).T
    except ImportError:
        p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"rubberband=tempo={1 / r:.8f}:channels=together:transients=mixed:window=long", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
        if p.returncode: sys.exit("no Rubber Band here: pip install --target <dir> pylibrb and set PYTHONPATH=<dir>\n" + p.stderr.decode()[-200:])
        return np.frombuffer(p.stdout, np.float32).reshape(-1, 2)
if len(sys.argv) < 3: sys.exit(__doc__)
if sys.argv[1] == "beats":
    at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 0.0; R = beats(load(sys.argv[2])); d = np.diff([r[0] for r in R])
    print(f"{len(R)} beats, step {np.median(d):.3f} s ({60 / np.median(d):.1f} BPM), shortest {d.min():.3f}, longest {d.max():.3f}")
    for i in range(0, len(R), 4): print(f"{i:4d}  {at + R[i][0]:8.2f} s  " + " ".join(f"{r[1]:7s}" for r in R[i:i + 4]) + "  " + " ".join(f"{r[2]:4.0f}" for r in R[i:i + 4]))
else:
    from scipy.signal import butter, sosfiltfilt
    F = json.load(open(sys.argv[2])); out = sys.argv[3]; y = load(F["track"]); R = beats(y); K = F["keep"]; h = SR // 400
    hp = sosfiltfilt(butter(4, 300, "high", fs=SR, output="sos"), y.mean(1)); le = 20 * np.log10(np.sqrt(np.convolve(np.square(hp), np.ones(4 * h) / (4 * h), "valid")[::h].clip(0)) + 1e-6)
    def attack(b):                                                       # the start of the attack at beat b: the steepest 20 ms rise near it, back to where it begins
        c = int(R[b][0] * SR / h); k = np.arange(max(8, c - 40), min(len(le) - 9, c + 40)); i = int(k[int(np.argmax(le[k + 8] - le[k]))])
        while i > k[0] + 1 and le[i + 4] - le[i] > 1.0: i -= 1
        return i * h
    want = [b for b, _ in F["anchors"]] + F.get("show", []); XF, G = int(.12 * SR), int(.012 * SR); z, at, joins = np.zeros((0, 2)), {}, []
    for i, (p, q) in enumerate(K):
        a, e = (0 if p == 0 else attack(p) - G - XF), (len(y) if q is None else attack(q) - G); s = y[a:e].copy(); base = len(z) - (XF if i else 0) - a
        if i: w = np.linspace(0, np.pi / 2, XF)[:, None]; z[-XF:] = z[-XF:] * np.cos(w) + s[:XF] * np.sin(w); z = np.vstack([z, s[XF:]]); joins.append((base + attack(p)) / SR); print(f"join {i}: {R[K[i - 1][1] - 1][1]} | {R[p][1]}   (in the track before beat {p}: {R[p - 1][1]})")
        else: z = s
        for b in want:
            if p <= b and (q is None or b < q): at[b] = (base + attack(b)) / SR
    A = F["anchors"]; r = (A[1][1] - A[0][1]) / (at[A[1][0]] - at[A[0][0]]) if len(A) > 1 else 1.0
    if abs(r - 1) > .02: sys.exit(f"the two anchors ask for {100 * (r - 1):+.1f} percent: over 2 percent it is heard; keep or drop another phrase")
    x = stretch(z, r); start = A[0][1] - at[A[0][0]] * r; import soundfile as sf; sf.write(out, x.astype(np.float32), SR, subtype="FLOAT")
    json.dump({"start": start, "ratio": r, "beats": {str(b): start + t * r for b, t in at.items()}, "joins": [start + t * r for t in joins]}, open(out + ".json", "w"), indent=1)
    print(f"{out}: {len(x) / SR:.2f} s, {100 * (r - 1):+.2f} percent longer, starts at {start:.3f} s of the film; joins at " + ", ".join(f"{start + t * r:.2f}" for t in joins) + "; " + ", ".join(f"beat {b} at {start + t * r:.3f}" for b, t in sorted(at.items())))
