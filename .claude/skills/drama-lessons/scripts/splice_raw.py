#!/usr/bin/env python3
"""Lay a patch shot's PICTURE over frames [f0, f1) of a raw HappyWan clip, aligned to the clip's own speech; the raw
sound stays untouched, so finish_wan.sh on the result reuses the cached voice isolation.

    python3 splice_raw.py <raw.mp4> <patch.mp4> <f0> <f1> <out.mp4> --speech <a> <b>

f0, f1: the old shot's own frames in the raw at 24 fps (end exclusive; scene_check.shots() or a frame sheet gives them).
--speech a b: clip seconds of the line spoken inside the span; its 20 ms energy envelope is cross-correlated with the
patch's sound to find where the patch speaks it (HappyWan speaks later than its Audio 1, about 0.9 s in the S01 patch).
An r near 0.9 with the next best far below is a clean match. When the patch starts too late for f0, the cut moves later
(the shot before runs longer); a patch too short at the end stops the run. Then finish_wan.sh <clip> <out.mp4> <first>
<last> full, the review copy and scene_check.py seq.

Why (C20_NEIGHBOUR_EN S01, 2026-12-21): splice_patch.py works on the Seedance TV file; a HappyWan clip is finished
from its raw. Whisper's word starts put the patch's line 0.3 s early and made it look 30 percent slower than the clip;
the envelope match and a DTW of the two lines both showed the same pace and one constant offset. lip_offset.py cannot
judge a medium wide shot (r under 0.4 even on approved clips): trust the speech match and look at the last words.
"""
import subprocess, sys
import numpy as np

raw, patch, f0, f1, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
a, b = (float(x) for x in sys.argv[sys.argv.index("--speech") + 1:][:2])
FPS = 24


def env(path, ss=0.0, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)
    e = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, mode="same"))
    return np.log10(e + 1e-4)


def nframes(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return int(r.strip().strip(","))


ref = env(raw, a, b - a); ref -= ref.mean()
pat = env(patch)
best, lag, scores = -1e9, 0, []
for k in range(0, len(pat) - len(ref), 8):
    w = pat[k:k + len(ref)] - pat[k:k + len(ref)].mean()
    c = float(np.dot(ref, w) / (np.linalg.norm(ref) * np.linalg.norm(w) + 1e-9))
    scores.append(c)
    if c > best:
        best, lag = c, k
p_a = lag / 8000.0                       # patch time where the clip's second a is spoken
pstart = p_a - (a - f0 / FPS)            # patch time of frame f0
pf0 = round(pstart * FPS); n = f1 - f0
print(f"line {a:.2f}-{b:.2f} s of the clip is spoken at {p_a:.2f} s of the patch (r {best:.2f}; next best "
      f"{sorted(scores)[-int(len(scores) * 0.05) - 1]:.2f}); frame {f0} = patch frame {pf0}")
if pf0 < 0:
    print(f"the patch starts {-pf0} frames late for frame {f0}: the cut moves to frame {f0 - pf0} (the shot before runs longer)")
    f0, n, pf0 = f0 - pf0, f1 - (f0 - pf0), 0
pn = nframes(patch)
if pf0 + n > pn:
    sys.exit(f"the patch has {pn} frames, the span needs patch frames {pf0}-{pf0 + n}: too short at the end")
fc = (f"[0:v]trim=end_frame={f0},setpts=PTS-STARTPTS,setsar=1[x];"
      f"[1:v]fps={FPS},scale=480:854:flags=lanczos,trim=start_frame={pf0}:end_frame={pf0 + n},setpts=PTS-STARTPTS,setsar=1[y];"
      f"[0:v]trim=start_frame={f1},setpts=PTS-STARTPTS,setsar=1[z];[x][y][z]concat=n=3:v=1:a=0[v]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-i", patch, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", out], check=True)
print(f"{out}: frames 0-{f0 - 1} raw, {f0}-{f1 - 1} patch frames {pf0}-{pf0 + n - 1}, {f1}- raw; sound copied from {raw}; "
      f"{nframes(out)} frames (raw {nframes(raw)})")
