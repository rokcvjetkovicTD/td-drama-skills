#!/usr/bin/env python3
"""Leftovers in the voice track: short sounds that stand alone in silence (the end of a word or a hum left behind by a
cut, a patch or a splice). Seconds for a whole ad; run it on the voice track (no music) before a cut goes out.
    python3 lone_sounds.py <voice.wav> [longest ms, default 180]
Lists every sound of at most that length with 200 ms of quiet on both sides and a peak above -40 dB. Many are real
(a small laugh, a 'hm', a short word): look at the picture and the words there, and never remove one unasked. Found on
C20_LEITER_DE v39 after the editor heard it: 100 ms at 5:29.3, the end of an 'Mmm' at the head of a patch's audio.
CLICK: at most 25 ms, 16 dB over what is before it, and nothing at all after it: the end of a piece of sound that was cut or generated
with a click on it, never a consonant. It stands right behind a word, so the 200 ms rule above misses it (C20_GIFTTAG_EN 2026-12-28:
as loud as the voice at the end of a voice-over take, in the finished cut, seen by no check of words, timing or loudness)."""
import sys, numpy as np, soundfile as sf
v, sr = sf.read(sys.argv[1], always_2d=True); v = v[:, 0]; longest = int(sys.argv[2]) if len(sys.argv) > 2 else 180
h = int(.01 * sr); n = len(v) // h; e = 10 * np.log10((v[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); i = np.where(e > -48)[0]
R = [(r[0], r[-1] + 1) for r in np.split(i, np.where(np.diff(i) > 5)[0] + 1)] if len(i) else []; found = 0
for k, (a, b) in enumerate(R):
    pre, post = a - (R[k - 1][1] if k else 0), (R[k + 1][0] if k + 1 < len(R) else n) - b
    if (b - a) * 10 <= longest and pre >= 20 and post >= 20 and e[a:b].max() > -40:
        found += 1; print(f'{a // 6000}:{a / 100 % 60:05.2f}  {(b - a) * 10:3d} ms  peak {e[a:b].max():.0f} dB  quiet {pre * 10} ms before, {post * 10} ms after')
q = int(.005 * sr); p = 20 * np.log10(np.abs(v[:len(v) // q * q]).reshape(-1, q).max(1) + 1e-7); clicks = 0
for a in np.where((p[8:-6] > -40) & (p[9:-5] < p[8:-6] - 20))[0] + 8:      # the last loud 5 ms before a sudden end
    if p[a + 2:a + 6].max() < -80 and p[a - 8:a - 4].max() < p[a - 4:a + 1].max() - 16:
        clicks += 1; print(f'{a * 5 // 60000}:{a * .005 % 60:06.3f}  CLICK at {p[a]:.0f} dB, silence behind it: fade the end of that piece out')
print(f'{found} lone sound(s) and {clicks} click(s) in {len(R)} stretches of voice')
