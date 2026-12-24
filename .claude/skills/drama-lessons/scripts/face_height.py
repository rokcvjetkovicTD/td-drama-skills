"""How high the faces sit in a clip or a still, in percent of the frame height from the top: forehead, eyes, chin of every face, every few frames. It gives the number crop_check.py's
pictures only show: compare it with the height the Blender view planned (blocking/<loc>_cameras.json "faces") and with the crop lines.
    python3 face_height.py <video or picture> [every n frames, default 12] [from frame] [to frame]
1:1 keeps 21.9 to 78.1 percent of the height, 4:5 14.8 to 85.2: a speaker's eyes above 22 are cut in a square (R25). C20_NEIGHBOUR_EN S32e, 2026-12-24: planned 35, made 21 to 26.5."""
import os, sys
V = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
step, A, B = (int(sys.argv[k]) if len(sys.argv) > k else d for k, d in ((2, 12), (3, 0), (4, 10 ** 9)))
sys.argv = ["x", "y"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
import cv2, numpy as np, mediapipe as mp
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
L = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=5, min_face_detection_confidence=0.35))
still = V.lower().endswith((".jpg", ".jpeg", ".png")); cap = None if still else cv2.VideoCapture(V); fps = 24 if still else (cap.get(cv2.CAP_PROP_FPS) or 24); i, E = 0, []
while True:
    ok, x = (i == 0, cv2.imread(V)) if still else cap.read()
    if not ok or i >= B: break
    if i >= A and (i - A) % step == 0:
        r = L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)))); out = []
        for f in r.face_landmarks:
            e = 100 * float(np.mean([f[k].y for k in (159, 386, 145, 374)])); E.append(e)
            out.append(f"x {100 * float(np.mean([p.x for p in f])):.0f}: forehead {100 * f[10].y:.1f} eyes {e:.1f} chin {100 * f[152].y:.1f}")
        print(f"frame {i} ({i / fps:.2f} s): " + (" | ".join(out) or "no face"))
    i += 1
print(f"eyes {min(E):.1f} to {max(E):.1f}, median {float(np.median(E)):.1f} percent from the top (1:1 starts at 21.9, 4:5 at 14.8)" if E else "WARN face_height: no face found")
