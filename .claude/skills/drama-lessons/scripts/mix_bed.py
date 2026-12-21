"""Mix music and stings under a finished clip so the voice always wins (C20_NAN_EN, L323).
usage: mix_bed.py <clip.mp4> <music.mp3> <out.mp4> [--under 21] [--gap -4] [--local 19] sting=<file>@<start_s>:<gain_dB>[:<fade_out_at_s>] ...
--local (default 19, 0 = off): also hold the music this many dB under the voice's own level over 200 ms, so a quiet or whispered word next to
loud ones is not covered (C20_LEITER_DE v21: --under 24 --local 19 gave a median 23.5 dB under, a whisper 18 dB).
The music is held <under> dB below the voice wherever the voice sounds (50 ms frames, smoothed), and at <gap> dB of its
own level in the gaps; stings are laid at their times. Then one fixed gain to -16 LUFS (measured, never dynamic loudnorm) and a limiter that keeps the encoded peak under -1.5 dB. Prints the bed
against the voice per second where the voice sounds."""
import sys, subprocess, numpy as np
from scipy.io import wavfile
SR = 44100
def load(p):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
clip, music, out = sys.argv[1:4]; under, gap, local, stings = 21.0, -4.0, 19.0, []   # process.md 7 (Levels), L326; --local 0 turns it off
a = sys.argv[4:]
while a:
    x = a.pop(0)
    if x == "--under": under = float(a.pop(0))
    elif x == "--gap": gap = float(a.pop(0))
    elif x == "--local": local = float(a.pop(0)) or None
    elif x.startswith("sting="): stings.append(x[6:])
v = load(clip); m = load(music); n = len(v); m = np.pad(m, (0, max(0, n - len(m))))[:n]
H = int(0.05 * SR); nf = n // H
def fdb(x): return np.array([20 * np.log10(np.sqrt(np.mean(x[i * H:(i + 1) * H] ** 2)) + 1e-9) for i in range(nf)])
vdb, mdb = fdb(v), fdb(m)
k = 10; mdb_s = np.convolve(mdb, np.ones(k) / k, mode="same")                    # music level over 0.5 s
vmax = np.array([vdb[max(0, i - 3):i + 6].max() for i in range(nf)])              # the voice a little ahead and behind
tgt = vmax - under
if local is not None:                                                            # quiet words too (--local)
    vloc = 10 * np.log10(np.convolve(10 ** (vdb / 10), np.ones(4) / 4, mode="same") + 1e-12)
    tgt = np.minimum(tgt, np.where(vloc > -45, vloc - local, tgt))
g = np.where(vmax > -38, np.minimum(gap, tgt - mdb_s), gap)
for i in range(1, nf):                                                            # fast down (100 ms), slow up (600 ms)
    c = 0.5 if g[i] < g[i - 1] else 0.08
    g[i] = g[i - 1] + c * (g[i] - g[i - 1])
gs = np.interp(np.arange(n), (np.arange(nf) + 0.5) * H, g)
bed = m * 10 ** (gs / 20)
for s in stings:
    f, rest = s.split("@"); parts = rest.split(":"); t0 = float(parts[0]); gd = float(parts[1]); x = load(f) * 10 ** (gd / 20)
    if len(parts) > 2:
        fo = int((float(parts[2]) - t0) * SR); L = int(0.4 * SR)
        if 0 < fo < len(x): x[fo:fo + L] *= np.linspace(1, 0, len(x[fo:fo + L])); x[fo + L:] = 0
    i0 = int(t0 * SR); x = x[:max(0, n - i0)]; bed[i0:i0 + len(x)] += x
wavfile.write(out + ".bed.wav", SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
# One fixed gain for the whole clip, measured first: one-pass loudnorm is dynamic and lifts a stretch without voice
# (an opening, a silent reaction) up to the level of the lines (C20_GIFTTAG_EN S03a: a 3 s opening at -16 dB).
MIX = "[0:a][1:a]amix=inputs=2:normalize=0:duration=first"
import re
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", clip, "-i", out + ".bed.wav", "-filter_complex", MIX + ",ebur128[a]",
                    "-map", "[a]", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); gain = -16.0 - I
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", clip, "-i", out + ".bed.wav", "-filter_complex",
                MIX + f",volume={gain:.2f}dB,alimiter=limit=0.81:level=false[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", out], check=True)
print(f"  loudness: {I:.1f} LUFS before, fixed gain {gain:+.1f} dB (limiter at -1.8 dB, so the AAC peak stays under -1.5)")
bdb = fdb(bed)
for s in range(0, nf // 20):
    sl = slice(s * 20, (s + 1) * 20); sp = vdb[sl] > -38
    if sp.sum() >= 6: print(f"  {s:2d}-{s+1:2d} s  voice {vdb[sl][sp].mean():6.1f} dB  bed {bdb[sl][sp].mean():6.1f} dB  -> {vdb[sl][sp].mean() - bdb[sl][sp].mean():5.1f} dB under")
    else: print(f"  {s:2d}-{s+1:2d} s  (no voice)  bed {bdb[sl].mean():6.1f} dB")
print(out)
