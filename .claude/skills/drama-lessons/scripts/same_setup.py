#!/usr/bin/env python3
"""same_setup.py: the shots of one camera setup side by side, to see whether the same place stands behind the people. (from the ad folder)
    python3 same_setup.py <clip>[=<raw.mp4>]  tmp/<clip>_setups_seen.png: every shot of a new clip (yellow frame) beside the earlier shots of the
                                              same SETUP at that place; scene_check.py clip makes it for every clip
    python3 same_setup.py <place> [...]       every shot of a place, SETUP by SETUP (a white bar between two; no name: every place), before
                                              the final is sent
Read it from edge to edge, only for the background: inside or outside, whose house, which door and on which side, which tree.
C20_NEIGHBOUR_EN S12r: her silent reaction was made from references and got half a street behind the stairs; it was approved for her face,
and the editor found the street in the finished film (2026-12-29, L675). In the row beside the earlier shots it is seen at once.
A comparison by colour was tried on the 138 shots of that ad and is not in here: clip by clip it missed this very shot (a dark street and dark
hair in the foreground look alike to it) and named two good ones."""
import os, sys, subprocess, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_check as Q

def still(f, t):
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=240:-2", "-f", "image2pipe", "-c:v", "bmp", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(p, np.uint8), 1) if p else None
def middles(f, rows):
    """[(second, SETUP)]: the middle of every shot, at the clip's own cuts when their number agrees with the storyboard, else as written"""
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-an", "-vf", "scale=96:170,format=gray", "-r", "24", "-f", "rawvideo", "-"], capture_output=True).stdout
    g = np.frombuffer(p, np.uint8).reshape(-1, 170, 96).astype(np.int16); d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]
    k = [0] + [i for i in range(1, len(d)) if d[i] > 9 and d[i] > 3 * max(np.median(d[max(1, i - 6):i + 7]), .3)] + [len(d)]
    return [((a + b) / 48, r[2]) for a, b, r in zip(k, k[1:], rows)] if len(k) - 1 == len(rows) else [((r[0] + r[1]) / 2, r[2]) for r in rows]
def shots(ids, take={}):
    def one(c):
        f, r = take.get(c) or Q.raw_of(c), Q.rows(c)
        return [(c, t, k, still(f, t)) for t, k in middles(f, r)] if r and os.path.exists(f) else []
    with ThreadPoolExecutor(3) as ex: return [s for x in ex.map(one, ids) for s in x if s[3] is not None]
def sheet(name, ids, new=None, raw=None, wide=10):
    S = shots(ids, {new: raw}); K, R = {}, [[]]
    for s in S: K.setdefault(s[2], []).append(s)
    for k, L in sorted(K.items()):
        mine = [s for s in L if s[0] == new]
        if new and not mine: continue
        if new: L = mine + [s for s in L if s[0] != new][-max(4, 8 - len(mine)):]
        if R[-1] and len(R[-1]) + len(L) > wide: R.append([])                 # a SETUP is not broken over two rows when it fits into one
        for i, (c, t, _, im) in enumerate(L):
            v = cv2.putText(im.copy(), f"{k}  {c}  {t:.1f} s", (8, 20), 0, .5, (0, 255, 255), 1)
            if c == new: cv2.rectangle(v, (1, 1), (v.shape[1] - 2, v.shape[0] - 2), (0, 255, 255), 3)
            if i == 0: v[:, :4] = 255
            if len(R[-1]) == wide: R.append([])
            R[-1].append(v)
    if not R[0]: print(f"LOOK {name}: no shot whose SETUP is known (rows of prompts/<clip>.txt, raw/): look at the background of every shot by eye"); return
    H = max(v.shape[0] for r in R for v in r); os.makedirs("tmp", exist_ok=True)
    R = [np.hstack([cv2.copyMakeBorder(v, 0, H - v.shape[0], 0, 0, cv2.BORDER_CONSTANT) for v in r]) for r in R]; W = max(r.shape[1] for r in R)
    cv2.imwrite(f"tmp/{name}_setups_seen.png", np.vstack([cv2.copyMakeBorder(r, 0, 0, 0, W - r.shape[1], cv2.BORDER_CONSTANT) for r in R]))
    print(f"LOOK tmp/{name}_setups_seen.png: {'the new shots (yellow) beside the earlier shots of their SETUP' if new else f'{len(S)} shots, SETUP by SETUP'}; is the same place behind the people from edge to edge (inside or outside, whose house, which door, which tree)?")

if __name__ == "__main__":
    for a in sys.argv[1:] or list(dict.fromkeys(c["loc"] for c in Q.C.values())):
        a, _, raw = a.partition("="); ids = [c for c in Q.C if Q.C[c]["loc"] == (Q.C[a]["loc"] if a in Q.C else a)]
        sheet(a, ids[:ids.index(a) + 1] if a in Q.C else ids, a if a in Q.C else None, raw)
