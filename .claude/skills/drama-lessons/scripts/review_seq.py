#!/usr/bin/env python3
"""A review sequence of finished clips in exact sync, with each clip's own sound and one continuous room bed.

    python3 review_seq.py <out.mp4> <clip_id> <clip_id> ... [--bed <file>] [--own-db 2]      (run from the ad folder)

Why (C20_NEIGHBOUR_EN L03, editor 2026-12-22: 'zamujajo usta za glasom'): review copies carry an AAC sound that is 66 to
104 ms shorter than their picture; joined with ffmpeg's concat, every later clip's voice ran 30 to 70 ms ahead of the
mouths. Here every clip's sound is cut to exactly its picture's length (frames / 24 s) before the join, and the script
checks each clip's voice against its picture in the result (it prints +0 ms when the join is right).

Voice: clips/<id>.mp4 (the finished voice). Own sound: the Demucs no_vocals stem of the clip, tmp/stems/htdemucs/<id>_src
(own_sound.py's, made from the current raw) or else tmp/demucs_<id>/htdemucs/<id>_src, high-passed at 60 Hz, +2 dB.
Bed: --bed, or plan.json "sound" bed of the first clip's location, looped under the whole sequence at its own level
(tools.md, Room tone and footsteps). The picture is clips/<id>.mp4, joined frame-exact at 24 fps."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt

args = [a for a in sys.argv[1:]]
def opt(name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default
bed_path = opt("--bed"); own_db = float(opt("--own-db", 2))
if len(args) < 2:
    sys.exit(__doc__)
out, clips = args[0], args[1:]
SR = 48000

def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).astype(np.float64)

def frames(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                               "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(","))

def stem(c):
    for p in (f"tmp/stems/htdemucs/{c}_src/no_vocals.wav", f"tmp/demucs_{c}/htdemucs/{c}_src/no_vocals.wav"):
        if os.path.exists(p):
            return p
    return None

if bed_path is None:
    plan = json.load(open("plan.json"))
    loc = next((c.get("loc") for c in plan.get("clips", []) if c.get("id") == clips[0]), None)
    bed_path = (plan.get("sound", {}).get(loc) or {}).get("bed") if loc else None
hp = butter(4, 60, "highpass", fs=SR, output="sos")
parts, starts, t = [], [], 0
for c in clips:
    nf = frames(f"clips/{c}.mp4"); L = int(round(nf / 24 * SR))
    v = load(f"clips/{c}.mp4"); v = np.pad(v, (0, max(0, L - len(v))))[:L]
    sp = stem(c)
    if sp:
        o = sosfilt(hp, load(sp)) * 10 ** (own_db / 20); o = np.pad(o, (0, max(0, L - len(o))))[:L]; v = v + o
    parts.append(v); starts.append(t); t += L
    print(f"{c}: {nf} frames = {L / SR:.3f} s; own sound: {sp or 'none (no stem: run own_sound.py first)'}")
mix = np.concatenate(parts)
if bed_path and os.path.exists(bed_path):
    bed = load(bed_path); bed = np.tile(bed, int(np.ceil(len(mix) / len(bed))) + 1)[:len(mix)]
    f = int(0.5 * SR); bed[:f] *= np.linspace(0, 1, f); bed[-f:] *= np.linspace(1, 0, f); mix = mix + bed
    print(f"bed: {bed_path}")
else:
    print("bed: none")
pk = np.abs(mix).max()
if pk > 0.89:
    mix *= 0.89 / pk
inputs = sum((["-i", f"clips/{c}.mp4"] for c in clips), [])
fc = "".join(f"[{k}:v]setpts=PTS-STARTPTS[v{k}];" for k in range(len(clips))) + "".join(f"[v{k}]" for k in range(len(clips))) \
     + f"concat=n={len(clips)}:v=1:a=0,fps=24,format=yuv420p[v]"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex", fc,
                "-map", "[v]", "-map", f"{len(clips)}:a", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), out],
               input=mix.tobytes(), check=True)
s = load(out)
def env(x, w=240):
    n = len(x) // w; return np.log(np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-4)
for c, st in zip(clips, starts):
    ref = env(load(f"clips/{c}.mp4")[:12 * SR]); a0 = max(st - SR // 2, 0); a = env(s[a0:st + 13 * SR]); base = (st - a0) // 240
    best = max(range(len(a) - len(ref)), key=lambda k: np.dot(a[k:k + len(ref)] - a[k:k + len(ref)].mean(), ref - ref.mean()))
    print(f"{c}: its voice starts {5 * (best - base):+d} ms against its picture in {os.path.basename(out)}")
w = 2400; n = len(s) // w; d = 10 * np.log10((s[:n * w].reshape(n, w) ** 2).mean(1) + 1e-20)
print(f"{out}: {len(s) / SR:.2f} s, dead air {100 * np.mean(d < -60):.0f} %, peak {20 * np.log10(np.abs(s).max()):.1f} dBFS")
