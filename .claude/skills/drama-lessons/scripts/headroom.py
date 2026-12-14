"""More headroom in a shot whose head sits too high for the 1:1 crop: the picture moves down by <px>, the band on top
is the frame's own top rows (out-of-focus background above the head) stretched and blurred, seam blended. Sound kept.
usage: headroom.py <in.mp4> <out.mp4> <px> [src_rows]"""
import subprocess, sys
import cv2, numpy as np
src, out, px = sys.argv[1], sys.argv[2], int(sys.argv[3]); rows = int(sys.argv[4]) if len(sys.argv) > 4 else 30
W, H = 480, 854
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', src,
                        '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
seam = 24; a = np.linspace(0, 1, seam)[:, None, None]
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    band = cv2.resize(f[:rows], (W, px + seam), interpolation=cv2.INTER_LINEAR)
    band = cv2.GaussianBlur(band, (0, 0), 9)
    o = np.empty_like(f); o[px:] = f[:H - px]; o[:px] = band[:px]
    o[px:px + seam] = band[px:] * (1 - a) + f[:seam] * a
    enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); dec.wait(); print('headroom', out)
