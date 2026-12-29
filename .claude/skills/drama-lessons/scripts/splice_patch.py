"""Splice a regenerated patch shot over a span of a clip's _TV file, picture only, aligned to the clip's own speech.
usage: python3 tmp/splice_patch.py <clip> <patch.mp4> <span_start_frame> <span_end_frame> <patch_audio_offset_s>
  span frames: the old shot's own frames in tmp/<clip>_TV.mp4 at its fps (end exclusive)
  patch_audio_offset_s: where the TV time 0 sits in the patch's reference audio timeline (patch_t = tv_t - offset)
The patch's speech is cross-correlated with the TV audio to find the real shift Seedance made; the old picture is kept
outside the span, the TV sound stays everywhere. Writes tmp/<clip>_TV.mp4 (the old one kept as tmp/<clip>_TV_prepatch.mp4)."""
import json, os, shutil, subprocess, sys
from fractions import Fraction
import numpy as np

clip, patch, f0, f1, off = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
tv = f"tmp/{clip}_TV.mp4"
if not os.path.exists(f"tmp/{clip}_TV_prepatch.mp4"):
    shutil.copy(tv, f"tmp/{clip}_TV_prepatch.mp4")
src = f"tmp/{clip}_TV_prepatch.mp4"
fps = float(Fraction(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src],
                          capture_output=True, text=True).stdout.strip()))   # "30000/1001", read as a number, not run as code


def pcm(path, ss, t):
    a = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", path, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                       capture_output=True).stdout
    x = np.frombuffer(a, np.float32)
    env = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, mode="same"))       # 20 ms energy envelope
    return env - env.mean()


t0, t1 = f0 / fps, f1 / fps
ref = pcm(src, t0, t1 - t0)                                  # the speech under the span in the clip
pat = pcm(patch, 0, 30)
best, lag = -1e9, 0
for k in range(0, len(pat) - len(ref)):
    c = float(np.dot(ref, pat[k:k + len(ref)]))
    if c > best:
        best, lag = c, k
pstart = lag / 8000.0                                        # patch time that matches tv time t0
print(f"span {t0:.3f}-{t1:.3f} s; nominal patch start {t0 - off:.3f} s, measured {pstart:.3f} s (shift {pstart - (t0 - off):+.3f} s)")
pf0 = round(pstart * fps); n = f1 - f0
fc = (f"[0:v]fps={fps},trim=end_frame={f0},setpts=PTS-STARTPTS,setsar=1[a];"
      f"[1:v]fps={fps},scale=480:854,trim=start_frame={pf0}:end_frame={pf0 + n},setpts=PTS-STARTPTS,setsar=1[b];"
      f"[0:v]fps={fps},trim=start_frame={f1},setpts=PTS-STARTPTS,setsar=1[c];[a][b][c]concat=n=3:v=1:a=0[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", patch, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                "-c:v", "libx264", "-crf", "16", "-c:a", "copy", tv], check=True)
d0 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
d1 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tv], capture_output=True, text=True).stdout)
print(f"{tv}: {d1:.3f} s (before {d0:.3f} s), patch frames {pf0}-{pf0 + n} over clip frames {f0}-{f1}")
