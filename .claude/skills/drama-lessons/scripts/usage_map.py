#!/usr/bin/env python3
"""Which frames of every raw clip are already in the cut, and the stretches nobody has used yet: the list to pick a
cutaway from (a voice-over shot, a replacement) without showing the same picture twice. Run from the ad folder:
    python3 usage_map.py <master.mp4> [--skip A-B] [--min 60] [--clips 'raw/*.mp4']
--skip A-B leaves master frames A..B out (the slot being replaced). A clip frame counts as used when its picture
correlates above 0.95 with any master frame (40x72 gray, the subtitle band left out). A second take that opens on the
same reference frame looks the same and counts as used too: the viewer sees a repeat. Prints each clip with unused
stretches of at least --min frames; writes tmp/usage_map.json. Old takes of a scene that is in the cut show up as
unused: they are the same scene again, so pick from planned shots that never went in, or from material with no
version in the cut."""
import argparse, glob, json, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('master'); ap.add_argument('--skip', default=''); ap.add_argument('--min', type=int, default=60)
ap.add_argument('--clips', default='raw/*.mp4'); a = ap.parse_args()
W, H = 40, 72
def dec(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
keep = np.ones((H, W), bool); keep[int(H * 0.55):int(H * 0.80), :] = False
def norm(X):
    X = X[:, keep]; X = X - X.mean(1, keepdims=True); return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-6)
M = norm(dec(a.master))
if a.skip: s0, s1 = map(int, a.skip.split('-')); M[s0:s1 + 1] = 0
out = {}
for f in sorted(glob.glob(a.clips)):
    X = dec(f)
    if not len(X): continue
    S = norm(X) @ M.T; used = S.max(1) > 0.95; where = S.argmax(1); free = np.where(~used)[0]
    runs = [r for r in np.split(free, np.where(np.diff(free) > 1)[0] + 1) if len(r) >= a.min] if len(free) else []
    u = np.where(used)[0]; spans = [r for r in np.split(u, np.where(np.diff(u) > 1)[0] + 1) if len(r) >= 6] if len(u) else []
    out[f] = {'frames': len(X), 'unused': [[int(r[0]), int(r[-1])] for r in runs],
              'in_cut': [[int(r[0]), int(r[-1]), int(where[r[0]]), int(where[r[-1]])] for r in spans]}
    if runs: print('%-28s %4d frames, %4d in the cut; unused: %s' % (f, len(X), used.sum(), ', '.join('%d-%d' % (r[0], r[-1]) for r in runs)))
json.dump(out, open('tmp/usage_map.json', 'w'), indent=1)
print('wrote tmp/usage_map.json (per clip: unused stretches, and in_cut [clip a, clip b, master a, master b])')
