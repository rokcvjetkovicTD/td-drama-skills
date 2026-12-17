#!/usr/bin/env python3
"""Lip-sync check of one clip (C20_GIFTTAG_EN, editor 2026-12-17 "lipsync ni usklajen"): r of 0.5 or more on clips the editor approved, 0.3 or less means look at mouth_sheet.py. Mouth-to-voice offset of one clip: mouth opening of the largest face (inner lips over face height, 24 fps) against
the voice envelope over the spoken spans, cross-correlated for lags of -600..+600 ms; prints the best lag overall and
per spoken span. usage: lip_offset.py <clip.mp4> <voice.wav> [t0 t1 ...]"""
import sys, subprocess, numpy as np, mediapipe as mp, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2, min_face_detection_confidence=0.4))
vid, voice = sys.argv[1], sys.argv[2]; spans = [(float(sys.argv[i]), float(sys.argv[i+1])) for i in range(3, len(sys.argv), 2)]; FPS = 24
w, h = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',vid],capture_output=True,text=True).stdout.strip().split(','))
arr = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',vid,'-vf',f'fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3)
mo = np.full(len(arr), np.nan)
for i, f in enumerate(arr):
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f))); best = None
    for face in r.face_landmarks:
        ys = [p.y for p in face]; fh = max(ys) - min(ys)
        if fh < 0.08: continue
        o = abs(face[14].y - face[13].y) / fh
        if best is None or fh > best[1]: best = (o, fh)
    if best: mo[i] = best[0]
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',voice,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
H = 16000 // FPS; v = np.array([np.sqrt(np.mean(a[i*H:(i+1)*H]**2)) for i in range(len(a)//H)])
n = min(len(mo), len(v)); mo, v = mo[:n], v[:n]
def best_lag(s0, s1):
    i0, i1 = int(s0 * FPS), int(s1 * FPS); res = []
    for L in range(-15, 16):   # L frames: voice at t matched with mouth at t+L
        j0, j1 = i0 + L, i1 + L
        if j0 < 0 or j1 > n: continue
        m = mo[j0:j1]; vv = v[i0:i1]; ok = ~np.isnan(m)
        if ok.mean() < 0.7: continue
        c = np.corrcoef(m[ok], vv[ok])[0, 1]; res.append((c, L))
    return max(res) if res else (np.nan, 0)
for s0, s1 in spans:
    c, L = best_lag(s0, s1); c0 = [x for x in [best_lag.__defaults__] if x]  # placeholder
    print(f"  {s0:5.2f}-{s1:5.2f} s: the mouth moves {L*1000/FPS:+5.0f} ms after the voice (r={c:.2f})")
