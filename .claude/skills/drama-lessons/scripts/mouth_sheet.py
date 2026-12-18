#!/usr/bin/env python3
"""Mouth crops every 0.2 s with the voice level printed under each: a quick look at lip-sync.
usage: mouth_sheet.py <clip.mp4> <voice.wav> <t0> <t1> <out.jpg> [step_s, default 0.2]
For a lip-sync doubt use step 0.083 (every second frame): does the mouth open on each word onset and close in each pause?"""
import sys, subprocess, numpy as np, cv2, mediapipe as mp, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2))
vid, voice, t0, t1, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',voice,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
cap = cv2.VideoCapture(vid); tiles = []
step = float(sys.argv[6]) if len(sys.argv) > 6 else 0.2
for t in np.arange(t0, t1, step):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    if not ok: break
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))); h, w = f.shape[:2]
    if r.face_landmarks:
        face = max(r.face_landmarks, key=lambda fc: max(p.y for p in fc) - min(p.y for p in fc))
        cx, cy = int(face[13].x * w), int((face[13].y + face[14].y) / 2 * h); s = int((max(p.x for p in face) - min(p.x for p in face)) * w * 0.45)
        crop = f[max(0, cy - s):cy + s, max(0, cx - s):cx + s]
    else: crop = np.zeros((60, 60, 3), np.uint8)
    crop = cv2.resize(crop, (110, 110)); seg = a[int(t * 16000):int((t + 0.2) * 16000)]
    db = 10 * np.log10(np.mean(seg ** 2) + 1e-12) if len(seg) else -99
    bar = np.full((22, 110, 3), 255, np.uint8); cv2.putText(bar, f"{t:.1f} {'VOICE' if db > -35 else '-'}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 200) if db > -35 else (90, 90, 90), 1)
    tiles.append(np.vstack([crop, bar]))
rows = [np.hstack(tiles[i:i + 12] + [np.full_like(tiles[0], 255)] * (12 - len(tiles[i:i + 12]))) for i in range(0, len(tiles), 12)]
cv2.imwrite(out, np.vstack(rows))
