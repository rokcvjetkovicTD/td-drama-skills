"""Lay the music under a whole locked cut so the voice always wins (R31, L323, L326; Command Center: music at least
15 dB under the voice, back up in the pauses). The whole-cut version of mix_bed.py: several tracks, each at its place
in the cut, and a different distance under the voice per scene.
usage (from the ad folder): mix_cut.py <base cut.mp4: voices, rooms and spot effects, no music> <out.mp4> <music_cues.json> [--key <voices only.mp4>]
--key: the same cut assembled without rooms and spots (edl with "spots": [] and silent rooms). The music then follows
the voices alone; without it a door, steps or rain count as voice and the music ducks under them.
music_cues.json:
 {"tracks":   [{"file": "music/T2.mp3", "start": 19.29, "in": 0.3, "out_at": 94.2, "out": 3.0}, ...],
  "sections": [{"from": 19.29, "to": 66.08, "under": 20, "gap": -4, "name": "landing"}, ...]}
 track: start = where it begins in the cut (s); in = fade-in (s); out_at = where its fade-out begins (s in the cut,
 default the track's end minus out); out = fade-out length (s). Tracks may overlap: that is the crossfade.
 section: under = dB the music stays below the voice while someone speaks; gap = gain (dB) on the music in the pauses
 and in silent stretches. Between sections the two values glide over 1.5 s. Outside every section there is no music.
Every track is first set to -18 LUFS with ONE gain (its quiet parts stay quiet). The voice is read from the base cut in
50 ms frames; the music follows it fast down (100 ms) and slowly up (600 ms). The sum is brought to -16 LUFS with one
gain and limited at -1.5 dB true peak. The picture is copied. Prints, per section, how far the music sits under the
voice where the voice sounds (median and the share of frames closer than 15 dB, measured on the body of the words: frames within
12 dB of the loud words of that section) and its level in the pauses. A gap above 0 lifts a quiet stretch of a track."""
import json, subprocess, sys
import numpy as np
from scipy.io import wavfile
SR = 48000
base, out, cues_path = sys.argv[1:4]
cues = json.load(open(cues_path))
def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, ch)
def lufs(x):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-f", "f64le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       input=x.tobytes(), capture_output=True).stderr.decode(errors="ignore")
    tail = r[r.rfind("Integrated loudness"):]
    return float(tail.split("I:")[1].split("LUFS")[0]), float(tail.split("Peak:")[1].split("dBFS")[0])
v = load(base); N = len(v); dur = N / SR
mus = np.zeros((N, 2))
for t in cues["tracks"]:
    x = load(t["file"]); I, _ = lufs(x); x *= 10 ** ((-18.0 - I) / 20)
    s = int(t["start"] * SR); fo = int(t.get("out", 3.0) * SR)
    e = int(t["out_at"] * SR) + fo if "out_at" in t else s + len(x)
    seg = x[:max(0, min(e, N) - s)].copy(); L = len(seg)
    k = min(int(t.get("in", 0.3) * SR), L); seg[:k] *= np.linspace(0, 1, k)[:, None]
    k = min(fo, L); seg[L - k:] *= np.linspace(1, 0, k)[:, None]
    mus[s:s + L] += seg
    print(f"  {t['file']}: {I:.1f} LUFS -> -18, in the cut {t['start']:.1f}-{(s + L) / SR:.1f} s")
H = int(0.05 * SR); nf = N // H
def fdb(x): return np.array([20 * np.log10(np.sqrt(np.mean(x[i * H:(i + 1) * H] ** 2)) + 1e-9) for i in range(nf)])
key = load(sys.argv[sys.argv.index("--key") + 1]) if "--key" in sys.argv else v      # the voices alone: effects must not push the music down
key = np.pad(key, ((0, max(0, N - len(key))), (0, 0)))[:N]
vdb, mdb = fdb(key.mean(axis=1)), fdb(mus.mean(axis=1))
tt = (np.arange(nf) + 0.5) * H / SR
under = np.full(nf, 20.0); gap = np.full(nf, -120.0)
for s in cues["sections"]:
    m = (tt >= s["from"]) & (tt < s["to"]); under[m] = s["under"]; gap[m] = s["gap"]
k = int(1.5 / 0.05)                                  # glide between sections over 1.5 s (in dB, never above either side by more than the average)
ker = np.ones(k) / k
gap_s = np.maximum(np.convolve(np.maximum(gap, -60), ker, mode="same"), -120); gap_s[gap <= -100] = np.minimum(gap_s[gap <= -100], -60)
under_s = np.convolve(under, ker, mode="same")
mdb_s = np.convolve(mdb, np.ones(10) / 10, mode="same")
vmax = np.array([vdb[max(0, i - 3):i + 6].max() for i in range(nf)])
g = np.where(vmax > -38, np.minimum(gap_s, (vmax - under_s) - mdb_s), gap_s)
for i in range(1, nf):
    c = 0.5 if g[i] < g[i - 1] else 0.08
    g[i] = g[i - 1] + c * (g[i] - g[i - 1])
gs = np.interp(np.arange(N), (np.arange(nf) + 0.5) * H, g)
bed = mus * (10 ** (gs / 20))[:, None]
mix = v + bed
I, pk = lufs(mix); mix *= 10 ** ((-16.0 - I) / 20)
wav = out + ".mix.wav"; wavfile.write(wav, SR, mix.astype(np.float32))
wavfile.write(out + ".bed.wav", SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", base, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "alimiter=limit=0.84:attack=5:release=80:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", out], check=True)
bdb = fdb(bed.mean(axis=1))
print(f"{out}: {dur:.1f} s, mix {I:.1f} LUFS -> -16, peak before the limiter {pk + (-16.0 - I):.1f} dBFS")
for s in cues["sections"]:
    m = (tt >= s["from"]) & (tt < s["to"]); qu = m & (vdb <= -45)
    sp = m & (vdb > -38); sp = sp & (vdb > (np.percentile(vdb[sp], 90) - 12 if sp.sum() > 20 else -38))   # the body of the words, not their quiet edges
    d = vdb[sp] - bdb[sp]
    a = f"music {np.median(d):5.1f} dB under the voice (closer than 15 dB in {100 * np.mean(d < 15):3.0f}% of frames)" if sp.sum() > 20 else "no voice"
    b = f"{np.median(bdb[qu]):6.1f} dB in the pauses" if qu.sum() > 10 else ""
    print(f"  {s['from']:6.1f}-{s['to']:6.1f}  {s.get('name', ''):12s} {a}  {b}")
