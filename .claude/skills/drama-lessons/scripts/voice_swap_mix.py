#!/usr/bin/env python3
"""Another treatment of the clips' voices laid into a mix that is already finished: the same words at the same place, the music, the
rooms, the effects and the picture untouched.

Why (editor 2026-12-28, C20_GIFTTAG_EN: 'Potrdi glas B'): the voice of a whole ad changes after its scenes are approved. Each scene was
mixed by its own script, with patches, mutes and moved words; building them all again risks every one of those decisions.
What it does: finds every spoken stretch of the finished VOICE STEM in the clips it was cut from (waveform match against the raw or
isolated sound of each clip, to the sample), and puts the new voice of that clip there, under the old one's outline: what was muted
or cut stays muted or cut, and each stretch keeps its old loudness. A stretch found in no clip (a dry voice-over take) stays as it is.

    python3 voice_swap_mix.py <voice stem.wav> <out.wav> [--clips S01,S02,...] [--new tmp/voice_new] [--map <out.json>] [--keep a-b ...]
        run from the ad folder; sources tmp/iso/<clip>_voice.wav (else _src.wav), new voices <new>/<clip>.wav
    python3 voice_swap_mix.py --compare <old voice layer.wav> <new voice layer.wav>        any two voice layers of the same cut
--keep a-b   seconds of the stem that stay as they are. The map lists every stretch: from, to, clip, its place in the clip, the match.
Prints the stretches that were found, the ones that stayed (look at each), and how far the new words lie from the old ones; then the
comparison: GONE for a sound of the old voice that the new one does not have, NEW for one it adds, MOVED for a phrase more than 20 ms
away, LEVEL for a phrase more than 4 dB louder or quieter beside its neighbours."""
import argparse, glob, json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR, LO = 48000, 4000

