#!/usr/bin/env python3
"""Leftovers in the voice track: short sounds that stand alone in silence (the end of a word or a hum left behind by a
cut, a patch or a splice). Seconds for a whole ad; run it on the voice track (no music) before a cut goes out.
    python3 lone_sounds.py <voice.wav> [longest ms, default 180]
Lists every sound of at most that length with 200 ms of quiet on both sides and a peak above -40 dB. Many are real
(a small laugh, a 'hm', a short word): look at the picture and the words there, and never remove one unasked. Found on
C20_LEITER_DE v39 after the editor heard it: 100 ms at 5:29.3, the end of an 'Mmm' at the head of a patch's audio."""
import sys, numpy as np, soundfile as sf
v, sr = sf.read(sys.argv[1], always_2d=True); v = v[:, 0]; longest = int(sys.argv[2]) if len(sys.argv) > 2 else 180
h = int(.01 * sr); n = len(v) // h; e = 10 * np.log10((v[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); i = np.where(e > -48)[0]
R = [(r[0], r[-1] + 1) for r in np.split(i, np.where(np.diff(i) > 5)[0] + 1)] if len(i) else []; found = 0
for k, (a, b) in enumerate(R):
    pre, post = a - (R[k - 1][1] if k else 0), (R[k + 1][0] if k + 1 < len(R) else n) - b
    if (b - a) * 10 <= longest and pre >= 20 and post >= 20 and e[a:b].max() > -40:
        found += 1; print(f'{a // 6000}:{a / 100 % 60:05.2f}  {(b - a) * 10:3d} ms  peak {e[a:b].max():.0f} dB  quiet {pre * 10} ms before, {post * 10} ms after')
print(f'{found} lone sound(s) in {len(R)} stretches of voice')
