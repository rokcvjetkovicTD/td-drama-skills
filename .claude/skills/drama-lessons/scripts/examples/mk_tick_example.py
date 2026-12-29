"""A wind-up alarm clock's ticking, made from nothing (free): every tick is two quick strikes of the escapement, 24 short metal modes with a pinch of noise, and a small carpeted room.
python3 mk_tick_example.py <out.wav> <length s> <tick times, comma separated>      HappyWan's own sound for the clock (C20_GIFTTAG_EN L09y) is a rattle without a tone (flatness .64-.88): a hiss under the word cortisol.
The kind was chosen from 15 by the AudioSet classifier (Tick .27, Tick-tock .17 = its first two names at two ticks a second)."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; out, dur, at = sys.argv[1], float(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")]; g = np.random.default_rng(7); nm, lo, hi, dec = 24, 1500, 11000, .0012
f = np.exp(g.uniform(np.log(lo), np.log(hi), nm)); a = g.uniform(.3, 1, nm); ph = g.uniform(0, 6.28, nm); d = dec * (3000 / f) ** .5 * g.uniform(.7, 1.3, nm)
def strike(tock, n=int(.06 * SR)):
    t = np.arange(n) / SR; k = .9 if tock else 1.0; y = (a[:, None] * np.exp(-t / d[:, None]) * np.sin(2 * np.pi * f[:, None] * k * t + ph[:, None])).sum(0) / np.sqrt(nm)
    y += 1.6 * sosfilt(butter(2, [lo, 14000], "bandpass", fs=SR, output="sos"), g.standard_normal(n) * np.exp(-t / .0012)); y[:6] *= np.linspace(0, 1, 6); return y
y = np.zeros(int((dur + .3) * SR))
for k, t in enumerate(at):
    for dt, q in ((-.009, .35), (0, 1.0)): i = max(0, int((t + dt) * SR)); s = strike(k % 2) * q * (1 if k % 2 == 0 else .8); y[i:i + len(s)] += s[:len(y) - i]
def room(seed):
    r = np.random.default_rng(seed); n = int(.2 * SR); h = sosfilt(butter(2, [400, 6000], "bandpass", fs=SR, output="sos"), r.standard_normal(n) * np.exp(-np.arange(n) / (.04 * SR))); return np.convolve(y, h / np.sqrt((h ** 2).sum()))[:len(y)]
S = np.stack([y + .25 * room(1), y + .25 * room(2)], 1)[:int(dur * SR)]; S *= .25 / np.abs(S).max(); S[-480:] *= np.linspace(1, 0, 480)[:, None]; sf.write(out, S.astype(np.float32), SR); print(out, dur, "s, ticks at", at)
