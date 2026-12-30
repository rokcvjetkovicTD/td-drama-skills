#!/usr/bin/env python3
"""How a camera move runs in time: the speed of the room round the people, in frame widths a second, for every quarter
second of one shot. It is the number craft.md section 3 (Sideways moves) plans a move by; float_check.py gives a move's
whole travel and its shake, not its speed.

    python3 move_profile.py <clip or film.mp4> [<from s> <to s>]      one shot: a whole clip, or a shot of a film by its seconds

Reads the room, not the people: points are followed outside the middle of the frame (where the people usually stand) and
above the caption band; the speed is the median of their steps. Measured on the finished ad behind C20_DANCE_EN
(2026-12-30): a slow arc 0.1 to 0.25 for its whole row (3.4 to 4.6 s), moving in the first quarter second and at the cut;
an orbit round a dancing pair about 1.0 for 2.4 to 3 s; a whip pan 2 to 3 at its peak; a held shot of ours 0.00, with a
dancing pair that sways in it up to 0.05.
A zoom moves the room too (a push-in reads 0.1 to 0.6 here), so read the number only for a move you know is sideways:
look at the shot first. Near things slide faster than the wall behind them, so the figure of an arc is the room's, not
the foreground's. The last frame of a film's shot is left out (the cut would read as a jump)."""
import subprocess, sys
import numpy as np, cv2
if len(sys.argv) not in (2, 4): sys.exit(__doc__)
V = sys.argv[1]; a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) == 4 else (None, None)
W, H, FPS = 240, 426, 24
cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{a:.4f}", "-t", f"{b - a - 1 / FPS:.4f}"] if a is not None else []) + ["-i", V, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
raw = subprocess.run(cmd, capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
if len(F) < 8: sys.exit("move_profile: under 8 frames, nothing to measure")
yy, xx = np.mgrid[0:H, 0:W]
people = (xx > .30 * W) & (xx < .70 * W) & (yy > .14 * H) & (yy < .56 * H)
room = (~people & (yy < .58 * H)).astype(np.uint8) * 255
sp = []
for u, v in zip(F[:-1], F[1:]):
    p = cv2.goodFeaturesToTrack(u, 300, 0.01, 5, mask=room)
    if p is None or len(p) < 8: sp.append(np.nan); continue
    q, st, _ = cv2.calcOpticalFlowPyrLK(u, v, p, None, winSize=(21, 21), maxLevel=3); ok = st.ravel() == 1
    if ok.sum() < 8: sp.append(np.nan); continue
    d = (q[ok] - p[ok]).reshape(-1, 2); sp.append(float(np.median(np.hypot(d[:, 0], d[:, 1]))) / W * FPS)
sp = np.array(sp); n = 6
bins = [float(np.nanmean(sp[i:i + n])) if np.isfinite(sp[i:i + n]).any() else float("nan") for i in range(0, len(sp) - n + 1, n)]
if not bins: sys.exit("move_profile: under a quarter second, nothing to measure")
ok = [x for x in bins if x == x]; travel = float(np.nansum(sp)) / FPS
print(f"{len(F) / FPS:.2f} s, speed of the room per quarter second (frame widths a second):")
print("  " + " ".join("  ? " if x != x else f"{x:.2f}" for x in bins))
print(f"  travel {travel:.2f} frame widths ({travel * 480:.0f} px at 480); slowest {min(ok):.2f}, fastest {max(ok):.2f}, first quarter second {bins[0]:.2f}, last {bins[-1]:.2f}")
if max(ok) < 0.08: print("  held: the room does not travel (people who sway read up to 0.05)")
elif min(ok) >= 0.05 and max(ok) <= 0.35: print("  one slow even move for the whole shot (a slow arc runs at 0.1 to 0.25 and is cut moving)")
elif max(ok) >= 1.5: print("  a fast move (a whip pan peaks at 2 to 3); it lands where the speed falls under 0.1")
elif min(ok) >= 0.4: print("  one fast even move for the whole shot (an orbit round a pair that turns runs at about 1)")
elif min(ok) < 0.05: print("  a move with a held part: the speed falls under 0.05 where the camera stands")
