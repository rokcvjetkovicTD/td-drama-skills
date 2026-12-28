#!/usr/bin/env python3
"""Music under a whole film on its picture lock (C20_NEIGHBOUR_EN rough cut v12, 8:39, 2026-12-28; the sound pass of one act the editor approved is mix_act_stereo_example.py, this is the same recipe for a film
whose voices, own sounds and rooms are already approved). Approved by the editor on the first listen ('Glasba OK', 2026-12-28). The approved sound is not touched: it stays in the centre, only the music comes in, wide; the picture is copied.
What it adds to the one-act recipe: (1) the lock's own sound without the AAC step, rebuilt from its layers and proved against the film; (2) the voice's times from the voice's energy inside the caption rows and
the recognised words (a recogniser starts a word 0.1 to 0.7 s early after a pause, and wrote one 3 s early), so a swell lasts right up to the next word; (3) the 15 dB floor read only on the frames in which the
voice sounds. Read on whole seconds it left short swells up to 10 dB under the cue sheet and the last chord 11 dB; read on voiced frames, but with the soft end of a word counting alone, it still dipped more than 3 dB in 45
places (18 dB at most); as written here: 10 places, 7 dB at most, and no second with a voice under 15.5 dB; (4) a slow ride that takes 70 percent
of the track's own level swings out (5 dB at most), so a cue is as loud as the sheet says.
Copy into the ad folder, change the block below and music_cues.json, then:
  ASM_STEMS=tmp/mix/lock python3 <skill>/scripts/assemble_sync.py edl.json tmp/mix/lock_asm.mp4        the layers of the locked cut (tmp/mix/lock_dia.wav, lock_fx.wav; never cut the film's sound apart instead)
  python3 mix_film.py prep                the lossless sound, the voice's times, the voice-free gap of every cue: put those gaps into music_cues.json ("from" = its start, "to" = its end minus 0.1 s)
  python3 mix_film.py mix <out.mp4>       about 40 s for 9 min; prints the floor and the loudness of the music in every cue against the plan
music_cues.json: {"base_under_voice_db": 18, "duck_max_db": 2.5, "floor_db": 15, "acts": [{"file", "start", "fade_out": [from, to]}, ...], "hit": {"at", "under_voice_db"} (or none),
  "cues": [{"from", "to", "db" (over the base), "feel", "points": [[s, dB], ...] (an own curve, optional)}, ...]}. db: a short gap +3 to +6, a wordless beat +8 to +10, the big wordless moments +12 to +13, a key line -1.
An act ends on its closing chord and fades under the first chord of the next act (416.2 to 418.3 here, the title's black at 416.2); the last chord sits 0.1 s after the last word and fades with the picture.
Then: arc_sheet.py <out> --sections ... (0 LEVEL holes), the words of both cuts (small.en: as many as before), the picture stream's md5 equal, a spectrogram of the act change and of the end."""
import json, os, re, subprocess, sys, tempfile, numpy as np, soundfile as sf
from scipy.signal import lfilter, fftconvolve
from scipy.ndimage import minimum_filter1d, uniform_filter1d
LOCK, LAYERS, STARTS = "out/C20_NEIGHBOUR_EN_RoughCut_v11.mp4", "tmp/mix/v11", "tmp/asm_starts_v11.json"        # the locked film, the prefix of its layers, tmp/asm_starts.json of that build
WORDS = "tmp/mix/words_v11.json"                                                                                  # [[start, end, word], ...] of the locked film from the recogniser
CAPS = {"L04_scene": "tmp/L04_scene_v10_captions.ass"}                                                            # a scene file with its own captions; every clip else tmp/<clip>_subs_full.mp4.ass or _tv.ass
IN_FX = [(381.70, 385.60), (386.88, 396.55), (404.78, 407.50)]                                                    # voices that lie in the fx layer (a voice on the phone)
SR = 48000; H = SR // 20; DB = lambda p: 10 * np.log10(p + 1e-12)                                                  # one frame = 50 ms
def layers():
    d, _ = sf.read(LAYERS + "_dia.wav"); x, _ = sf.read(LAYERS + "_fx.wav"); n = min(len(d), len(x)); v = d[:n].copy()
    for a, b in IN_FX: v[int(a * SR):int(b * SR)] += x[int(a * SR):int(b * SR)]
    return d[:n], x[:n], v
