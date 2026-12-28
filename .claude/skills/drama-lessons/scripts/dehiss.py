#!/usr/bin/env python3
"""A clip's own sound (Demucs no_vocals stem, or a silent clip's raw sound) without the hiss of the video model; steps, cloth, a door
or a tray stay.

HappyWan's sound carries a steady hiss 23 to 33 dB under the speech that sinks under the words and swells between them. The voice
isolation takes it off the voice, but the own-sound layer brings it straight back between the lines: that is what "badly recorded,
static" was in C20_NEIGHBOUR_EN L04 (editor 2026-12-24). Its level is read where it stands, per frequency (70th percentile over
time, not its lowest: the hiss is missing under the words), and only events that stand 4 to 9 dB over it pass. The continuous
sound of the place is the scene's bed, laid once under everything, never the hiss of twelve different takes.

    python3 dehiss.py <in: wav or mp4> <out.wav>        prints the steady part and the events before and after
Used by intercut.py and own_sound.py (function dehiss). For own sounds only, never for a voice."""
import subprocess, sys
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter, uniform_filter1d
from scipy.signal import istft, stft
SR = 48000

def dehiss(x, over=3.0, floor=-30, pct=70, voiced=False):
    """x: samples x channels at 48 kHz; voiced: the sound still holds the voice (a raw clip): the hiss is read in the pauses only, and a deep hum
    counts as an event too (a phone's buzz at 175 Hz, C20_NEIGHBOUR_EN S27: over the whole clip its band is full of the speaker's own pitch)"""
    L, k = len(x), min(SR // 2, len(x) - 1)
    if L < SR // 4: return x
    n = 2048; f, _, Z = stft(np.vstack([x[k:0:-1], x, x[-2:-k - 2:-1]]), SR, nperseg=n, noverlap=n * 3 // 4, axis=0)     # f x ch x t, the ends mirrored
    P = (np.abs(Z) ** 2).mean(1); e = P.sum(0); ok = e > np.percentile(e, 99) * 1e-9
    if ok.sum() < 20: return x
    if voiced:
        q = 10 * np.log10(e + 1e-20); quiet = ok & (q < np.percentile(q, 95) - 24); ok = quiet if quiet.sum() >= 40 else ok & (q < np.percentile(q[ok], 25))
    N = np.percentile(uniform_filter(P, (7, 3))[:, ok], pct, axis=1); N = np.convolve(np.pad(N, 8, mode="edge"), np.ones(17) / 17, "valid")
    lo = 10 ** (floor / 20); G = np.clip(1 - over / np.maximum(uniform_filter(P, (5, 1)) / (N[:, None] + 1e-20), 1e-6), lo, 1)
    m = (f > 200) & (f < 6000); B = 10 * np.log10(P[m].sum(0) / (N[m].sum() + 1e-20) + 1e-9)
    if voiced: m = (f > 80) & (f < 6000); B = np.maximum(B, 10 * np.log10(P[m].sum(0) / (N[m].sum() + 1e-20) + 1e-9))
    ev = uniform_filter1d(maximum_filter1d(np.clip((B - 4) / 5, 0, 1), 7), 3); G = uniform_filter1d(lo + (G - lo) * ev[None], 3, axis=1)
    y = istft(Z * G[:, None, :], SR, nperseg=n, noverlap=n * 3 // 4, time_axis=2, freq_axis=0)[1]; y = (y if y.shape[0] > y.shape[-1] else y.T)[k:k + L]
    return y if len(y) == L else np.pad(y, ((0, L - len(y)), (0, 0)))

def read(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); raise SystemExit(1)
    import soundfile as sf
    x = read(sys.argv[1]); y = dehiss(x); sf.write(sys.argv[2], y.astype(np.float32), SR)
    lev = lambda z: 10 * np.log10((z[:len(z) // 480 * 480] ** 2).mean(1).reshape(-1, 480).mean(1) + 1e-12); a, b = lev(x), lev(y)
    print(f"{sys.argv[2]}: steady part {np.percentile(a, 50):.1f} -> {np.percentile(b, 50):.1f} dBFS, events (loudest 3 %) {np.percentile(a, 97):.1f} -> {np.percentile(b, 97):.1f}")
