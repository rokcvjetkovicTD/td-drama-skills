#!/usr/bin/env python3
"""Clearer, more forward voices on the voices layer of a finished cut, for an editor who asks for it after the polish and the evening
(C20_OMA_DE, editor 2026-12-30 on hearing the polished B against the evened D: 'glasovi bolj jasni in izraziti'; of B, the clearer E
and the clips' raw sound: 'E ostane').

    python3 voice_clear.py <voices.wav> <phrases.json> <out.wav> [--ratio 2.5] [--under 5] [--knee -17.5] [--target tone.json]
        <voices.wav> and <phrases.json>: the layer and the phrases of cut_layers.py; the film's sound again with cut_layers.py --remix

Why: beside the reference film's voices the polished layer was not duller (1 to 4 kHz level with it) but looser: the loud vowels stood
8.9 dB over a line's middle (reference 7.6). The restore chain has no compressor because a compressor lifts the codec noise of a raw
generated voice; a restored voice has none left, so here it is safe (the floor between the words rose from -76 to -72 dB).
  1 a gentle compressor: threshold --under dB under the loud vowels of the layer, --ratio to 1, attack 8 ms, release 140 ms, the
    loudness of the speech band kept, the layer's own ceiling held. The quiet ends of lines and the consonants come forward
    (8.9 > 6.4 dB). It goes first: step 2 then holds the s sounds it lifted.
  2 voice_even.py led towards a clearer target than the house one (--ref): less at 130 to 320 Hz, more at 1.25 to 3 kHz, 5 to 7 kHz
    left alone, the house values from 9 kHz up, so one tone per speaker and no sharp top (the check a reviewer's rejections set, L401).
C20_OMA_DE: 1.25 to 5 kHz +1.6 to +2.7 dB, 8 to 12 kHz -21.7 dB in the middle with no WARN bright, the strongest s -15.7 dB, PQ
7.92 > 7.85, lag 0, no click. With a target 2 dB softer at 9 kHz only, 12 of 215 lines stayed over -14 dB: keep the house top.
It changes voices the editor approved: he hears the same places before and after (R45). plan.json "voice_clear" keeps the settings."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__))
#        90     130   200  320  500  800  1250  2000  3150  5000   7000   9000   11500  14500 Hz, dB against 350 to 1800 Hz on the vowels
CLEAR = [-13.0, -1.5, 2.7, 2.3, 2.5, 1.0, -1.9, -3.5, -6.4, -14.0, -21.5, -30.3, -34.1, -40.1]

def main():
    A = sys.argv[1:]; opt = {"--ratio": "2.5", "--under": "5", "--knee": "-17.5", "--target": ""}
    for k in list(opt):
        if k in A: i = A.index(k); opt[k] = A[i + 1]; del A[i:i + 2]
    if len(A) != 3: sys.exit(__doc__)
    src, phr, out = A; ratio, under = float(opt["--ratio"]), float(opt["--under"]); x, sr = sf.read(src, dtype="float32", always_2d=True)
    if sr != SR: sys.exit("the voices layer must be 48 kHz")
    m = x.mean(1).astype(np.float64); P = json.load(open(phr)); h = SR // 40

    def dyn(m):                                                                                      # per line: the loud vowels, the middle, the quiet end (25 ms levels)
        a = []
        for p in P:
            s = m[int(p[0] * SR):int(p[1] * SR)]; f = 10 * np.log10((s[:len(s) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-14)
            if len(f) >= 20: sp = f[f > np.percentile(f, 95) - 30]; a.append((np.percentile(sp, 95), np.percentile(sp, 50), np.percentile(sp, 15)))
        return np.array(a)
    d0 = dyn(m); loud = float(np.median(d0[:, 0])); thr = loud - under; t1, t2, tj = out + ".c.wav", out + ".c2.wav", out + ".tone.json"
    print(f"before: loud vowels {loud:.1f} dBFS in the middle, {np.mean(d0[:, 0] - d0[:, 1]):.1f} dB over a line's middle; threshold {thr:.1f} dBFS, {ratio} to 1")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", f"acompressor=threshold={10 ** (thr / 20):.5f}:ratio={ratio}:attack=8:release=140:knee=6:detection=rms:makeup=1",
                    "-c:a", "pcm_f32le", "-ar", str(SR), t1], check=True)
    c, _ = sf.read(t1, dtype="float32", always_2d=True); cm = c.mean(1).astype(np.float64); kw = lambda s: sosfilt(butter(2, [180, 3500], "band", fs=SR, output="sos"), s); sel = np.zeros(len(m), bool)
    for p in P: sel[int(p[0] * SR):int(p[1] * SR)] = True
    g = 10 * np.log10((kw(m)[sel] ** 2).mean() / (kw(cm)[sel] ** 2).mean()); c *= 10 ** (g / 20); d1 = dyn(cm * 10 ** (g / 20)); pk = float(np.abs(x).max())
    print(f"compressed: make-up {g:+.1f} dB, the loud vowels {np.mean(d1[:, 0] - d1[:, 1]):.1f} dB over a line's middle; peak {np.abs(c).max():.2f}, held at {pk:.2f}")
    sf.write(t1, c, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t1, "-af", f"alimiter=limit={min(pk, 1):.4f}:attack=3:release=60:level=false:latency=1", "-c:a", "pcm_f32le", "-ar", str(SR), t2], check=True)
    json.dump(json.load(open(opt["--target"])) if opt["--target"] else CLEAR, open(tj, "w"))
    r = subprocess.run([sys.executable, os.path.join(HERE, "voice_even.py"), t2, phr, "--ref", tj, "--knee", opt["--knee"], "--out", out], capture_output=True, text=True); o = r.stdout + r.stderr
    i = o.find("tone moved"); print(o[i:].strip() if i >= 0 else o[-1500:])
    for f in (t1, t2, tj): os.remove(f)
    if r.returncode: sys.exit(r.returncode)

if __name__ == "__main__":
    main()
