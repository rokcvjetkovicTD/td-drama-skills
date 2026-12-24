#!/usr/bin/env python3
"""Look at speech by its energy when a word-time check says that a line is dragged, late or swallowed. Whisper stretches the first
word of a line back over the silence or the breath before it (C20_NEIGHBOUR_EN: 'DRAGGED x2.01' on a line that was right, a
caption 3.5 s early), and it writes a swallowed word as if it had been said. The level curve and the spectrogram do neither.

    python3 speech_look.py S32 S32j ...                               (run from the ad folder)
        the voiced stretches of clips/<clip>.mp4 (start-end, median pitch) beside the guide lines of its dialogue plan:
        a stretch missing or far shorter than in the guide = a swallowed word; the first stretch is the caption's start
    python3 speech_look.py out.png file:from:to[:label] ...
        spectrograms one under the other with pitch (cyan) and loudness (white, 60 dB), 50 ms ticks: the clip, its raw take and
        the recorded line on one sheet show which word is missing and where a word from the recorded take can be joined
        (inside a nasal or a stop, pitch and level equal on both sides; a label has no colon in it)"""
import glob, json, os, subprocess, sys
import numpy as np, librosa


def pcm(f, a=None, b=None):
    cut = ["-ss", str(a), "-t", str(b - a)] if a is not None else []
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *cut, "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)


def stretches(x, under=33, gap=.10, least=.05):
    n = len(x) // 160
    if n < 10: return []
    d = 10 * np.log10((x[:n * 160].reshape(n, 160) ** 2).mean(1) + 1e-12); o = []
    for i in np.flatnonzero(d > np.percentile(d, 99) - under):
        if o and i / 100 - o[-1][1] < gap: o[-1][1] = (i + 1) / 100
        else: o.append([i / 100, (i + 1) / 100])
    return [q for q in o if q[1] - q[0] >= least]


def pitch(x, a, b):
    y = x[int(a * 16000):int(b * 16000)]
    if len(y) < 1600: return 0
    f, v, _ = librosa.pyin(y, fmin=65, fmax=420, sr=16000, frame_length=1024, hop_length=160); f = f[v & ~np.isnan(f)]
    return float(np.median(f)) if len(f) > 4 else 0


def show(x, at=0): return " | ".join(f"{a + at:.2f}-{b + at:.2f}" + (f" {p:.0f} Hz" if (p := pitch(x, a, b)) else "") for a, b in stretches(x)) or "nothing"


def sheet(out, parts):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(parts), 1, figsize=(17, 3.6 * len(parts)))
    for x, a in zip(np.atleast_1d(ax), parts):
        f, s, e = a[0], float(a[1]), float(a[2]); y = pcm(f, s, e); S = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=512, win_length=320, hop_length=40)), ref=np.max)
        x.imshow(S[:200], origin="lower", aspect="auto", extent=[s, e, 0, 6250], vmin=-62, vmax=0, cmap="magma")
        f0, v, _ = librosa.pyin(y, fmin=65, fmax=420, sr=16000, frame_length=1024, hop_length=80); x.plot(s + np.arange(len(f0)) / 200, np.where(v, f0 * 10, np.nan), "c.", ms=4)
        r = librosa.feature.rms(y=y, frame_length=320, hop_length=80)[0]; x.plot(s + np.arange(len(r)) / 200, 6250 * (1 + 20 * np.log10(r / r.max() + 1e-3) / 60), "w", lw=1.2)
        x.set_ylim(0, 6250); x.set_xlim(s, e); x.set_title((a[3] if len(a) > 3 else f) + "   (cyan: pitch x10 Hz, white: loudness, 60 dB)", fontsize=10); x.set_xticks(np.arange(s, e, .05 if e - s < 5 else .25)); x.tick_params(axis="x", labelsize=7)
    plt.tight_layout(); plt.savefig(out, dpi=75); print(out)


a = sys.argv[1:]
if not a or a[0].startswith("-"): sys.exit(__doc__)
if a[0].endswith((".png", ".jpg")): sheet(a[0], [q.split(":") for q in a[1:]]); sys.exit(0)
for c in a:
    print("==", c, "\n  clip  ", show(pcm(f"clips/{c}.mp4")))
    plan = next(iter(sorted(glob.glob(f"comfy-*/{c}_dialogue.json") + glob.glob(f"tmp/dlg/{c}_plan.json"), key=os.path.getmtime, reverse=True)), None)
    if not plan: print("  no dialogue plan (comfy-<task>/<clip>_dialogue.json): only the clip"); continue
    for l in json.load(open(plan, encoding="utf-8"))["lines"]:
        f = next((q for q in [l["file"]] + [os.path.join(d, l["file"]) for d in (os.path.dirname(plan), *glob.glob("comfy-*"))] if os.path.isfile(q)), None)
        print(f"  guide {l['speaker']:8s}", show(pcm(f), l["start"]) if f else f"{l['file']} is gone", "  ", l["text"])
