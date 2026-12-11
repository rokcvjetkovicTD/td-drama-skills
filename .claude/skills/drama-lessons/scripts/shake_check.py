"""Camera steadiness per shot: is a clip shot like the others of the drama (locked-off) or does the frame shake?
The background of every shot is tracked on boxes that show only the room and reported in pixels at 480 px width:
  jitter = RMS of the shake after removing slow drift (what the eye reads as handheld)
  drift  = how far the frame travels over the shot (a slow float or push)
Held shots measure about 0.05 px jitter and under 2 px drift; a smooth dolly move has the same low jitter and a large drift, which is fine. Only the jitter is the fault. Read the numbers of wide and medium shots; in a
close-up the outer ring holds hair and shoulders, so give a region that shows only the room, or skip it.
usage: shake_check.py <clip.mp4> [<t0>-<t1>:<region> ...]     no shots given = every shot on the outer ring
  region as in steady_shots.py: ring | topNN | full | bX0,Y0,X1,Y1+..."""
import os, re, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camera_motion import read_gray, path, jitter_drift
f = sys.argv[1]; frames, fps = read_gray(f)
gray = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) for x in frames]
shots = []
if len(sys.argv) > 2:
    for s in sys.argv[2:]:
        t, region = s.split(':', 1); t0, t1 = [float(x) for x in t.split('-')]; shots.append((t0, t1, region))
else:
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', f, '-vf', "select='gt(scene,0.25)',showinfo", '-f', 'null', '-'], capture_output=True, text=True)
    c = [0.0] + [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)] + [len(gray) / fps]
    shots = [(a, b, 'ring') for a, b in zip(c[:-1], c[1:]) if b - a > 0.4]
print(f)
for t0, t1, region in shots:
    a, b = int(round(t0 * fps)) + 1, min(int(round(t1 * fps)) - 1, len(gray))
    j, d = jitter_drift(path(gray[a:b], region), fps)
    print(f"   {t0:6.2f}-{t1:6.2f} s  {region:8s} jitter {j:.2f} px  drift {d:5.1f} px" + ("   <- shake" if j > 0.15 else "   (smooth move or float)" if d > 4 else ""))
