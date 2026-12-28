#!/usr/bin/env python3
"""A street, garden or room bed without its hiss band, its swells evened and its ends joined into a loop.

An ambience recording (ElevenLabs or a real one) has energy at 1 to 4 kHz, and between the lines that reads as static, "as if badly
recorded" (editor 2026-12-24, C20_NEIGHBOUR_EN): in its rough cut v4 the street lay 29 dB under the speech there, in every pause of
283 s. Turning the bed down takes the place away with it. Quiet air loses 6 to 12 dB an octave: each pole here takes 6.

    python3 air_bed.py <in: mp3, wav, mp4> <out.wav> [<pole Hz> ...]     poles 620 and 2600; a bright recording needs a third (1000)
    python3 air_bed.py <file>                                            only reads the file
Prints the bands against the whole and how loud the bed may lie before 1 to 4 kHz comes within 52 dB of the speech (R45)."""
import subprocess, sys
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, lfilter, sosfiltfilt
SR = 48000; BANDS = ((60, 250), (250, 1000), (1000, 4000), (4000, 12000))

def pcm(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)

def lev(x, h=480): n = len(x) // h; return 10 * np.log10((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-14)

def show(name, x):
    a = 10 * np.log10((x ** 2).mean() + 1e-14); e = lev(x, 4800); b = [np.median(lev(sosfiltfilt(butter(4, w, "band", fs=SR, output="sos"), x))) - a for w in BANDS]
    print(f"{name}: {len(x) / SR:.1f} s, swell {np.percentile(e, 95) - np.percentile(e, 5):.1f} dB, against the whole " + ", ".join(f"{p}-{q} Hz {v:.0f}" for (p, q), v in zip(BANDS, b)) + f" dB; free of hiss at {max(18, np.ceil(52 + b[2])):.0f} dB under the speech or lower")

def air(x, poles=(620, 2600)):
    for f in poles: k = 1 - np.exp(-2 * np.pi * f / SR); x = lfilter([k], [1, k - 1], x)
    x = sosfiltfilt(butter(2, 85, "high", fs=SR, output="sos"), x); e = np.sqrt(uniform_filter1d(x ** 2, int(.8 * SR)) + 1e-14)
    x = x * uniform_filter1d(np.clip(np.median(e) / e, 10 ** (-9 / 20), 10 ** (6 / 20)), int(.3 * SR)); x = x[int(.25 * SR):-int(.25 * SR)]
    n = min(int(1.2 * SR), len(x) // 3); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w)     # the end runs into the start
    return y / np.sqrt((y ** 2).mean()) * 10 ** (-30 / 20)

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    x = pcm(sys.argv[1]); show(sys.argv[1], x)
    if len(sys.argv) > 2:
        import soundfile as sf
        y = air(x, [float(v) for v in sys.argv[3:]] or (620, 2600)); sf.write(sys.argv[2], y.astype(np.float32), SR, subtype="PCM_24"); show(sys.argv[2], y)
