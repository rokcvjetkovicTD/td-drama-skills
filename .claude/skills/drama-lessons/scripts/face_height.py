"""How high the faces sit in a clip or a still, in percent of the frame height from the top: forehead, eyes, chin of every face, every few frames. It gives the number crop_check.py's
pictures only show: compare it with the height the Blender view planned (blocking/<loc>_cameras.json "faces") and with the crop lines.
    python3 face_height.py <video or picture> [every n frames, default 12] [from frame] [to frame]
1:1 keeps 21.9 to 78.1 percent of the height, 4:5 14.8 to 85.2: a speaker's eyes above 22 are cut in a square (R25). C20_NEIGHBOUR_EN S32e, 2026-12-24: planned 35, made 21 to 26.5.
WARN side: the side of the frame cuts the largest face (its outline, not the hair) by 8 percent or more in three looks one after the other (half a second apart by default); scene_check.py clip runs this on every clip. C20_NEIGHBOUR_EN
S37, 2026-12-28: planned at 78 percent of the width, 13 to 34 percent of the face outside; every other single of that scene 0. A person who walks in or out of the frame is no fault."""
import os, sys
V = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
step, A, B = (int(sys.argv[k]) if len(sys.argv) > k else d for k, d in ((2, 12), (3, 0), (4, 10 ** 9)))
sys.argv = ["x", "y"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
import cv2, numpy as np, mediapipe as mp
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
L = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=5, min_face_detection_confidence=0.35))
OVAL = (10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109); SIDE = []
still = V.lower().endswith((".jpg", ".jpeg", ".png")); cap = None if still else cv2.VideoCapture(V); fps = 24 if still else (cap.get(cv2.CAP_PROP_FPS) or 24); i, E = 0, []
while True:
    ok, x = (i == 0, cv2.imread(V)) if still else cap.read()
    if not ok or i >= B: break
    if i >= A and (i - A) % step == 0:
        r = L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)))); out = []
        if r.face_landmarks:                          # the largest face: how much of its outline lies beyond a side of the frame
            f = max(r.face_landmarks, key=lambda f: f[152].y - f[10].y); a, b = min(f[k].x for k in OVAL), max(f[k].x for k in OVAL); SIDE.append((i, 100 * max(0, -a, b - 1) / (b - a), "left" if -a > b - 1 else "right"))
        else: SIDE.append((i, 0, ""))
        for f in r.face_landmarks:
            e = 100 * float(np.mean([f[k].y for k in (159, 386, 145, 374)])); E.append(e)
            out.append(f"x {100 * float(np.mean([p.x for p in f])):.0f}: forehead {100 * f[10].y:.1f} eyes {e:.1f} chin {100 * f[152].y:.1f}")
        print(f"frame {i} ({i / fps:.2f} s): " + (" | ".join(out) or "no face"))
    i += 1
print(f"eyes {min(E):.1f} to {max(E):.1f}, median {float(np.median(E)):.1f} percent from the top (1:1 starts at 21.9, 4:5 at 14.8)" if E else "WARN face_height: no face found")
q = []
for x in SIDE + [(None, 0, "")]:
    if x[1] >= 8 and (not q or q[-1][2] == x[2]): q.append(x); continue
    if len(q) >= (1 if still else 3): print(f"WARN side  {q[0][0] / fps:.1f}-{q[-1][0] / fps:.1f} s: the {q[0][2]} side of the frame cuts {min(v[1] for v in q):.0f} to {max(v[1] for v in q):.0f} percent of the face: plan the head's middle at 35 to 65 percent of the width (head_plan.py)")
    q = [x] if x[1] >= 8 else []
