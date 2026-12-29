#!/usr/bin/env python3
"""Is package.json true? Nothing named that is not packed and nothing packed that is not named; every generated clip byte for byte the raw file; and for every shot the packed clip's frame
in the middle of in..out against the finished film's frame at the same moment (a crop is searched for in the clip's frame; the part of the picture with captions is left out)."""
import json, zipfile, subprocess, numpy as np, cv2, os, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
Z = "final/package.zip"; z = zipfile.ZipFile(Z); q = json.loads(z.read("package.json")); names = set(z.namelist()); print("bad file in the zip:", z.testzip())
A = q["parts"]["I1"] + q["parts"]["body"]
used = {f"clips/{s['clip']}" for s in A} | {f"clips/{s['clip']}" for s in q["clip_sound"]} | {f"overlays/{s['file']}" for s in q["overlays"]} | {f"sfx/{s['file']}" for s in q["sfx"]} | {f"music/{s['file']}" for s in q["music"]}
print("named but not packed:", sorted(used - names), "| packed but not named:", sorted(n for n in names - used if not n.endswith("/") and n != "package.json"))
sys.path.insert(0, "tmp/final"); from shotlist import J
h = lambda b: hashlib.md5(b).hexdigest(); print("not byte for byte the raw file:", [n for n in names if n.startswith("clips/") and n[6:-4] in J and h(z.read(n)) != h(open("raw/" + n[6:], "rb").read())])
def g(f, t):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", f"{max(0, t - .001):.4f}", "-i", f, "-frames:v", "1", "-vf", "scale=480:854,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(854, 480).astype(np.float32)
def one(i):
    s = A[i]; n = round((s["out"] - s["in"]) * 24); k = n // 2; a, b = g(f"tmp/pack/clips/{s['clip']}", round(s["in"] * 24 + k) / 24), g("tmp/final/film.mp4", round(s["from"] * 24 + k) / 24); b = b[40:600]; best = -1
    for zm in ([1.0] if "cropped" not in s["motion"] else np.arange(1.08, 1.62, .01)):
        t = cv2.resize(b, None, fx=.5 / zm, fy=.5 / zm, interpolation=cv2.INTER_AREA); best = max(best, float(cv2.matchTemplate(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), t, cv2.TM_CCOEFF_NORMED).max()))
    return i, best, abs((s["out"] - s["in"]) - (s["to"] - s["from"]))
with ThreadPoolExecutor(3) as p: R = list(p.map(one, range(len(A))))
print(len(R), "shots; lowest likeness", sorted((round(v, 3), i, A[i]["clip"], round(A[i]["from"], 2)) for i, v, _ in R)[:12], "; longest length error", round(max(d for *_, d in R), 4), "s")