def load(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if not r.stdout: sys.exit(f"no sound in {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)
def db(x, h=480): return 10 * np.log10((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
def runs(on, gap=0, least=1):
    q = []
    for i in np.flatnonzero(on):
        if q and i - q[-1][1] <= gap: q[-1][1] = i + 1
        else: q.append([i, i + 1])
    return [(a, b) for a, b in q if b - a >= least]

def cut(x, b, n):
    """n samples of x from sample b, silence outside it"""
    z = np.zeros(n); u, v = max(0, b), min(len(x), b + n)
    if v > u: z[u - b:v - b] = x[u:v]
    return z
def like(s, y): return abs(float(np.dot(s, y))) / (np.linalg.norm(s) * np.linalg.norm(y) + 1e-9)

class Bank:
    """all sources behind each other, searched at once"""
    def __init__(self, src):
        from scipy.fft import rfft, next_fast_len
        self.at, x = [], []; n = 0
        for c, y in src.items(): self.at.append((n, c, len(y))); x += [y, np.zeros(2 * LO)]; n += len(y) + 2 * LO
        self.x = np.concatenate(x); self.m = next_fast_len(len(self.x) + 2 * LO, real=True); self.F = rfft(self.x, self.m, workers=2); self.cs = np.concatenate([[0], np.cumsum(self.x ** 2)])
    def find(self, seg):
        """the best place of seg: (match 0..1, source, sample in it)"""
        from scipy.fft import rfft, irfft
        n = len(seg); seg = seg - seg.mean(); c = np.abs(irfft(self.F * np.conj(rfft(seg, self.m, workers=2)), self.m, workers=2)[:len(self.x) - n]); e = np.sqrt(np.maximum(self.cs[n:-1] - self.cs[:-n - 1], 1e-9)); c = c / (e * (np.linalg.norm(seg) + 1e-9)); c[e < .02 * e.max()] = 0
        i = int(np.argmax(c)); a, k, _ = [q for q in self.at if q[0] <= i][-1]; return float(c[i]), k, i - a

def compare(o, n):
    """the new voice layer against the old one; returns the number of places to look at"""
    m = min(len(o), len(n)); a, b = db(o[:m]), db(n[:m]); ta, tb = np.percentile(a[a > -70], 90), np.percentile(b[b > -70], 90); a, b = a - ta, b - tb; bad = 0
    near = lambda x: np.max(np.stack([np.roll(x, k) for k in range(-4, 5)]), 0)                     # a sound 40 ms away is the same sound
    for i, j in runs((a > -26) & (near(b) < a - 14), 3, 8): bad += 1; print(f"GONE  {i / 100:7.2f}-{j / 100:.2f} s: the old voice has a sound at {a[i:j].max():.0f} dB, the new one {b[i:j].max():.0f} dB")
    for i, j in runs((b > -26) & (near(a) < b - 14), 3, 8): bad += 1; print(f"NEW   {i / 100:7.2f}-{j / 100:.2f} s: the new voice has a sound at {b[i:j].max():.0f} dB, the old one {a[i:j].max():.0f} dB")
    lag, lev = [], []
    for i, j in runs(a > -30, 20, 30):
        x, y = np.clip(db(o[i * 480:j * 480], 48) - ta, -35, 0) + 35, np.clip(db(np.pad(n, (4800, 4800))[i * 480:j * 480 + 9600], 48) - tb, -35, 0) + 35; x = x - x.mean(); e = np.sqrt(np.maximum(np.convolve(y ** 2, np.ones(len(x)), "valid") - np.convolve(y, np.ones(len(x)), "valid") ** 2 / len(x), 1e-6)); c = np.correlate(y, x, "valid") / e; k = int(np.argmax(c)) - 100
        lag.append((i / 100, j / 100, k)); w = a[i:j] > -20; lev.append(float(b[i:j][w].mean() - a[i:j][w].mean()) if w.sum() > 5 else np.nan)
    for i, j, k in lag:
        if abs(k) > 20: bad += 1; print(f"MOVED {i:7.2f}-{j:.2f} s: {k:+d} ms")
    v = np.array(lev); mid = np.nanmedian(v)
    for (i, j, k), l in zip(lag, v):
        if l == l and abs(l - mid) > 4: bad += 1; print(f"LEVEL {i:7.2f}-{j:.2f} s: {l - mid:+.1f} dB against the other phrases")
    print(f"compared: {len(lag)} phrases, timing median {np.median([q[2] for q in lag]):+.0f} ms (from {min(q[2] for q in lag):+d} to {max(q[2] for q in lag):+d}), phrase levels within {np.nanpercentile(np.abs(v - mid), 90):.1f} dB for nine in ten; {bad} place(s) to look at"); return bad

if __name__ == "__main__":
    if "--compare" in sys.argv: f = [q for q in sys.argv[1:] if q != "--compare"]; compare(load(f[0]), load(f[1])); sys.exit()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("stem"); p.add_argument("out"); p.add_argument("--clips"); p.add_argument("--new", default="tmp/voice_new"); p.add_argument("--map"); p.add_argument("--keep", nargs="*", default=[])
    a = p.parse_args(); stem, _ = sf.read(a.stem, always_2d=True); old = stem.mean(1); keep = [tuple(map(float, k.split("-"))) for k in a.keep]
    clips = a.clips.split(",") if a.clips else sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{a.new}/*.wav")); src = {c: next((f for f in (f"tmp/iso/{c}_voice.wav", f"tmp/iso/{c}_src.wav") if os.path.exists(f)), None) for c in clips}
    bank48 = {c: load(f) for c, f in src.items() if f}; B = Bank({c: resample_poly(x, LO, SR) for c, x in bank48.items()}); o4 = resample_poly(old, LO, SR)
    L = db(old); top = np.percentile(L, 97); on = L > top - 38; P = []
    for i, j in runs(on, gap=8, least=8):                          # a stretch of speech, looked at in pieces of 1.2 s so a cut inside it shows
        k = max(1, round((j - i) / 120)); e = np.linspace(i, j, k + 1).round().astype(int); P += list(zip(e[:-1], e[1:]))
    R = []; last = None
    for i, j in P:
        if any(x * 100 <= (i + j) / 2 <= y * 100 for x, y in keep): R.append([i, j, None, 0, 0.0]); continue
        s = old[i * 480:j * 480]
        if last and (m := like(s, cut(bank48[last[0]], i * 480 + last[1], len(s)))) > .6: R.append([i, j, *last, m]); continue      # it runs on in the same clip
        m, c, at = B.find(o4[i * LO // 100:j * LO // 100]); w = 60; z = cut(bank48[c], at * SR // LO - w, len(s) + 2 * w); b = at * SR // LO - w + int(np.argmax(np.abs(np.correlate(z, s, "valid"))))
        m = like(s, cut(bank48[c], b, len(s))); R.append([i, j, c, b - i * 480, m]); last = (c, b - i * 480) if m >= .5 else last
    good = [r[4] >= .45 for r in R]                                # a weak piece follows its neighbours when it matches there almost as well
    for n, r in enumerate(R):
        if good[n]: continue
        for q in [R[k] for k in (n - 1, n + 1) if 0 <= k < len(R) and good[k] and abs(R[k][0] - r[0]) < 250]:
            s = old[r[0] * 480:r[1] * 480]; m = like(s, cut(bank48[q[2]], r[0] * 480 + q[3], len(s)))
            if m > max(.3, r[4] * .85): r[2:] = [q[2], q[3], m]; good[n] = True; break
        if not good[n]: r[2] = None
    G = []
    for r in R:                                                    # neighbours of the same clip on the same clock are one stretch
        if G and G[-1][2] == r[2] and (r[2] is None or abs(G[-1][3] - r[3]) < 96) and (r[0] - G[-1][1] < 60 or r[2]): G[-1][1] = r[1]; G[-1][4].append(r[4])
        else: G.append([r[0], r[1], r[2], r[3], [r[4]]])
    new = np.zeros(len(old)); M = []; vn = {}; edge = lambda n: (max(0, G[n][0] - 12 if n == 0 else max(G[n][0] - 12, (G[n - 1][1] + G[n][0]) // 2)), min(len(L), G[n][1] + 25 if n == len(G) - 1 else min(G[n][1] + 25, (G[n][1] + G[n + 1][0]) // 2)))
    for n, (i, j, c, off, m) in enumerate(G):
        x, y = edge(n); s0, s1 = x * 480, min(len(old), y * 480); k = 240; w = np.ones(s1 - s0); w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
        if c is None: new[s0:s1] += old[s0:s1] * w; M.append({"from": i / 100, "to": j / 100, "clip": None, "note": "stays as it is"}); continue
        v = vn.setdefault(c, load(f"{a.new}/{c}.wav")); z = cut(v, s0 + off, s1 - s0)
        o = L[x:y]; open_ = np.convolve(o > -78, np.ones(5), "same") > 0; g = np.repeat(open_.astype(float), 480)[:len(z)]; g = np.pad(g, (0, len(z) - len(g)), "edge"); g = np.convolve(g, np.ones(480) / 480, "same"); z = z * g      # muted stays muted
        lz = db(z); sp = (o[:len(lz)] > o.max() - 22) & (lz > lz.max() - 30); d = 10 * np.log10((10 ** (o[:len(lz)][sp] / 10)).mean()) - 10 * np.log10((10 ** (lz[sp] / 10)).mean()); z = z * 10 ** (d / 20)
        # without a compressor a quiet phrase can fall under the music that was mixed for the old voice: what is more than 2 dB away comes back to 2, the gain changes in the pauses
        lz = db(z); kx, kg = [0.0], [0.0]
        for u, t in runs(o[:len(lz)] > o.max() - 30, 10, 12):
            q = (o[u:t] > o[u:t].max() - 18) & (lz[u:t] > lz[u:t].max() - 25); e = float((o[u:t][q] - lz[u:t][q]).mean()) if q.sum() > 5 else 0.0; e = float(np.clip(e - np.clip(e, -2, 2), -6, 6)); kx += [u - 3, t + 3]; kg += [e, e]
        if len(kx) > 1: kg[0] = kg[1]; z = z * 10 ** (np.interp(np.arange(len(z)) / 480, np.maximum.accumulate(kx), kg) / 20)
        new[s0:s1] += z * w; q = np.correlate(np.clip(db(z)[2:-2], o.max() - 35, None) - (o.max() - 35), np.clip(o[2:-2], o.max() - 35, None) - (o.max() - 35), "full"); lag = int(np.argmax(q)) - (len(o[2:-2]) - 1)
        M.append({"from": i / 100, "to": j / 100, "clip": c, "clip_from": round((i * 480 + off) / SR, 3), "match": round(float(np.mean(m)), 2), "gain": round(float(d), 1), "lag_ms": lag * 10})
    pk = np.abs(new).max(); sf.write(a.out, np.stack([new] * stem.shape[1], 1).astype(np.float32), SR, subtype="FLOAT")
    if a.map: json.dump(M, open(a.map, "w"), indent=1)
    t = sum(m["to"] - m["from"] for m in M if m["clip"]); s = [m for m in M if not m["clip"]]
    for m in M: print(f"{m['from']:7.2f}-{m['to']:7.2f}  " + (f"{m['clip']:6s} from {m['clip_from']:6.2f} s  match {m['match']:.2f}  gain {m['gain']:+.1f} dB  lag {m['lag_ms']:+d} ms" + ("  <<< LOOK" if m["match"] < .5 or abs(m["lag_ms"]) > 20 else "") if m["clip"] else "stays as it is"))
    print(f"{a.out}: {t:.1f} s of speech replaced in {len(M) - len(s)} stretches, {sum(m['to'] - m['from'] for m in s):.1f} s kept in {len(s)}; peak {20 * np.log10(pk + 1e-9):.1f} dB")
    compare(old, new)
