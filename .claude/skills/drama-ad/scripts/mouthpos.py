"""Lowest visible mouth (bottom of lower lip, fraction of frame height) over a time window of a clip."""
import subprocess, numpy as np, mediapipe as mp
from common import FACE_MODEL
from mediapipe.tasks.python import vision, BaseOptions
_lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=4,
    min_face_detection_confidence=0.4))
_cache = {}
def frames(clip, fps=5):
    if clip in _cache: return _cache[clip]
    w, h = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',clip],capture_output=True,text=True).stdout.strip().split(','))
    raw = subprocess.run(['ffmpeg','-v','error','-i',clip,'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out = []
    for i, f in enumerate(arr):
        r = _lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f)))
        mouths = []
        for face in r.face_landmarks:
            xs = [p.x for p in face]; width = max(xs) - min(xs)
            if width < 0.12: continue                      # ignore small background faces
            mouths.append(max(face[17].y, face[14].y))     # bottom of the lower lip
        out.append(((i + 0.5) / fps, max(mouths) if mouths else None))
    _cache[clip] = out
    return out
def lowest_mouth(clip, t0, t1):
    v = [m for t, m in frames(clip) if t0 - 0.1 <= t <= t1 + 0.1 and m is not None]
    return max(v) if v else None
