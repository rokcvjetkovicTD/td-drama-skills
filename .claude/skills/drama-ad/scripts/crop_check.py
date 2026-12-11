"""Placement crop check (default 4:5): every visible face must sit fully inside the centred crop of the 9:16 frame.
Writes <clip>_crop.png (frames with the crop lines drawn) and prints the moments where a face is cut.
The operator compares those moments with the subtitle log: a cut face of the SPEAKER is a fail (regenerate, visual cap).
usage: python3 crop_check.py clip.mp4   (4:5 crop of the 9:16 frame)"""
import sys, subprocess, numpy as np, mediapipe as mp, cv2
if len(sys.argv) < 2: print(__doc__); raise SystemExit(1)
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
clip = sys.argv[1]
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=4, min_face_detection_confidence=0.4))
w, h = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',clip],capture_output=True,text=True).stdout.strip().split(','))
rw, rh = map(int, (sys.argv[2] if len(sys.argv) > 2 else '4:5').split(':'))
keep = w * rh / rw / h                                # crop height as a fraction of the frame height
TOP, BOT = (1 - keep) / 2, (1 + keep) / 2
raw = subprocess.run(['ffmpeg','-v','error','-i',clip,'-vf','fps=4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
bad = []; soft = []; thumbs = []
for i, f in enumerate(fr):
    t = (i + 0.5) / 4
    r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f)))
    issues = []; notes = []
    for face in r.face_landmarks:
        ys = [p.y for p in face]; xs = [p.x for p in face]
        if max(xs) - min(xs) < 0.05: continue
        eyes = min(ys[159], ys[386], ys[145], ys[374])   # eyelids
        if eyes < TOP + 0.01 or ys[152] > BOT: issues.append(f"eyes/chin cut: eyes {eyes:.0%}, chin {ys[152]:.0%}")
        elif ys[10] < TOP - 0.01: notes.append(f"forehead trimmed ({ys[10]:.0%})")
    if issues: bad.append((t, issues))
    if notes and not issues: soft.append((t, notes))
    if i % 8 == 0 or issues:
        g = cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2BGR)
        cv2.rectangle(g, (1, int(TOP * h)), (w - 2, int(BOT * h)), (255, 255, 255), 2)
        cv2.putText(g, f"{t:.1f}" + (" X" if issues else ""), (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255) if issues else (0, 255, 255), 2)
        thumbs.append(cv2.resize(g, (160, int(160 * h / w))))
rows = [np.hstack(thumbs[k:k + 8] + [np.zeros_like(thumbs[0])] * (8 - len(thumbs[k:k + 8]))) for k in range(0, len(thumbs), 8)]
cv2.imwrite(clip.rsplit('.', 1)[0] + '_crop.png', np.vstack(rows[:6]))
spans = []
for t, iss in bad:
    if spans and t - spans[-1][1] <= 0.3: spans[-1][1] = t; spans[-1][2] = iss
    else: spans.append([t, t, iss])
spans = [s_ for s_ in spans if s_[1] - s_[0] >= 0.45]          # a cut lasting under half a second is a camera move, not a framing fail
for a, b, iss in spans: print(f"  OUTSIDE CROP at {a:.1f}-{b:.1f}s: {', '.join(iss)}  -> fail only if this is the SPEAKER (see the subtitle log and the _crop.png frames)")
ns = []
for t, iss in soft:
    if ns and t - ns[-1][1] <= 0.3: ns[-1][1] = t
    else: ns.append([t, t])
for a, b in ns: print(f"  note {a:.1f}-{b:.1f}s: forehead trimmed (normal close-up framing, not a fail)")
print(f"{clip}: {'PASS' if not spans else 'CHECK'}  (crop = {TOP:.1%} to {BOT:.1%} of frame height)")
