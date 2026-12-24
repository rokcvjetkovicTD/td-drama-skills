#!/usr/bin/env python3
"""Is she the same woman as an hour before? One person's face from several clips at the same face size, neck and shoulders in the crop,
with the skin tone and the light measured (L589). Set a pilot beside frames of the approved scene the story comes from.
usage, from the ad folder: face_compare.py <out.jpg> "label|clip or picture|second" ["label|...|..." ...]
Prints per frame: the face's height in the frame, the skin's L, a, b (compare with the approved frames: within 3), the bright cheek against the
dark one (1.3 to 1.5 is soft 2:1 light; 2.0 is the 3:1 light that makes a neck look fuller, L590), the light under the chin, jaw width / face height."""
import os, sys, numpy as np, cv2, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
import mediapipe as mp
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2, min_face_detection_confidence=0.3))
def fr(f, t):
    if f.endswith((".png", ".jpg")): return cv2.imread(f)
    c = cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); return c.read()[1]
out = []
for a in sys.argv[2:]:
    n, f, t = a.split("|"); i = fr(f, float(t)); h, w = i.shape[:2]
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(i, cv2.COLOR_BGR2RGB))).face_landmarks
    if not r: print(n, t, "no face"); continue
    L = max(r, key=lambda q: max(p.y for p in q) - min(p.y for p in q)); P = np.array([(p.x * w, p.y * h) for p in L]); e = P[[10, 152]]; fh = np.linalg.norm(e[0] - e[1]); s = 190 / fh; c = e.mean(0)
    M = np.float32([[s, 0, 180 - c[0] * s], [0, s, 165 - c[1] * s]]); o = cv2.warpAffine(i, M, (360, 430), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderValue=(30, 30, 30))
    lab = cv2.cvtColor(i, cv2.COLOR_BGR2LAB).astype(float)
    def patch(k, rad=.05):
        x, y = P[k]; q = max(2, int(rad * fh)); return lab[max(0, int(y - q)):int(y + q), max(0, int(x - q)):int(x + q)].reshape(-1, 3).mean(0)
    l, rr, fo, ch = patch(50), patch(280), patch(151), patch(199); m = (l + rr + fo) / 3; jaw = np.linalg.norm(P[172] - P[397]) / fh
    print(f"{n:14s} {t:>5s}  face {fh / h:.2f} of the height | skin L {m[0] / 2.55:.0f} a {m[1] - 128:+.0f} b {m[2] - 128:+.0f} | bright:dark cheek {max(l[0], rr[0]) / max(1, min(l[0], rr[0])):.2f} | under the chin L {ch[0] / 2.55:.0f} | jaw width / face height {jaw:.2f}")
    cv2.rectangle(o, (0, 0), (359, 30), (20, 20, 20), -1); cv2.putText(o, n, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .65, (60, 205, 255), 2); out.append(o)
k = 5 if len(out) > 6 else len(out); rows = [np.hstack(out[q:q + k] + [np.full((430, 360, 3), 20, np.uint8)] * (k - len(out[q:q + k]))) for q in range(0, len(out), k)]; cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
