#!/usr/bin/env python3
"""A free shot from a still that is paid already: a real camera move with depth. Near things pass faster than the wall
behind them, so it does not look like a zoomed photo. For silent inserts (an object, a room, a street, the product),
never for a person: a face or a hand that does not move for a second is seen at once.

    python3 still_move.py <still.png> <out.mp4> --from x,y,width --to x,y,width [--frames 48] [--far 0.6] [--edge 17,11]

--from/--to  the centre and the width of the frame in pixels of the still, at the first and the last frame (480x854, so the
             height is width * 1.78). A push-in is 5 to 15 percent narrower at the end; a width under 480 is enlarged and
             gets soft, about 470 is the least. A frame that would leave the still is moved back inside it.
--far        how much of the move the farthest point still makes: 0.5 a deep room, 0.8 a thing right before a wall
--edge       how many pixels near things are carried past their edge, and how soft the depth is there. The stretch lies on what is
             behind, never on the thing. A flat facade needs 1,34, or its windows bend; a thing one looks through (a rack of
             dumbbells, a chair's bars) needs 9,20 and --far 0.78, or its edges fold. WARN fold names the place.
Depth: Depth Anything V2 small, local and free (pip install transformers; the model comes from huggingface.co once), kept as
tmp/depth_<still>.npy. It is still right after a local fix of the still (copy the file under the new name).
Look at the first, the middle and the last frame at full size: streaks at a border, a bent table edge, a doubled rim.
Made for the ending of C20_GIFTTAG_EN (2026-12-28): 8 of 31 shots, 18 of 69 s, instead of 0.91 USD of silent clips."""
import argparse, os, subprocess, sys
import cv2, numpy as np

ap = argparse.ArgumentParser(usage=__doc__); ap.add_argument("still"); ap.add_argument("out"); q3 = lambda s: tuple(float(v) for v in s.split(","))
ap.add_argument("--from", dest="a", type=q3, required=True); ap.add_argument("--to", dest="b", type=q3, required=True)
ap.add_argument("--frames", type=int, default=48); ap.add_argument("--far", type=float, default=.6); ap.add_argument("--edge", type=q3, default=(17, 11)); o = ap.parse_args()
FPS, W, H, U = 24, 480, 854, 960; V = U * H / W; name = os.path.splitext(os.path.basename(o.still))[0]; df = f"tmp/depth_{name}.npy"
im = cv2.imread(o.still)
if im is None: sys.exit(f"cannot read {o.still}")
im = im.astype(np.float32); hi, wi = im.shape[:2]
if not os.path.exists(df):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    torch.set_num_threads(3); m, r = "depth-anything/Depth-Anything-V2-Small-hf", "5426e4f0f36572d16453bbda7a8389317b1bef99"; P = AutoImageProcessor.from_pretrained(m, revision=r); M = AutoModelForDepthEstimation.from_pretrained(m, revision=r).eval()   # fixed commit, never main
    with torch.no_grad(): d = M(**P(images=Image.open(o.still).convert("RGB"), return_tensors="pt")).predicted_depth[0].numpy()
    d = cv2.resize(d, (wi, hi), interpolation=cv2.INTER_CUBIC); os.makedirs("tmp", exist_ok=True); np.save(df, ((d - d.min()) / (d.max() - d.min())).astype(np.float32))      # 0 far .. 1 near
D = np.load(df)
if D.shape != (hi, wi): sys.exit(f"{df} has the size {D.shape[::-1]}, the still {wi}x{hi}: delete it and run again")
D = cv2.GaussianBlur(cv2.dilate(D, np.ones((int(o.edge[0]),) * 2, np.uint8)), (0, 0), o.edge[1])
fit = lambda q: (min(max(q[0], q[2] / 2 + 3), wi - q[2] / 2 - 3), min(max(q[1], q[2] * H / W / 2 + 3), hi - q[2] * H / W / 2 - 3), q[2]); a, b = fit(o.a), fit(o.b)
for k, q, r in (("--from", o.a, a), ("--to", o.b, b)):
    if q != r: print(f"{k} moved inside the still: {r[0]:.0f},{r[1]:.0f},{r[2]:.0f}")
if min(a[2], b[2]) < 470: print(f"WARN soft: a frame {min(a[2], b[2]):.0f} px wide is enlarged to 480")
if a[2] > U * 1.15: im = cv2.GaussianBlur(im, (0, 0), .42 * a[2] / U)                      # a wide frame is made smaller: no shimmer in fine lines
x0, y0, w0 = a; r = int(w0 * .09); near = float(np.median(D[int(b[1]) - r:int(b[1]) + r, int(b[0]) - r:int(b[0]) + r])); lo = float(np.percentile(D, 2))
K = o.far + (1 - o.far) * np.clip((D - lo) / max(near - lo, .02), 0, 1.35)               # 1 at the thing the camera goes to
uu, vv = np.meshgrid((np.arange(U) - U / 2 + .5) * w0 / U, (np.arange(round(V)) - V / 2 + .5) * w0 / U); uu, vv = uu.astype(np.float32), vv.astype(np.float32); cv2.setNumThreads(2); rng = np.random.default_rng(5)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "10", "-preset", "fast",
                      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", o.out], stdin=subprocess.PIPE)
for i in range(o.frames):
    t = i / max(o.frames - 1, 1); S = (w0 / b[2]) ** t; cx, cy = x0 + (b[0] - x0) * t, y0 + (b[1] - y0) * t; k = np.ones_like(uu)
    for _ in range(7):                                                                    # the point of the still that this pixel sees, found through its own depth
        sc = 1 + (S - 1) * k; qx = x0 + (cx - x0) * k + uu / sc; qy = y0 + (cy - y0) * k + vv / sc; k = cv2.remap(K, np.clip(qx, 0, wi - 1), np.clip(qy, 0, hi - 1), cv2.INTER_LINEAR)
    f = cv2.resize(cv2.remap(im, np.clip(qx, 0, wi - 1.01), np.clip(qy, 0, hi - 1.01), cv2.INTER_CUBIC), (W, H), interpolation=cv2.INTER_AREA)
    f = f + cv2.GaussianBlur(rng.normal(0, 2.4, (H, W)).astype(np.float32), (0, 0), .7)[..., None]          # the fine grain of the clips beside it
    p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
p.stdin.close()
if p.wait(): sys.exit("ffmpeg failed")
g = np.minimum(np.diff(qx, axis=1)[:-1], np.diff(qy, axis=0)[:, :-1]) / (w0 / U / S); bad = cv2.blur((g < .3).astype(np.float32), (41, 41))      # in the last frame: neighbours that look at the same place, or in the wrong order
if (g < .3).mean() > .0004: y, x = np.unravel_index(int(bad.argmax()), bad.shape); print(f"WARN fold: edges fold in {100 * (g < .3).mean():.2f} percent of the last frame, most near {100 * x / U:.0f} % across, {100 * y / V:.0f} % down: raise --far (0.78), soften the depth (--edge 9,20), and look there")
print(f"{o.out}: {o.frames} frames ({o.frames / FPS:.2f} s), {w0 / b[2]:.2f}x closer, depth {df}")
