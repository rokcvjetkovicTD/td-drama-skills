#!/usr/bin/env python3
"""Is the after still her? The proportions of a face that weight, make-up and hair do not move, each picture against the first.

    python3 same_face.py <first picture, e.g. the before portrait> <picture> [<picture> ...]
    a picture may carry a crop in pixels: sheets/Sarah_after.png@0,835,238,1280

Why: R6 asks for an after that is a 10 out of 10 and clearly the same person, and the eye of whoever made the sheet is
the worst judge of the second half. On C20_DANCE_EN (2026-12-28) the new after sheet, far prettier than the old one,
measured 2.5 to 3.2 percent from the before on its neutral front portrait (the crop moves it by half a percent), the
plain old after 1.2, and the ad's three other women 7.1 to 9.7. A number like that goes to the editor beside the
pictures; it does not replace his eye.

How: mediapipe face landmarks. Seven distances, each divided by the distance between the outer eye corners (bone, the
same at any weight): inner eye corners, eye width, nose length, mouth width, eyes to mouth, nose to upper lip, brow to
eye. Printed: the mean difference from the first picture in percent, with the head's turn and the smile of each.
Read it only for faces that look at the camera with a closed, unsmiling mouth: a smile moves the mouth measures (the
same sheet read 2.5 percent on its neutral portrait and 5.2 on its smiling one), and a head turned three-quarter reads
10 to 20 percent for the very same woman (frames of her own clips). Such a picture is marked 'not comparable'.
A sheet's large portrait usually smiles: crop a small front portrait with a closed mouth out of its grid instead.
Rough guide from that one ad: up to about 3.5 her own proportions, 7 and more another woman, in between look closely."""
import os, sys, warnings
import numpy as np, cv2
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
MEASURES = {"inner eyes": (133, 362), "nose length": (168, 2), "mouth width": (61, 291), "nose to upper lip": (2, 0)}

def load(spec):
    path, _, box = spec.partition("@"); img = cv2.imread(path)
    if img is None: sys.exit(f"{path}: not a picture")
    if box:
        x0, y0, x1, y1 = [int(v) for v in box.split(",")]; img = img[y0:y1, x0:x1]
    if img.shape[0] < 900: img = cv2.resize(img, None, fx=900 / img.shape[0], fy=900 / img.shape[0], interpolation=cv2.INTER_CUBIC)
    return img

def measure(img, lm):
    import mediapipe as mp
    h, w = img.shape[:2]; res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
    if not res.face_landmarks: return None
    k = max(range(len(res.face_landmarks)), key=lambda i: max(p.y for p in res.face_landmarks[i]) - min(p.y for p in res.face_landmarks[i]))   # the largest face
    P = np.array([(p.x * w, p.y * h) for p in res.face_landmarks[k]]); d = lambda a, b: float(np.linalg.norm(P[a] - P[b])); unit = d(33, 263)
    f = {n: d(a, b) / unit for n, (a, b) in MEASURES.items()}
    f["eye width"] = (d(33, 133) + d(362, 263)) / 2 / unit; f["brow to eye"] = (d(105, 159) + d(334, 386)) / 2 / unit
    f["eyes to mouth"] = float(np.linalg.norm((P[33] + P[263]) / 2 - (P[61] + P[291]) / 2)) / unit
    bs = {b.category_name: b.score for b in res.face_blendshapes[k]}
    return f, (bs.get("mouthSmileLeft", 0) + bs.get("mouthSmileRight", 0)) / 2, float((P[1][0] - (P[33][0] + P[263][0]) / 2) / unit)

def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    from common import FACE_MODEL
    from mediapipe.tasks.python import vision, BaseOptions
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=3, min_face_detection_confidence=0.3, output_face_blendshapes=True))
    base = measure(load(a[0]), lm)
    if not base: sys.exit(f"{a[0]}: no face found")
    ok = lambda smile, turn: abs(turn) < .08 and smile < .2
    print(f"{a[0]}: the first picture (turn {base[2]:+.2f}, smile {base[1]:.2f})" + ("" if ok(base[1], base[2]) else "   WARN: it does not look at the camera with a closed mouth: every number below is off"))
    for s in a[1:]:
        m = measure(load(s), lm)
        if not m: print(f"{s}: no face found"); continue
        dist = 100 * np.mean([abs(m[0][q] - base[0][q]) / base[0][q] for q in base[0]])
        print(f"{s}: {dist:4.1f} percent from the first (turn {m[2]:+.2f}, smile {m[1]:.2f})" + ("" if ok(m[1], m[2]) else "   not comparable: the head is turned or the mouth smiles"))
    sys.stdout.flush(); os._exit(0)                              # mediapipe's own shutdown prints a traceback at exit

if __name__ == "__main__":
    main()