def fpow(x, nf):                                             # power per frame, the mean of the channels
    p = np.mean(np.square(x), axis=1) if x.ndim > 1 else np.square(x); return np.append(p, np.zeros(nf * H - len(p))).reshape(nf, H).mean(1)
def prep():
    d, x, v = layers(); m = d + x
    ff = lambda af, tail: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af] + tail, input=m.tobytes(), capture_output=True)
    g = -16 - float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", ff("aformat=channel_layouts=stereo,ebur128=framelog=quiet", ["-f", "null", "-"]).stderr.decode())[-1])      # assemble_sync's own last step
    b = np.frombuffer(ff(f"volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false,aformat=channel_layouts=stereo", ["-f", "f32le", "-"]).stdout, np.float32).reshape(-1, 2)
    b = np.vstack([b[144:], np.zeros((144, 2), np.float32)])[:len(m)]; sf.write(LAYERS + "_base.wav", b, SR, subtype="FLOAT"); gain = g - 3.0103; json.dump({"gain_db": gain}, open(LAYERS + "_base.json", "w"))   # the limiter looks 3 ms ahead
    a = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", LOCK, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
    n = min(len(a) - 144, len(b)); a = a[144:144 + n, 0].astype(float); c = b[:n, 0].astype(float); w = 10 * SR; L = [float(DB(np.mean(a[i:i + w] ** 2)) - DB(np.mean((a[i:i + w] - c[i:i + w]) ** 2))) for i in range(0, n - SR, w)]
    print(f"the lock's sound without AAC: the difference to the film lies {min(L):.0f} to {max(L):.0f} dB under it (under 25: the layers are not of this film)")
    nf = len(v) // H + 1; lv = DB(fpow(v, nf) * 10 ** (gain / 10)); t = (np.arange(nf) + .5) * .05; sec = lambda s: sum(float(q) * k for q, k in zip(s.split(":"), (3600, 60, 1))); ok = np.zeros(nf, bool); rows = 0
    for e, s in zip(json.load(open("edl.json"))["clips"], json.load(open(STARTS))):
        k = os.path.splitext(os.path.basename(e["file"]))[0]; c = [CAPS[k]] if k in CAPS else [f for f in (f"tmp/{k}_subs_full.mp4.ass", f"tmp/{k}_tv.ass") if os.path.exists(f)]
        for l in open(max(c, key=os.path.getmtime), encoding="utf-8") if c else []:
            if l.startswith("Dialogue:"):
                q = l.split(",", 9); a, z = sec(q[1]), sec(q[2])
                if z > e["in"] and a < e["out"]: ok |= (t > s[1] + max(a, e["in"]) - e["in"] - .2) & (t < s[1] + min(z, e["out"]) - e["in"] + .1); rows += 1
    for a, z, _ in json.load(open(WORDS)): ok |= (t > a - .1) & (t < z + .15)
    on = ok & (lv > -38); on = np.convolve(np.convolve(on, np.ones(7), "same") > 0, np.ones(7), "same") >= 7; np.savez(LAYERS + "_speech.npz", on=on); print(rows, "caption rows; a voice sounds", round(on.sum() * .05, 1), "s of", round(len(v) / SR, 1))
    e = np.flatnonzero(np.diff(np.concatenate([[1], on.astype(int), [1]]))); gaps = [(t[a] - .025, t[b - 1] + .025) for a, b in zip(e[::2], e[1::2])]
    for c in json.load(open("music_cues.json"))["cues"]:
        g0 = max(gaps, key=lambda g: min(g[1], c["to"] + .6) - max(g[0], c["from"] - .6)); print(f'{c["from"]:8.2f} -{c["to"]:8.2f} {c["db"]:+5.1f}  voice-free {g0[0]:8.2f} -{g0[1]:8.2f}  {c["feel"][:50]}')
