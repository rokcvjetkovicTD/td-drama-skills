#!/usr/bin/env python3
"""How much a face lives in a shot, in numbers, so a new clip can be held against the footage it must sit beside (or against a clip the
editor called natural) before anyone watches it: head travel and turns, mouth opening, movement of the mouth corners, brows, blinks.

    python3 face_life.py <label> <video> <start> <end> [x0,y0,x1,y1]        (the box, in fractions of the frame, when several faces are in it)

All lengths are in face heights (brow line to chin), so a close shot and a wide shot compare. Read the corners (how much the shape of the
mouth changes while she speaks), the head travel and the blinks first: C20_DUBAI_DE batch 1 matched the live video in colour to one unit and
was still called 'too AI' by the editor; its people moved their heads a third less (0.41 to 0.60 face heights a second against 0.61 to 0.94),
shaped their mouths half as much (corners 0.016 to 0.026 against 0.043 to 0.062) and one did not blink in 8 s. The prompts had asked for it:
about 70 words of holding still (stays, still, exactly, soft, closed, relaxed, unhurried) against 8 to 15 of movement."""
import subprocess, sys, json
import numpy as np, cv2
import mediapipe as mp, os, glob
FACE_MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'drama-ad', 'assets', 'models', 'face_landmarker.task')


def frames(path, a, b, box=None, w=540):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    W, H = int(p[0]), int(p[1]); n, d = p[2].split("/"); fps = float(n) / float(d)
    vf = "scale=in_color_matrix=bt709:in_range=tv"
    if box:
        x0, y0, x1, y1 = box; cw, ch = int((x1 - x0) * W) // 2 * 2, int((y1 - y0) * H) // 2 * 2
        vf = f"crop={cw}:{ch}:{int(x0 * W)}:{int(y0 * H)}," + vf; W, H = cw, ch
    h = int(round(H * w / W / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(a), "-t", str(b - a), "-i", path, "-vf", vf + f",scale={w}:{h}:flags=lanczos,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8); k = len(arr) // (w * h * 3)
    return arr[:k * w * h * 3].reshape(k, h, w, 3), fps


def measure(label, path, a, b, box=None):
    F, fps = frames(path, a, b, box)
    from mediapipe.tasks.python import vision, BaseOptions
    fm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=1, min_face_detection_confidence=0.3))
    rows = []
    for im in F:
        r = fm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im)))
        if not r.face_landmarks: rows.append(None); continue
        L = np.array([(p.x * im.shape[1], p.y * im.shape[0]) for p in r.face_landmarks[0]])
        fh = np.linalg.norm(L[152] - L[9])                        # chin to the point between the brows
        nose = L[1]; eyeL, eyeR = L[33], L[263]
        roll = np.degrees(np.arctan2(eyeR[1] - eyeL[1], eyeR[0] - eyeL[0]))
        yaw = (np.linalg.norm(nose - L[234]) - np.linalg.norm(nose - L[454])) / (np.linalg.norm(L[234] - L[454]) + 1e-6)     # nose towards one cheek or the other
        pitch = (nose[1] - L[9][1]) / (fh + 1e-6)
        mouth = np.linalg.norm(L[13] - L[14]) / fh               # inner lips apart
        width = np.linalg.norm(L[61] - L[291]) / fh              # mouth corners
        ear = (np.linalg.norm(L[159] - L[145]) / (np.linalg.norm(L[33] - L[133]) + 1e-6) + np.linalg.norm(L[386] - L[374]) / (np.linalg.norm(L[263] - L[362]) + 1e-6)) / 2
        brow = ((L[159][1] - L[105][1]) + (L[386][1] - L[334][1])) / 2 / fh
        rows.append((nose[0] / fh, nose[1] / fh, roll, yaw, pitch, mouth, width, ear, brow, fh))
    ok = [r for r in rows if r is not None]
    if len(ok) < 8: print(f"{label:34s} face found in only {len(ok)} of {len(rows)} frames"); return None
    A = np.array(ok); dur = len(rows) / fps
    step = np.hypot(np.diff(A[:, 0]), np.diff(A[:, 1])); travel = step.sum() / dur          # face heights per second
    # blinks: the eye opening falls under 60 percent of its usual value
    e = A[:, 7]; closed = e < 0.6 * np.median(e); blinks = int(((~closed[:-1]) & closed[1:]).sum())
    out = dict(label=label, seconds=round(dur, 1), found=round(len(ok) / len(rows), 2), head_travel=round(float(travel), 3),
               head_range=round(float(np.hypot(np.ptp(A[:, 0]), np.ptp(A[:, 1]))), 3), roll_sd=round(float(A[:, 2].std()), 2), yaw_sd=round(float(A[:, 3].std()), 3), pitch_sd=round(float(A[:, 4].std()), 3),
               mouth_mean=round(float(A[:, 5].mean()), 3), mouth_p90=round(float(np.percentile(A[:, 5], 90)), 3), mouth_sd=round(float(A[:, 5].std()), 3), width_sd=round(float(A[:, 6].std()), 3),
               brow_sd=round(float(A[:, 8].std()), 4), blinks_per_10s=round(blinks / dur * 10, 1), face_px=round(float(np.median(A[:, 9])), 0))
    print(f"{label:34s} {out['seconds']:5.1f}s  travel {out['head_travel']:.3f}/s  range {out['head_range']:.3f}  roll {out['roll_sd']:4.1f}  yaw {out['yaw_sd']:.3f}  pitch {out['pitch_sd']:.3f}  "
          f"mouth mean {out['mouth_mean']:.3f} p90 {out['mouth_p90']:.3f} sd {out['mouth_sd']:.3f}  corners sd {out['width_sd']:.3f}  brows sd {out['brow_sd']:.4f}  blinks/10s {out['blinks_per_10s']:4.1f}  (face {out['face_px']:.0f}px, found {out['found']:.2f})")
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    box = tuple(float(v) for v in a[4].split(",")) if len(a) > 4 else None
    measure(a[0], a[1], float(a[2]), float(a[3]), box)
