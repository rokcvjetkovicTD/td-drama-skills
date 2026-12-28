#!/usr/bin/env python3
"""Audio 1 and the voice samples at the level the video model answers best to, before a HappyWan clip is priced.

    python3 guide_level.py <file.wav> [<file.wav> ...] [--lufs -16]          in place; the old file stays as <file>.before_level.wav

Why (C20_GIFTTAG_EN, 2026-12-24, L605): HappyWan copies the level of the guide (r = 0.92), and the clips with the quietest guides
(-22 LUFS) came back with the poorest voices (6.1 to 6.5 of 10; at -17 LUFS 6.8 to 7.8). One gain for the whole file, peaks held at
-1 dB, nothing else is changed: pauses, tempo and tone stay. A silent file (the Audio 1 of a silent clip) is left alone."""
import os, re, shutil, subprocess, sys

def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); return float(m[-1]) if m else -70.0

if __name__ == "__main__":
    a = sys.argv[1:]; aim = -16.0
    if "--lufs" in a: i = a.index("--lufs"); aim = float(a[i + 1]); del a[i:i + 2]
    if not a: sys.exit(__doc__)
    for f in a:
        v = lufs(f)
        if v < -60: print(f"{f}: silent, left alone"); continue
        if abs(v - aim) < .5: print(f"{f}: {v:.1f} LUFS, stays"); continue
        t = f + ".new.wav"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f, "-af", f"volume={aim - v:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=false", "-c:a", "pcm_s16le", t], check=True)
        if not os.path.exists(f + ".before_level.wav"): shutil.copy(f, f + ".before_level.wav")
        os.replace(t, f); print(f"{f}: {v:.1f} -> {lufs(f):.1f} LUFS")
