#!/usr/bin/env python3
"""How close is a cut? Every shot's largest face in percent of the frame height, and the share of close shots.

    python3 shot_sizes.py <video> [<list.json of intercut.py> | <from s> <to s>] [--limit 30]

Why: the editor on a finished intro (C20_DANCE_EN, 2026-12-28): 'closeupov in premikov kamere je malo prevec, zato
izgubijo ucinek', and a day later 'ali je bilo kaj narejeno v tej smeri?'. The answer has to be a number, not a
memory: that intro was re-cut 'from 7 close singles to 5' by its setup names, and measured it still had 7 of 12 shots
close, 55 percent of its time. Run this on every cut before it is shown and put its last line into the message.

How: the shots come from the list intercut.py writes (out/<cut>_list.json), else from the video's own cuts; in each
shot the largest face (mediapipe, forehead to chin) is read on five frames and the median taken.
  close     20 percent of the frame height or more (in 9:16 a single starts at about 20; 40 is a close-up, 60 and
            more an extreme close-up)
  medium    12 to 20
  wide      under 12, a two-shot at a distance, or no face (hands, a room, a title card)
WARN close when the close shots take more than --limit percent of the time (default 30). Measured: a cut planned by
L631 13 percent (2 of 13 shots), the intro the editor called too close 55, the finished ad it stood in front of 74
in its body and 56 in its ending. The camera's moves are float_check.py's job (--edl for a cut): read both."""
import json, os, subprocess, sys, warnings
import numpy as np, cv2
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))

def own_cuts(video, a, b):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", video, "-vf", "scale=64:114:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    g = np.frombuffer(r, np.uint8).reshape(-1, 114 * 64).astype(np.int16); d = [0.0] + [float(np.abs(g[i] - g[i - 1]).mean()) for i in range(1, len(g))]
    c = [0] + [i for i in range(2, len(d) - 2) if d[i] > 12 and d[i] > 2.2 * max(d[i - 1], d[i + 1], 1e-3)] + [len(g)]
    return [(a + x / 24, a + y / 24, f"{a + x / 24:.1f}") for x, y in zip(c[:-1], c[1:])]

def main():
    a, limit, it = [], 30.0, iter(sys.argv[1:])
    for v in it:
        if v == "--limit": limit = float(next(it))
        else: a.append(v)
    if not a: sys.exit(__doc__)
    video = a[0]; cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS) or 24; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if len(a) == 2: shots = [(s["t0"], s["t1"], s.get("clip") or "card") for s in json.load(open(a[1]))]
    else: shots = own_cuts(video, float(a[1]) if len(a) > 2 else 0.0, float(a[2]) if len(a) > 2 else n / fps)
    import mediapipe as mp
    from common import FACE_MODEL
    from mediapipe.tasks.python import vision, BaseOptions
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=4, min_face_detection_confidence=0.3))
    rows = []
    for t0, t1, lab in shots:
        if t1 - t0 < 0.5: continue
        p = []
        for f in np.linspace(t0 * fps + 2, max(t0 * fps + 2, t1 * fps - 3), 5).astype(int):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(f)); ok, img = cap.read()
            if not ok: continue
            r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))).face_landmarks
            p.append(max((abs(q[152].y - q[10].y) * 100 for q in r), default=0.0))
        rows.append((t0, t1, lab, float(np.median(p)) if p else 0.0))
    tot = sum(b - a for a, b, _, _ in rows) or 1; kind = lambda p: "close" if p >= 20 else "medium" if p >= 12 else "wide"
    print(f"{video}: {len(rows)} shots, {tot:.1f} s")
    for t0, t1, lab, p in rows: print(f"   {int(t0 // 60)}:{t0 % 60:04.1f}  {t1 - t0:4.1f} s  {lab:8s} face {p:3.0f} percent  {kind(p)}")
    cnt = {k: [r for r in rows if kind(r[3]) == k] for k in ("close", "medium", "wide")}; share = 100 * sum(b - a for a, b, _, _ in cnt["close"]) / tot
    line = f"{os.path.basename(video)}: close {len(cnt['close'])} of {len(rows)} shots, {share:.0f} percent of the time; medium {len(cnt['medium'])}; wide or no face {len(cnt['wide'])}"
    print(("WARN close  " if share > limit else "") + line + (f": over {limit:.0f} percent, the close shots no longer stand out (L631)" if share > limit else ""))
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
