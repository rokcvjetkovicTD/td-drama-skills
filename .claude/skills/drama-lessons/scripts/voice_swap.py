#!/usr/bin/env python3
"""Another voice chain on clips that are finished already: what changes, then the new voice into the clip, its picture untouched.

The restored voice (voice_restore.py) holds only the person. In C20_NEIGHBOUR_EN (29 clips, 2026-12-28) that took 3 s of street noise at
the level of speech out of S05, and with it the buzz of the phone that S27's "Sorry. Hello?" answers: no check of words, pitch or lips
sees that, a comparison with the voice the editor has heard does.

    python3 voice_swap.py <clip> ...           compares tmp/voice_new/<clip>.wav with the voice of the finished clip
    python3 voice_swap.py --lay <clip> ...     the same, then lays it into clips/<clip>.mp4 (and tmp/<clip>_close.wav); the clip the
                                               editor heard before stays in clips/voice_v1/<clip>.mp4
GONE a-b (x>y): a sound at x dB to the speech is at y now: noise, a breath the old compressor had lifted (fine), or a sound of the story:
look with speech_look.py and give it back with plan.json "voice_keep" (voice_restore.py). BACK: a sound the isolation had taken away."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
SR = 16000

def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
def env(x): e = 10 * np.log10(np.convolve(x ** 2, np.ones(320) / 320, "same")[80::160] + 1e-12); return e - np.percentile(e[e > np.percentile(e, 97) - 20], 60)
def spans(m, k):
    o, i = [], 0
    while i < len(m):
        j = i
        while j < len(m) and m[j]: j += 1
        if j - i >= k: o.append((i, j))
        i = max(j, i + 1)
    return o

def compare(c):
    old = f"clips/voice_v1/{c}.mp4" if os.path.exists(f"clips/voice_v1/{c}.mp4") else f"clips/{c}.mp4"; a, b = env(pcm(old)), env(pcm(f"tmp/voice_new/{c}.wav")); n = min(len(a), len(b)); a, b = a[:n], b[:n]; A, B = np.maximum(a, -40), np.maximum(b, -40)
    k = max(range(-8, 9), key=lambda s: float(np.corrcoef(A[10:n - 10], np.roll(B, -s)[10:n - 10])[0, 1])); say = lambda q: " ".join(f"{i / 100:.2f}-{j / 100:.2f} ({a[i:j].max():.0f}>{b[i:j].max():.0f})" for i, j in q)
    g, r = spans((a > -26) & (b < a - 14), 6), spans((b > -26) & (a < b - 14), 6)
    return f"{c}: {k * 10:+d} ms" + (f" | GONE {say(g)}" if g else "") + (f" | BACK {say(r)}" if r else "") + ("" if abs(k) < 3 else " | WARN the timing moved: check the lips")

def lay(c):
    os.makedirs("clips/voice_v1", exist_ok=True); k, v, q, w = f"clips/voice_v1/{c}.mp4", f"tmp/voice_new/{c}.wav", f"clips/{c}.new.mp4", f"tmp/{c}_close.wav"
    if not os.path.exists(k): shutil.copy(f"clips/{c}.mp4", k)
    if os.path.exists(w) and not os.path.exists(f"tmp/{c}_close_v1.wav"): shutil.copy(w, f"tmp/{c}_close_v1.wav")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", f"clips/{c}.mp4"], capture_output=True, text=True).stdout.strip().strip(","))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"clips/{c}.mp4", "-i", v, "-filter_complex", f"[1:a]apad,atrim=0:{d},afade=t=out:st={d - .3:.3f}:d=0.3,aformat=channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", q], check=True)
    p = [subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-map", "0:v", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True).stdout for f in (f"clips/{c}.mp4", q)]
    if p[0] != p[1]: os.remove(q); return f"FAIL {c}: the picture changed, clip left as it was"
    os.replace(q, f"clips/{c}.mp4"); shutil.copy(v, w); return c

if __name__ == "__main__":
    L = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not L: sys.exit(__doc__)
    miss = [c for c in L if not os.path.exists(f"tmp/voice_new/{c}.wav")]
    if miss: sys.exit("no tmp/voice_new/<clip>.wav for " + " ".join(miss) + ": run voice_restore.py first")
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(compare, L): print(r)
        if "--lay" in sys.argv: print("laid in, pictures unchanged:", " ".join(ex.map(lay, L)))
