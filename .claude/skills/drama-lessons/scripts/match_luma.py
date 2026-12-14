"""Even out a generated shot's exposure to a target mean luma, frame by frame (gamma per frame, smoothed), sound kept.
usage: match_luma.py <in.mp4> <out.mp4> <target YAVG 0-255>"""
import subprocess, sys
import cv2, numpy as np
src, out, target = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H = 480, 854
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
def ymean(f): return cv2.cvtColor(f, cv2.COLOR_BGR2YUV)[..., 0].mean()
lut_x = np.arange(256) / 255.0
gs = []
for f in fr:                                            # gamma that brings the mean luma to the target (bisection)
    lo, hi = 0.2, 3.0
    for _ in range(18):
        g = (lo + hi) / 2; m = ymean(cv2.LUT(f, (255 * lut_x ** g).astype(np.uint8)))
        lo, hi = (lo, g) if m < target else (g, hi)
    gs.append(g)
gs = np.convolve(np.pad(gs, 6, mode='edge'), np.ones(13) / 13, 'valid')     # half a second smooth
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', src,
                        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
for f, g in zip(fr, gs): enc.stdin.write(cv2.LUT(f, (255 * lut_x ** g).astype(np.uint8)).tobytes())
enc.stdin.close(); enc.wait(); print('gamma from', round(float(gs[0]), 2), 'to', round(float(gs[-1]), 2))
