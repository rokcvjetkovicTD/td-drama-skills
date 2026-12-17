#!/usr/bin/env python3
"""Swap one speaker's old shot in a finished clip for a new one-shot patch (a new voice, a fixed line), keeping everything
else of the approved clip (C20_GIFTTAG_EN, the editor replaced James's voice after eight clips): the other shots, their voice and subtitles, the bed and the stings. Config tmp/swap.json per clip: {"old": [[first_frame, end_frame or null], ...] (the patched shot second), "pre", "post", "bed",
"stings", "under", "gap"}. The patch's voice in tmp/<id>p_close_m.wav must be silenced outside its words. Run from the ad folder after the patch
is finished (clips/<id>p.mp4 with its close voice and subtitles).  usage: swap_shot.py <clip_id> [--dry]
Old edit = the 'old' frame segments of clips/<id>.mp4 in order, the patched shot the second one. New edit = the same segments
with the speaker's replaced by the patch from <pre> s before his first word to <post> s after his last. The old bed is spliced
on the same map (the patched stretch start-anchored and end-anchored with a 0.3 s crossfade); stings are mapped too."""
import json, subprocess, sys, warnings, numpy as np, soundfile as sf
warnings.filterwarnings("ignore")
FPS = 24.0; S = "/home/user/td-drama-skills/.claude/skills/drama-lessons/scripts"
c = sys.argv[1]; cfg = json.load(open("tmp/swap.json"))[c]; pid = c + "p"
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
nO = int(round(dur(f"clips/{c}.mp4") * FPS)); nP = int(round(dur(f"clips/{pid}.mp4") * FPS))
old = [[a, (b if b is not None else nO)] for a, b in cfg["old"]]
# the patch's spoken words (cleaned voice)
# first and last spoken sound from the cleaned voice, silenced outside the words (a recogniser's first-word start is
# often a second early: C20_GIFTTAG_EN patches)
vy, vsr = sf.read(f"tmp/{pid}_close_m.wav"); vy = vy if vy.ndim == 1 else vy.mean(1); H = int(0.01 * vsr)
vdb = np.array([10 * np.log10(np.mean(vy[i:i + H] ** 2) + 1e-12) for i in range(0, len(vy) - H, H)])
on = np.where(vdb > vdb.max() - 30)[0]; w0, w1 = on[0] * 0.01, (on[-1] + 1) * 0.01
W = [(w0, w1, "voice")]
pa = max(0, int(round((w0 - cfg["pre"]) * FPS))); pb = min(nP, int(round((w1 + cfg["post"]) * FPS)))
new = [("o", a, b) for a, b in old]; new[1] = ("p", pa, pb)
def edges(sg):
    t = 0.0; out = []
    for s in sg: a, b = s[-2], s[-1]; out.append((t, t + (b - a) / FPS)); t += (b - a) / FPS
    return out
oe, ne = edges(old), edges(new)
def mapt(t):
    for i, ((a, b), (A, B)) in enumerate(zip(oe, ne)):
        if t < b or i == len(oe) - 1:
            if i != 1: return A + (t - a)
            return min(B, A + (t - a)) if (t - a) < 0.6 * (b - a) else max(A, B - (b - t))
# picture and sound
def lvl(y):   # the level of the words only: 50 ms frames within 20 dB of the loudest
    f = np.array([np.mean(y[i:i + 2205] ** 2) for i in range(0, len(y) - 2205, 2205)]) + 1e-12; d = 10 * np.log10(f)
    return 10 * np.log10(np.mean(f[d > d.max() - 20]))
def wav(f, a, b):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f, "-vn", "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32)
gain = float(np.clip(lvl(wav(f"clips/{c}.mp4", old[1][0] / FPS, old[1][1] / FPS)) - lvl(wav(f"clips/{pid}.mp4", pa / FPS, pb / FPS)), -6, 6))
fc = []
for i, (src, a, b) in enumerate(new):
    k = 0 if src == "o" else 1; vol = f",volume={gain:.2f}dB" if src == "p" else ""
    fc.append(f"[{k}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];[{k}:a]atrim={a/FPS:.4f}:{b/FPS:.4f},asetpts=PTS-STARTPTS{vol}[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(new))) + f"concat=n={len(new)}:v=1:a=1[v][a]")
print(f"{c}: patch words {w0:.2f}-{w1:.2f} s ({' '.join(x[2] for x in W)}); patch frames {pa}-{pb}; James gain {gain:+.1f} dB; old James {oe[1][1]-oe[1][0]:.2f} s, new {ne[1][1]-ne[1][0]:.2f} s")
if "--dry" in sys.argv: sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"clips/{c}.mp4", "-i", f"clips/{pid}.mp4", "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-bf", "0", "-c:a", "aac", "-b:a", "256k", f"tmp/{c}_edit_v2.mp4"], check=True)
# the bed, spliced on the same map
bed, sr = sf.read(cfg["bed"]); bed = bed if bed.ndim == 1 else bed.mean(1); X = int(0.3 * sr); parts = []
for i, ((a, b), (A, B)) in enumerate(zip(oe, ne)):
    if i != 1: parts.append(bed[int(a * sr):int(b * sr)]); continue
    L = int((B - A) * sr); h = L // 2 + X // 2
    p1 = bed[int(a * sr):int(a * sr) + h]; p2 = bed[max(0, int(b * sr) - (L - h + X)):int(b * sr)]
    p1 = np.pad(p1, (0, max(0, h - len(p1)))); p2 = np.pad(p2, (L - h + X - len(p2), 0)) if len(p2) < L - h + X else p2
    r = np.linspace(0, 1, X); parts.append(np.concatenate([p1[:-X], p1[-X:] * (1 - r) + p2[:X] * r, p2[X:]]))
nb = np.concatenate(parts); sf.write(f"music/{c}_bed_v2.wav", nb.astype(np.float32), sr)
st = []
for s in cfg["stings"]:
    f, rest = s.split("@"); t, g = rest.split(":")[:2]; st.append(f"{f}@{mapt(float(t)):.3f}:{g}")
out = f"out/C20_GIFTTAG_EN_{c}.mp4"
r = subprocess.run(["python3", f"{S}/mix_bed.py", f"tmp/{c}_edit_v2.mp4", f"music/{c}_bed_v2.wav", out, "--under", str(cfg["under"]), "--gap", str(cfg["gap"])] + [f"sting={x}" for x in st], capture_output=True, text=True).stdout
u = [float(l.split("->")[1].split()[0]) for l in r.splitlines() if "->" in l]
e = subprocess.run(["ffmpeg", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
import re
print(f"  {out}: {dur(out):.2f} s | {re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]} LUFS, peak {re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]} | music at least {min(u):.1f} dB under the voice | stings {st}")
json.dump({"old_edges": oe, "new_edges": ne, "new": new, "gain": gain, "stings": st}, open(f"tmp/{c}_swap_map.json", "w"))