kw = lambda x: lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def lufs(y):
    f = os.path.join(tempfile.mkdtemp(), "l.wav"); sf.write(f, y.astype(np.float32), SR, subtype="FLOAT"); e = subprocess.run(["ffmpeg", "-nostdin", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; os.remove(f)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def filt(x, lo=None, hi=None, o=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** (2 * o))
    if hi: g *= 1 / np.sqrt(1 + (f / hi) ** (2 * o))
    return np.fft.irfft(X * g, len(x))
def low_hit(root=73.42):                                     # a soft drum on the key's root (D2 here), with harmonics at 170 to 900 Hz for a phone speaker and a short wide tail; made here, no order
    t = np.arange(int(3.2 * SR)) / SR; rng = np.random.default_rng(7); att = lambda m: .5 - .5 * np.cos(np.pi * np.clip(t / m, 0, 1)); ph = 2 * np.pi * np.cumsum(root * (1 + .22 * np.exp(-t / .035))) / SR
    h = att(.010) * np.exp(-t / .50) * np.sin(ph) + .35 * att(.03) * np.exp(-t / .65) * np.sin(ph / 2) + .22 * filt(rng.standard_normal(len(t)) * np.exp(-t / .05) * att(.004), 40, 180) * 8; h = filt(h, lo=34); u = h / np.abs(h).max()
    h0 = np.tanh(5 * u); h0 -= (h0 @ u) / (u @ u) * u; hh = filt(h0, 170, 900, 4); h = u + .55 * hh * np.sqrt(np.mean(u ** 2)) / np.sqrt(np.mean(hh ** 2))
    ir = np.stack([filt(rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR / .30), 60, 600) for _ in (0, 1)], 1); wet = np.stack([fftconvolve(h, ir[:, c])[:len(t)] for c in (0, 1)], 1)
    return (np.stack([h, h], 1) + wet * np.sqrt(np.mean(h ** 2)) / np.sqrt(np.mean(wet ** 2)) * .35) * fade(t, 2.2, 3.2)[:, None]
fade = lambda t, a, b: np.where(t <= a, 1.0, np.where(t >= b, 0.0, .5 + .5 * np.cos(np.pi * np.clip((t - a) / (b - a), 0, 1))))
def mix(out):
    Q = json.load(open("music_cues.json")); GL = 10 ** (json.load(open(LAYERS + "_base.json"))["gain_db"] / 20); B, _ = sf.read(LAYERS + "_base.wav"); _, _, voice = layers(); voice = voice * GL; N = min(len(B), len(voice)); B, voice = B[:N], voice[:N]
    D = N / SR; nf = N // H + 1; tf = (np.arange(nf) + .5) * H / SR; on = np.append(np.load(LAYERS + "_speech.npz")["on"], np.zeros(nf, bool))[:nf]; ramp = lambda v: np.interp(np.arange(N) / SR, tf, v)
    V = lufs(np.stack([voice, voice], 1)); base = V - Q["base_under_voice_db"]; P = []                             # 1. the cue sheet as a curve: a swell rises only after the last word and is down before the next
    for k, c in enumerate(Q["cues"]):
        if "points" in c: P += [tuple(p) for p in c["points"]]; continue
        f, t, d = c["from"], c["to"], c["db"]; pr = Q["cues"][k - 1] if k and f - Q["cues"][k - 1]["to"] < .45 else None; nx = Q["cues"][k + 1] if k + 1 < len(Q["cues"]) and Q["cues"][k + 1]["from"] - t < .45 else None
        p0, n0 = pr["db"] if pr else 0.0, nx["db"] if nx else 0.0; up, dn = float(np.clip(.11 * abs(d - p0), .3, 1.5)), float(np.clip(.1 * abs(d - n0), .3, 1.3)); q = min(1, (t - f) * .8 / (up + dn)); up, dn = c.get("rise", up) * q, c.get("fall", dn) * q
        P += [(f - .05, p0), (f - .05 + up, d)] if d >= p0 else [(f - .3, p0), (f + .05, d)]
        if d >= n0: P += [(t + .05 - dn, d), (t + .05, n0)]
    P.sort(key=lambda x: x[0]); auto = uniform_filter1d(np.interp(tf, [p[0] for p in P], [p[1] for p in P]), 3)
    near = np.convolve(on, np.ones(5), "same") > 0; duck = np.zeros(nf)                                             # 2. the duck: 100 ms down, 500 ms up
    for k in range(1, nf): d = -Q["duck_max_db"] if near[k] else 0.0; duck[k] = duck[k - 1] + (.4 if d < duck[k - 1] else .1) * (d - duck[k - 1])
    mus = np.zeros((N, 2))
    for k, a in enumerate(Q["acts"]):                                                                             # 3. every act on the film's time line, its slow level swings evened out
        y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", a["file"], "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
        z0, z1 = a["start"] + (.3 if k else 0), min(a["fade_out"][0] - (1.2 if k + 1 < len(Q["acts"]) else 0), D) if k + 1 < len(Q["acts"]) else D - .2; i = int(round(a["start"] * SR)); s0 = max(0, -i); n = min(len(y) - s0, N - max(0, i)); p = np.sum(np.square(kw(y)), axis=1)
        c = np.cumsum(np.insert(p, 0, 0)); L = 3 * SR // 2; t = np.clip((tf * SR).astype(int) - i, 0, len(y) - 1); lo, hi = np.maximum(0, t - L), np.minimum(len(y), t + L); st = -.691 + DB((c[hi] - c[lo]) / np.maximum(1, hi - lo))
        use = (tf >= z0) & (tf <= z1); I = -.691 + DB(np.mean(p[int(max(0, z0 * SR - i)):int(z1 * SR - i)])); r = np.clip(-.7 * (st - I), -5, 5); r[~use] = np.interp(tf[~use], tf[use], r[use])
        o = np.zeros((N, 2)); o[max(0, i):max(0, i) + n] = y[s0:s0 + n]; mus += o * (10 ** (ramp(base - I + r + auto + duck) / 20) * fade(np.arange(N) / SR, *a["fade_out"]))[:, None]
    hit = np.zeros((N, 2))
    if Q.get("hit"): h = low_hit(Q["hit"].get("root_hz", 73.42)); h = h * 10 ** ((V - Q["hit"]["under_voice_db"] - lufs(np.concatenate([h, np.zeros((SR, 2))]))) / 20); i = int(Q["hit"]["at"] * SR); hit[i:i + len(h)] = h[:N - i]
    C = lambda p: np.convolve(p, np.ones(20), "valid"); PV = fpow(voice, nf); LV = DB(PV); total = np.zeros(nf); worst = []           # 4. the floor, on the frames with a voice only: sliding seconds with 0.4 s over -34 dB,
    def gaps(lim, least):                                                                                          #    and the film's whole seconds with 0.3 s over -38 (mix_bed.py's own reading)
        o = on & (LV > lim); n = C(o.astype(float)); return np.where(n >= least, DB(C(PV * o) / np.maximum(n, 1)) - DB(C(fpow(mus + hit, nf) * o) / np.maximum(n, 1)), 99.0)
    for _ in range(6):
        g2 = gaps(-38, 6); g2[np.arange(len(g2)) % 20 != 0] = 99; gap = np.minimum(gaps(-34, 8), g2); need = np.minimum(0, gap - (Q["floor_db"] + .5)); worst.append(round(float(gap.min()), 1))
        if need.min() > -.05: break
        cut = np.zeros(nf)
        for k in np.flatnonzero(need < 0): j = k + np.flatnonzero(on[k:k + 20]); cut[j] = np.minimum(cut[j], need[k])
        cut = uniform_filter1d(minimum_filter1d(cut, 13), 13); total += cut; mus *= (10 ** (ramp(cut) / 20))[:, None]
    g = gaps(-38, 6)[::20]; g = g[g < 99]; print(f"floor: worst second per pass {worst}; {len(g)} seconds with a voice, the music at least {g.min():.1f} dB under it, median {np.median(g):.1f}; lowered over 3 dB in {int(np.sum(np.diff((total < -3).astype(int)) == 1))} places, deepest {total.min():.1f}")
    y = B + mus + hit; G = -16.0 - lufs(y); y *= 10 ** (G / 20); w = LAYERS + "_music_mix.wav"; sf.write(w, y.astype(np.float32), SR, subtype="FLOAT"); print(f"voice {V:.1f} LUFS, the music's base {base:.1f}, one gain {G:+.2f} dB, highest sample {np.abs(y).max():.2f}")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", LOCK, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "alimiter=limit=0.77:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "2", "-movflags", "+faststart", out], check=True)
    sf.write(LAYERS + "_music.flac", np.clip((mus + hit) * 10 ** (G / 20), -1, 1), SR, subtype="PCM_24"); c = np.cumsum(np.insert(np.sum(np.square(kw((mus + hit) * 10 ** (G / 20))), axis=1), 0, 0))
    for q in Q["cues"]: a, b = int(q["from"] * SR), min(N, int(q["to"] * SR)); print(f'{q["from"]:8.2f} -{q["to"]:8.2f}  music {-.691 + DB((c[b] - c[a]) / (b - a)):6.1f} LUFS, planned {V + G - Q["base_under_voice_db"] + q["db"]:6.1f}  {q["feel"][:60]}')
if __name__ == "__main__":
    if sys.argv[1:] == ["prep"]: prep()
    elif len(sys.argv) == 3 and sys.argv[1] == "mix": mix(sys.argv[2])
    else: sys.exit(__doc__)
