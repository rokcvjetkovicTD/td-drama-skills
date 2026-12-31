#!/usr/bin/env python3
"""Which vowel was really spoken? The first two formants of a doubtful word, beside words of the same speaker whose vowel is certain.
usage: vowel_check.py <clip> <t0-t1:label> [<t0-t1:label> ...]     seconds of the clip; the doubtful word first, one or two sure words after it
For a word that two recognisers hear differently, or that a full transcript 'corrects' (German 'Tasse' or 'Tesse', 'das' or 'der', 'ihn lieben' or 'im Leben').
A rough guide for a woman's voice (Hz, first / second): long i 280-370 / 2300-2800, long e 380-480 / 2200-2600, short e 550-700 / 1900-2300, a 750-1000 / 1300-1700.
Compare with the sure words, not with the table: a child's voice lies higher. Frames under -33 dB are left out; the longest steady stretch is the vowel."""
import sys, subprocess, numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import resample_poly
if len(sys.argv) < 3: sys.exit(__doc__)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
def formants(t):
    a = x[int(t * 16000):int(t * 16000) + 480]
    if len(a) < 480: return [], -99
    y = resample_poly(a, 10, 16); y = np.append(y[0], y[1:] - .97 * y[:-1]) * np.hamming(len(y)); r = np.correlate(y, y, "full")[len(y) - 1:]; o = 12
    if r[0] <= 0: return [], -99
    A = np.concatenate([[1], -solve_toeplitz(r[:o] * np.r_[1.0001, np.ones(o - 1)], r[1:o + 1])]); z = [k for k in np.roots(A) if k.imag > 0]
    f = sorted(np.angle(k) * 10000 / 2 / np.pi for k in z if -np.log(abs(k)) * 10000 / np.pi < 400 and np.angle(k) * 10000 / 2 / np.pi > 180)
    return f, 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
for arg in sys.argv[2:]:
    span, _, label = arg.partition(":"); a, b = map(float, span.split("-")); v = []
    for t in np.arange(a, b, .02):
        f, db = formants(t); s = [q for q in f if q > 1200]
        if db > -33 and f and s and f[0] < 1150: v.append((t, f[0], s[0]))
    if not v: print(f"{label or span:14s} no voiced frames"); continue
    print(f"{label or span:14s} median {np.median([q[1] for q in v]):4.0f} / {np.median([q[2] for q in v]):4.0f} Hz   " + " ".join(f"{t:.2f}:{p:.0f}/{q:.0f}" for t, p, q in v))
