#!/usr/bin/env python3
"""One tone for a speaker from line to line and no sharp s sounds: the last look at the voices layer of a finished cut (after voice_restore.py, before the mix).

    python3 voice_even.py <voices.wav> <phrases.json>                       measures only: every speaker's tone against a finished drama, the sharp lines by film time
    python3 voice_even.py <voices.wav> <phrases.json> --out <new.wav> [--knee -17.5]   evens it out (under a minute for a film of 9 minutes), then measures the new file;
                                                                            --knee: from which level to the vowels an s is held (-16 leaves more s, -19 less)
    python3 voice_even.py --tone <film's voices.wav> <phrases.json> <tone.json>     the tone of another film's speakers (the ad's own reference: a minute or two of it through Demucs,
                                                                            its lines from ref/transcript.json); then  --ref <tone.json>  leads our speakers towards that film
phrases.json: [[from s, to s, "Sarah"], ...], a line or a breath group each (the captions' times with the speaker of lines.json), every line of the film: the voice-over and a scene with captions of
its own too. WARN outside = voices no row covers: they get the curve of the nearest row (C20_NEIGHBOUR_EN: the list had come from the caption rows of the clips and ended at 8:15.5, so the last line and the
whole voice-over, 22 s, were not evened out, and the editor was told the polish covers the whole film).

Why: the lines of one speaker come from many clips, each restored on its own, so her voice changes its tone from cut to cut, and the restored voice is far brighter
on top than a mixed drama. Two finals of this editor were sent back for "weak" voices with every clip at PQ 7 to 8 (C20_NAN_EN, C20_GIFTTAG_EN): that meter hears only up to 8 kHz.
C20_GIFTTAG_EN, 128 phrases, against the finished reference drama (39): 8 to 12 kHz against 0.5 to 1 kHz -17.5 dB in the middle (reference -26.3), 39 lines over -14 (reference none);
the strongest s sounds 14.4 dB under the vowels (17.9). After this script: -22.5, no line over -14, s sounds 18.0 under; every word, start time (lag 0 samples), breath and laugh the same; PQ 7.49 to 7.47. The first
version held the s sounds down to 19.2 and took 5 to 8 kHz 4 dB under the reference (voice_polish.py --measure): that is the way to a muffled voice, so they stop at the reference now.
What it does, line by line: the tone curve measured on the vowels moves three quarters of the way to the speaker's own middle, which itself moves 60 % towards the reference (at most -5 and
+4 dB under 4 kHz, never brighter on top); s sounds over -17.5 dB to the line's vowels are cut to a third (at most 11 dB, fully from 8 kHz up, not at all under 4.5); the line keeps its loudness, a line that sinks far under its
speaker's usual level comes up by at most 3 dB. It is an equaliser: no compressor, no isolation, no model, so nothing is spoken again.
voice_polish.py is the same idea one step earlier, clip by clip with one fixed curve (it also cuts the lows); this one works on the finished cut and evens the lines out against each other. Never both, unless this script alone leaves its WARN: voices that start
brighter than about -16.5 dB in the middle need the polish on the clips first (C20_OMA_DE: alone -20.8 with 17 lines over -14, after the polish -22.4 with none; tools.md).
Which film is the target is a choice, so measure the ad's own reference first (--tone): C20_NEIGHBOUR_EN's has 5 to 6 dB more at 2 to 4 kHz on the vowels and 3 to 5 dB less at 200 to 500 Hz than the
house reference, and our voices, 'too bright' against the house one, are boxy and set back against it. Towards the house one a voice gets softer, towards that one clearer and closer: the editor took
that one (2026-12-30, from a file with the same passages now / softer / clearer), so the ad's own reference is what we propose first.
It changes a voice the editor may have approved: it is said, and the editor hears the same places before and after in one file (R45). A faint or rough voice is not its case."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
SR = 48000; C = np.array([90, 130, 200, 320, 500, 800, 1250, 2000, 3150, 5000, 7000, 9000, 11500, 14500.])       # centres of the tone curve
REF = np.array([-22.2, -3.7, 4.0, 2.9, 2.2, 1.0, -3.1, -7.4, -11.5, -18.7, -25.5, -30.3, -34.1, -40.1])           # the reference drama's speakers (V1), vowels, dB against 350 to 1800 Hz
KNEE, RATIO, MOST = -17.5, 3.0, -11.0; T = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"


def frames(m, n, h): p = np.pad(m, (n // 2, n)); return np.lib.stride_tricks.sliding_window_view(p, n)[::h][:(len(p) - n) // h + 1]


def tone(m, P, n=2048, h=512):                                                                       # the tone of every line on its vowel frames: on all frames the s sounds read 10 to 20 dB too bright
    w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / SR); F = []
    for a, b, _ in P:
        Z = np.abs(np.fft.rfft(frames(m[int(a * SR):int(b * SR)], n, h) * w, axis=1)) ** 2; lo, hi = Z[:, (f > 200) & (f < 3000)].sum(1), Z[:, (f > 4500) & (f < 14000)].sum(1)
        on = lo > lo.max() * 10 ** -2.2; v = on & (hi < lo * .1); p = Z[v if v.sum() >= 6 else on].mean(0); F.append([10 * np.log10(p[(f >= c / 1.42) & (f < c * 1.42)].mean() * c + 1e-20) for c in C])
    F = np.array(F); return F - F[:, [4, 5, 6]].mean(1, keepdims=True)


def bandlev(x, lo, hi): return 10 * np.log10((sosfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), x) ** 2) + 1e-14)


def measure(m, P):
    n = SR // 200; pw = lambda lo, hi: (lambda y: 10 * np.log10((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-14))(sosfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), m)); mid, air, ess, vow = pw(500, 1000), pw(8000, 12000), pw(5000, 12000), pw(200, 3000); R = []
    for a, b, w in P:
        i, j = int(a * 200), max(int(a * 200) + 20, int(b * 200)); e = lambda x: 10 * np.log10((10 ** (x[i:j] / 10)).mean()); R.append((a, w, e(air) - e(mid), np.percentile(ess[i:j], 97) - np.percentile(vow[i:j], 92)))
    for w in sorted({r[1] for r in R}):
        q = np.array([r[2:] for r in R if r[1] == w]); print(f"  {w:12s}{len(q):4d} lines  8-12 kHz {np.median(q[:, 0]):6.1f} dB (from line to line {np.percentile(q[:, 0], 90) - np.percentile(q[:, 0], 10):4.1f})   strongest s {np.median(q[:, 1]):6.1f} dB, a tenth over {np.percentile(q[:, 1], 90):5.1f}")
    al = np.array([r[2:] for r in R]); hot = [r for r in R if r[2] > -14]; print(f"  all         {len(R):4d} lines  8-12 kHz {np.median(al[:, 0]):6.1f} dB (finished reference drama -26.3)       strongest s {np.median(al[:, 1]):6.1f} dB (reference -17.9)")
    if len(hot) > .03 * len(R) or np.median(al[:, 0]) > -19: print(f"WARN bright: {len(hot)} of {len(R)} lines stand over -14 dB at 8 to 12 kHz, like the voices a reviewer sent back: " + ", ".join(f"{T(r[0])} {r[1]}" for r in sorted(hot, key=lambda r: -r[2])[:12]) + (" ..." if len(hot) > 12 else ""))
    return al


def outside(m, P):                                                                                   # voices no row covers
    n = SR // 20; e = 10 * np.log10((m[:len(m) // n * n].reshape(-1, n).astype(np.float64) ** 2).mean(1) + 1e-14); on = e > np.percentile(e, 97) - 26; t = (np.arange(len(e)) + .5) / 20
    for a, b, _ in P: on &= (t < a - .3) | (t > b + .3)
    R = []
    for k in np.nonzero(on)[0]:
        if R and k - R[-1][1] <= 16: R[-1][1] = k; R[-1][2] += 1
        else: R.append([k, k, 1])
    R = [(a / 20, (b + 1) / 20, c / 20) for a, b, c in R if c >= 8]
    if R: print(f"WARN outside: {sum(r[2] for r in R):.0f} s of voice in no row of phrases.json: " + ", ".join(f"{T(a)} to {T(b)}" for a, b, _ in R[:10]) + (" ..." if len(R) > 10 else "") + "  (a line or the voice-over: add its rows; a laugh, a sob: nothing to do)")
    return R


def ola(x, n, h, gain):                                                                              # x: one channel; gain(frame spectra) -> spectra; root-Hann windows, a quarter hop
    w = np.sqrt(np.hanning(n + 1)[:n]); K = len(x) // h + 3; p = np.pad(x.astype(np.float64), (n, n)); Z = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(p, n)[n // 2::h][:K] * w, axis=1)
    y = np.fft.irfft(gain(Z), n, axis=1) * w; Y = np.zeros(len(x) + 2 * n)
    for k in range(4): z = y[k::4].reshape(-1); s = n // 2 + k * h; z = z[:len(Y) - s]; Y[s:s + len(z)] += z
    return Y[n:n + len(x)] / 2.0


def even(X, P):
    m = X.mean(1).astype(np.float64); Tn = tone(m, P); who = sorted({p[2] for p in P}); G = np.zeros_like(Tn); mid = {w: np.median(Tn[[i for i, p in enumerate(P) if p[2] == w]], 0) for w in who}
    pull = lambda d: np.select([C < 4000, C < 8000], [np.clip(.6 * d, -2.5, 2.5), np.clip(.3 * d, -2.5, 0)], np.clip(.6 * d, -5, 0))          # 4 to 8 kHz carries the consonants: half as much there
    goal = {w: v + pull(REF - v) for w, v in mid.items()}
    for i, (a, b, w) in enumerate(P):
        d = goal[w] - Tn[i]; d[:3] = d[:3].mean(); d = np.convolve(np.pad(d, 1, mode="edge"), [.25, .5, .25], "valid"); s = min(1, (b - a) / 1.2); d *= .75 * s + .35 * (1 - s); G[i] = np.where(C < 4000, np.clip(d, -5, 4), np.clip(d, -8, 1.5))
    kx, ky = [], []                                                                                  # every line has its own curve; the next one takes over in the pause
    for i, (a, b, _) in enumerate(P): kx += [a - .02, b + .05]; ky += [i, i]
    for i in range(1, len(kx) - 1, 2):                                                               # two rows closer than 0.12 s: the change still takes 50 ms (without it the gain jumped inside a word: a click, C20_NEIGHBOUR_EN 0:40.74)
        if kx[i + 1] - kx[i] < .05: c = (kx[i] + kx[i + 1]) / 2; kx[i], kx[i + 1] = c - .025, c + .025
    if any(b <= a for a, b in zip(kx, kx[1:])): kx = list(np.maximum.accumulate(np.array(kx) + np.arange(len(kx)) * 1e-6))
    n, h = 2048, 512; f = np.fft.rfftfreq(n, 1 / SR); GF = np.array([np.interp(np.log(np.maximum(f, 30)), np.log(C), g) for g in G]); K = len(m) // h + 3; pos = np.interp(np.arange(K) * h / SR, kx, ky); i0 = np.floor(pos).astype(int); fr = pos - i0; i1 = np.minimum(i0 + 1, len(P) - 1)
    g1 = 10 ** (((1 - fr)[:, None] * GF[i0] + fr[:, None] * GF[i1]) / 20); Y = np.stack([ola(X[:, c], n, h, lambda Z: Z * g1[:len(Z)]) for c in range(X.shape[1])], 1); my = Y.mean(1)
    n, h = 512, 128; f = np.fft.rfftfreq(n, 1 / SR); K = len(m) // h + 3; Q = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(my, (n, n)), n)[n // 2::h][:K] * np.sqrt(np.hanning(n + 1)[:n]), axis=1)) ** 2
    hi = 10 * np.log10(1e-12 + Q[:, (f > 4500) & (f < 15000)].sum(1)); lo = 10 * np.log10(np.maximum(uniform_filter1d(Q[:, (f > 200) & (f < 3000)].sum(1), 5), 0) + 1e-12); lv = np.full(K, np.nan)
    for a, b, _ in P: i, j = int(a * SR / h), max(int(a * SR / h) + 2, int(b * SR / h)); lv[max(0, i - 8):j + 20] = np.percentile(lo[i:j], 92)
    ok = ~np.isnan(lv); lv = np.interp(np.arange(K), np.nonzero(ok)[0], lv[ok]); red = np.maximum(-np.maximum(0, hi - lv - KNEE) * (1 - 1 / RATIO), MOST); red = uniform_filter1d(minimum_filter1d(red, 5), 5); rel = np.empty_like(red); s = 0.
    for i, v in enumerate(red): s = v if v < s else s + (v - s) * .12; rel[i] = s                    # closes at once, opens over about 25 ms
    sh = np.clip(np.log2(np.maximum(f, 1) / 4500) / np.log2(8000 / 4500), 0, 1); O = np.stack([ola(Y[:, c], n, h, lambda Z: Z * 10 ** (rel[:len(Z), None] * sh[None] / 20)) for c in range(X.shape[1])], 1); mo = O.mean(1)
    kw = lambda x: sosfilt(butter(2, [180, 3500], "band", fs=SR, output="sos"), x); A, B = kw(m), kw(mo); at = lambda a, b: slice(int(a * SR), int(b * SR))                     # loudness of the vowels: a breath in a line fooled it by 5 dB
    keep = [float(np.clip(10 * np.log10((A[at(a, b)] ** 2).mean() / ((B[at(a, b)] ** 2).mean() + 1e-15)), -5, 5)) for a, b, _ in P]; top = [10 * np.log10(np.mean(np.sort(A[at(a, b)] ** 2)[-int(.4 * (b - a) * SR):]) + 1e-12) for a, b, _ in P]
    usual = {w: np.median([v for v, p in zip(top, P) if p[2] == w]) for w in who}; up = [float(np.clip(.6 * (usual[p[2]] - 1 - v), 0, 3)) for v, p in zip(top, P)]
    peak = float(np.abs(X).max()); up = [min(u, max(0., 20 * np.log10(peak / (np.abs(O[at(a, b)]).max() * 10 ** (k / 20) + 1e-9)))) for u, k, (a, b, _) in zip(up, keep, P)]     # never lifted over the layer's own ceiling: a shout in a mostly silent row read as a quiet line (+3 dB)
    g = [x + y for x, y in zip(keep, up)]
    O *= 10 ** (np.interp(np.arange(len(m)) / SR, kx, [g[i] for i in ky]) / 20)[:, None]
    print(f"tone moved by at most {np.abs(G[:, :9]).max():.1f} dB under 4 kHz (mean {np.abs(G[:, :9]).mean():.1f}), {-G[:, 9:].min():.1f} over it; s sounds held in {100 * (rel < -1).mean():.0f} % of the time, by at most {-rel.min():.0f} dB; quiet lines lifted: " + (", ".join(f"{T(p[0])} {p[2]} {u:+.1f}" for p, u in zip(P, up) if u > .8) or "none"))
    return O.astype(np.float32), peak


def hold(Y, peak, out):                                                                              # the equaliser pushed peaks to 1.12 to 1.25 where the layer had 0.84 (C20_NEIGHBOUR_EN): back to the layer's own ceiling with the chain's limiter, no delay
    over = int((np.abs(Y).max(1).reshape(-1)[:len(Y) // 480 * 480].reshape(-1, 480).max(1) > peak * 1.02).sum()); t = out + ".raw.wav"; sf.write(t, Y, SR, subtype="FLOAT")
    if not over or not .0625 <= peak <= 1: os.replace(t, out); print(f"highest peak {np.abs(Y).max():.2f} (before {peak:.2f})" + ("" if peak <= 1 else ": WARN the layer itself stands over full scale")); return Y
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t, "-af", f"alimiter=limit={peak:.4f}:attack=3:release=60:level=false:latency=1", "-c:a", "pcm_f32le", "-ar", str(SR), out], check=True); os.remove(t)
    Z, _ = sf.read(out, dtype="float32", always_2d=True); print(f"highest peak {np.abs(Y).max():.2f} held at {np.abs(Z).max():.2f}, the layer's own ceiling, in {over} hundredths of a second"); return Z


def main():
    global KNEE, REF
    A = sys.argv[1:]; out = None
    if A[:1] == ["--tone"] and len(A) == 4:
        x, sr = sf.read(A[1], dtype="float32", always_2d=True); P = [tuple(p[:3]) for p in json.load(open(A[2]))]
        if sr != SR: sys.exit("the voices must be 48 kHz")
        q = np.median(tone(x.mean(1), P), 0); json.dump([round(float(v), 1) for v in q], open(A[3], "w")); print("Hz  ", *[f"{int(c):6d}" for c in C]); print("dB  ", *[f"{v:6.1f}" for v in q]); print("house", *[f"{v:6.1f}" for v in REF]); return
    if "--ref" in A: i = A.index("--ref"); REF = np.array(json.load(open(A[i + 1])), float); del A[i:i + 2]
    if "--knee" in A: i = A.index("--knee"); KNEE = float(A[i + 1]); del A[i:i + 2]
    if "--out" in A: i = A.index("--out"); out = A[i + 1]; del A[i:i + 2]
    if len(A) != 2: sys.exit(__doc__)
    X, sr = sf.read(A[0], dtype="float32", always_2d=True); P = [tuple(p[:3]) for p in json.load(open(A[1]))]
    if sr != SR: sys.exit("the voices layer must be 48 kHz")
    if P != sorted(P, key=lambda p: p[0]) or any(b <= a for a, b, _ in P): sys.exit("phrases.json: in the order of the film, every line with its end after its start")
    dead = [T(a) for a, b, _ in P if np.abs(X[int(a * SR):int(b * SR)]).max() < 10 ** (-45 / 20)]
    if dead: sys.exit(f"no voice at {', '.join(dead[:8])}: the wrong layer, or the times are not the film's")
    print("now:"); measure(X.mean(1), P); outside(X.mean(1), P)
    if out: Y = hold(*even(X, P), out); print("after:"); measure(Y.mean(1), P)


if __name__ == "__main__": main()
