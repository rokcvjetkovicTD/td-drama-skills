#!/usr/bin/env python3
"""A steady room bed for a place from the sound HappyWan made in that place's own clips (R45, O26: a place's bed is built from the
clips' own sound; tools.md, Room tone). Run from the ad folder.

    python3 room_from_clips.py <out.wav> <clip id> [<clip id> ...] [--seconds 30] [--air]
        reads tmp/stems/htdemucs/<clip>_src/no_vocals.wav (the Demucs stem of the clip's raw sound without its voices; a clip without
        one is named and left out: `python3 -m demucs --two-stems vocals -n htdemucs -o tmp/stems tmp/iso/<clip>_src.wav`)
        --air   then air_bed.py on the result with three poles (620, 1000 and 2600 Hz: the hiss band off, the ends joined into a
                loop): <out> holds that version, the plain one stays beside it as <out minus .wav>_plain.wav

What it does: every stem high-passed at 60 Hz and cut into quarter seconds; of each clip the pieces between its 10th and 50th
percentile level whose neighbours are quiet too (no step, cup, door or music-like note of the model); every piece to the same rms; in
a random but repeatable order with 60 ms crossfades to the asked length, at -54 dBFS rms. The place's actions are not in it: those
stay on their frames in the clips' own-sound layer (own_sound.py). The edit list then names it under "rooms" with its "db".
Made for C20_OMA_DE (2026-12-30): ten places got their room from their own clips in place of four ordered beds. The model's air
is brighter than an ordered bed: with air_bed.py's two poles the hiss rule of the cut (roughcut.py WARN hiss cut) pushed the rooms to
38 to 47 dB under the dialogue and up to 32 percent of a place's pauses read empty (room_gaps.py); with the third pole they lie at 35
to 44 with 0 to 8 percent empty and no entry over the hiss limit. air_bed.py's "free of hiss at n dB" read 9 to 13 dB too loud for an
edit list's "db": start 12 dB under it and let the WARN lines of roughcut.py say the rest."""
import os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
SR = 48000

def main():
    A = sys.argv[1:]; air = "--air" in A; A = [a for a in A if a != "--air"]; secs = 30.0
    if "--seconds" in A: i = A.index("--seconds"); secs = float(A[i + 1]); del A[i:i + 2]
    if len(A) < 2: sys.exit(__doc__)
    out, clips = A[0], A[1:]; q = SR // 4; pieces = []; rng = np.random.default_rng(7)
    for c in clips:
        f = f"tmp/stems/htdemucs/{c}_src/no_vocals.wav"
        if not os.path.exists(f): print(f"  {c}: no stem ({f}), left out"); continue
        x, sr = sf.read(f, dtype="float32", always_2d=True); x = x.mean(1).astype(np.float64)
        if sr != SR: x = resample_poly(x, SR, sr)
        x = sosfiltfilt(butter(2, 60, "high", fs=SR, output="sos"), x); n = len(x) // q
        if n < 8: print(f"  {c}: under 2 s, left out"); continue
        P = x[:n * q].reshape(n, q); lv = 10 * np.log10((P ** 2).mean(1) + 1e-14); lo, hi, nb = np.percentile(lv, 10), np.percentile(lv, 50), np.percentile(lv, 60)
        ok = [i for i in range(1, n - 1) if lo <= lv[i] <= hi and lv[i - 1] <= nb and lv[i + 1] <= nb and lv[i] > -95]
        pieces += [P[i] / (np.sqrt((P[i] ** 2).mean()) + 1e-12) for i in ok]; print(f"  {c}: {len(ok)} of {n} quarter seconds, {lo:.0f} to {hi:.0f} dBFS in the raw stem")
    if len(pieces) < 8: sys.exit("too few quiet pieces for a bed: name more clips of the place")
    k = int(.06 * SR); step = q - k; N = int(secs * SR); y = np.zeros(N + q); w = np.ones(q); w[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2; w[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2; pos = 0; last = -1
    while pos < N:
        i = int(rng.integers(len(pieces)))
        if i == last and len(pieces) > 1: continue
        y[pos:pos + q] += pieces[i] * w; pos += step; last = i
    y = y[:N]; y *= 10 ** (-54 / 20) / (np.sqrt((y ** 2).mean()) + 1e-12); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    plain = out[:-4] + "_plain.wav" if air else out; sf.write(plain, y.astype(np.float32), SR, subtype="FLOAT")
    print(f"{plain}: {secs:.0f} s from {len(pieces)} pieces of {len(clips)} clips, -54 dBFS rms")
    if air:
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "air_bed.py"), plain, out, "620", "1000", "2600"], capture_output=True, text=True)
        print((r.stdout + r.stderr).strip())

if __name__ == "__main__":
    main()
