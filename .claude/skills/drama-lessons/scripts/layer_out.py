#!/usr/bin/env python3
"""layer_out.py: one laid sound out of a finished mix, everything else bit for bit (an effect the editor does not want, free, a few seconds).
    python3 layer_out.py <edl.json> <second of the list>                                                 names the layers that sound at that second
    python3 layer_out.py <edl.json> <layer number> <scene mix.wav> <film mix.wav> <start s> <out.wav>    takes that layer out
scene mix   tmp/<NAME>_mix.wav, as intercut.py left it for this list; start s: the second of the film at which the list starts (0 for a scene on its own)
film mix    the uncompressed mix before the limiter (after it, or from an .m4a, the subtraction is no longer exact)
The layer is built as intercut.py lays it (in, out, loop, lp, hp, room, db or env, fades), its gain in the film is measured from the scene mix beside it, and it is subtracted. Printed: how much is left of
it, and that no sample outside it moved. Then limiter and AAC as before, the picture with -c:v copy; and take the layer out of the list too, or the next render brings it back.
Made for C20_GIFTTAG_EN v12 (2026-12-29): the boom at 1:12 out of a 9 minute film."""
import json, os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, sosfiltfilt
if len(sys.argv) not in (3, 7): sys.exit(__doc__)
SR = 48000; L = json.load(open(sys.argv[1]))["layers"]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12); fit = lambda y, x: float((y * x).sum() / max((x * x).sum(), 1e-12))
def pcm(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode: sys.exit(f"{f}: {r.stderr.decode()[-200:]}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
def layer(y):
    """(first sample, signal) of a layer, as intercut.py adds it"""
    x = pcm(y["file"])[int(y.get("in", 0) * SR):int(y["out"] * SR) if "out" in y else None]
    if y.get("loop"): x = np.vstack([x] * (int(np.ceil(y["loop"] * SR / len(x))) + 1))[:int(y["loop"] * SR)]
    if y.get("lp"): x = sosfiltfilt(butter(4, y["lp"], "low", fs=SR, output="sos"), x, axis=0)
    if y.get("hp"): x = sosfiltfilt(butter(2, y["hp"], "high", fs=SR, output="sos"), x, axis=0)
    if y.get("room"):
        n = int(y["room"] * SR); r = np.random.default_rng(5).normal(size=n) * np.exp(-5 * np.arange(n) / n); r /= np.sqrt((r ** 2).sum()); x = .55 * x + .6 * np.stack([fftconvolve(x[:, i], r)[:len(x)] for i in (0, 1)], 1)
    e = y.get("env", [[0, y.get("db", 0)]]); x = x * 10 ** (np.interp(np.arange(len(x)) / SR + y["at"], [p[0] for p in e], [p[1] for p in e]) / 20)[:, None]
    a, b = int(y.get("fade_in", .01) * SR), int(min(y.get("fade_out", .03), len(x) / SR / 2) * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None] ** 2
    return int(round(y["at"] * SR)), x
if len(sys.argv) == 3:
    t = float(sys.argv[2])
    for i, y in enumerate(L):
        if y["at"] - 1.5 > t or ("out" in y and not y.get("loop") and y["at"] + y["out"] - y.get("in", 0) < t - .5): continue
        at, x = layer(y); a = at / SR; p = x[max(0, int((t - .5 - a) * SR)):max(0, int((t + .5 - a) * SR))]
        if a - 1.5 <= t < a + len(x) / SR: print(f"{i}: {os.path.basename(y['file'])} from {a:.2f} s, {len(x) / SR:.1f} s long, {db(p):.0f} dB around {t:.1f} s" + (", music" if y.get("music") else "") if len(p) else f"{i}: {os.path.basename(y['file'])} starts at {a:.2f} s")
    sys.exit()
i, scene, film, start, out = int(sys.argv[2]), sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6]
if os.path.abspath(out) == os.path.abspath(film): sys.exit("give the new mix another name than the old one")
at, x = layer(L[i]); s = pcm(scene); q = sf.info(film)
if q.samplerate != SR: sys.exit(f"{film}: {q.samplerate} Hz, not {SR}")
m, _ = sf.read(film, dtype="float64", always_2d=True); o = int(round(start * SR)); at0 = max(0, at); x = x[at0 - at:][:len(s) - at0]; n = len(x)
near = [(max(0, at0 - 8 * SR), at0), (at0 + n, min(len(s), at0 + n + 8 * SR))]; near = [w for w in near if w[1] - w[0] > SR] or [(at0, at0 + n)]
S, F = np.vstack([s[a:b] for a, b in near]), np.vstack([m[o + a:o + b] for a, b in near]); k = fit(F, S); rest = db(F - k * S) - db(F)
print(f"{L[i]['file']} at {(o + at0) / SR:.2f} s of the film, {n / SR:.2f} s; the scene lies in the film at {20 * np.log10(abs(k) + 1e-12):+.2f} dB, the two differ by {rest:.0f} dB beside it")
if rest > -40: sys.exit("FAIL  the film's sound here is not that scene mix (another version, a limiter, a later change): find the mix it was made from")
w = m[o + at0:o + at0 + n].copy(); new = w - k * x; left = db(new - k * (s[at0:at0 + n] - x)) - db(k * x)
y = np.round(m * 32768) if q.subtype == "PCM_16" else m; y[o + at0:o + at0 + n] = np.round(new * 32768) if q.subtype == "PCM_16" else new
sf.write(out, y.clip(-32768, 32767).astype(np.int16) if q.subtype == "PCM_16" else y, SR, subtype=q.subtype)
g = lambda f: sf.read(f, dtype="float64", always_2d=True)[0]; d = np.flatnonzero(np.abs(g(film) - g(out)).max(1)); print(f"{out}: left of it {left:.0f} dB under itself; {len(d)} samples changed, " + (f"all from {d[0] / SR:.2f} to {d[-1] / SR:.2f} s" if len(d) else "none"))
for t in np.arange(0, min(n / SR, 3), .5): a, b = o + at0 + int(t * SR), o + at0 + int((t + .5) * SR); print(f"   {a / SR:7.2f} s  {db(g(film)[a:b]):6.1f} -> {db(g(out)[a:b]):6.1f} dB")
