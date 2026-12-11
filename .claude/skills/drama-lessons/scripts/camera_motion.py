"""Background motion of a shot, shared by shake_check.py and steady_shots.py.
A region is a set of boxes that show only the room (never the moving person). Each box is correlated on its own
(mean removed, its own Hanning window), so no mask edge pulls the result to zero; the boxes are combined by their
correlation strength.  region: ring | topNN | full | bX0,Y0,X1,Y1+X0,Y0,X1,Y1 (percent of the frame)."""
import numpy as np, cv2

def boxes(region, h, w):
    if region == 'ring': b = [(0, 0, 100, 20), (0, 82, 100, 100), (0, 20, 20, 82), (80, 20, 100, 82)]
    elif region.startswith('top'): b = [(0, 0, 100, float(region[3:] or 22))]
    elif region == 'full': b = [(0, 0, 100, 100)]
    else: b = [tuple(float(v) for v in bx.split(',')) for bx in region[1:].split('+')]
    return [(int(w * x0 / 100), int(h * y0 / 100), int(w * x1 / 100), int(h * y1 / 100)) for x0, y0, x1, y1 in b]

def read_gray(f):
    cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 24; col = []
    while True:
        ok, fr = cap.read()
        if not ok: break
        col.append(fr)
    cap.release(); return col, fps

def path(gray, region):
    """cumulative background position (x, y) per frame, frame 0 = (0, 0)"""
    h, w = gray[0].shape; bs = boxes(region, h, w); wins = [cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F) for x0, y0, x1, y1 in bs]
    d = [(0.0, 0.0)]
    for i in range(1, len(gray)):
        acc = np.zeros(2); wsum = 0.0
        for (x0, y0, x1, y1), win in zip(bs, wins):
            a = gray[i - 1][y0:y1, x0:x1]; b = gray[i][y0:y1, x0:x1]
            (dx, dy), r = cv2.phaseCorrelate(a - a.mean(), b - b.mean(), win)
            if abs(dx) < 12 and abs(dy) < 12: acc += r * np.array([dx, dy]); wsum += r
        d.append(tuple(acc / wsum) if wsum > 0 else (0.0, 0.0))
    return np.cumsum(np.array(d), axis=0)

def jitter_drift(p, fps):
    k = max(3, int(fps * 0.5) | 1)
    sm = np.stack([np.convolve(np.pad(p[:, j], k // 2, mode='edge'), np.ones(k) / k, mode='valid') for j in (0, 1)], axis=1)
    return float(np.sqrt(((p - sm) ** 2).sum(axis=1).mean())), float(np.linalg.norm(p.max(0) - p.min(0)))
