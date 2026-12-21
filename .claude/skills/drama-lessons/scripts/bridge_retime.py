#!/usr/bin/env python3
"""Make a silent first/last-frame bridge continue the shot it follows (L522, tools.md: Edit lists and joins).

A HappyWan first/last-frame bridge is generated from a still. The model does not know how the shot before was moving,
so in its first frames the camera can turn back and the eyes can flick away and return. The editor sees this as the
shot rewinding (C20 5:27, v29). Two steps, both free, all in YUV 4:2:0 (an RGB round trip shifted the levels):

  python3 bridge_retime.py retime <bridge.mp4> <out.mp4> --prev <prev.mp4> --prev-last <frame>
        [--settle 10] [--reframe 14] [--sigma 3]
      Measures the camera (similarity of the background, every frame against bridge frame 0) and the velocity it
      arrives with (the 10 frames of prev up to --prev-last). The target camera carries that velocity on, comes to
      rest by frame --settle, holds, and from --reframe moves to the bridge's last framing in one smooth move. Each
      frame is warped by the temporally smoothed difference (sigma in frames). The first and last frames stay
      untouched, so both seams keep their match. Edge pixels a warp opens are taken from the frame itself.

  python3 bridge_retime.py join <prev.mp4> <prev_last_kept> <bridge.mp4> <bridge_first_kept> <out.mp4> [--lift g0 g1]
      Writes one optical-flow in-between frame (halfway from prev_last_kept to bridge_first_kept), then the bridge from
      bridge_first_kept to its end. Use it when the last frames of prev or the first frames of the bridge must go out
      (C20: B07 897-898 and bridge 0-4, the eyes flicking to the camera). --lift multiplies the bridge's luma
      ((Y-16)*g+16) from g0 at its frame 0 to g1 at its last frame, to meet both neighbours' brightness.

Background mask: the top 140 rows, the left 60 px down to y 350, the right 70 px down to y 380 (480x854). Change BG in
the code for another layout: no person, no foreground shoulder. Check the result with the frame steps and the camera
path across both seams, as C20's check_v30.py did."""
import subprocess, sys, numpy as np, cv2
W, H = 480, 854; C = np.array([W / 2, H / 2])
BG = np.zeros((H, W), np.uint8); BG[:140, :] = 255; BG[:350, :60] = 255; BG[:380, 410:] = 255
def opt(name, default, cast=float):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
def read_yuv(path, sel=None):
    vf = ['-vf', f"select='{sel}',scale={W}:{H}", '-vsync', '0'] if sel else ['-vf', f'scale={W}:{H}']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *vf, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], capture_output=True).stdout
    fs = W * H * 3 // 2; out = []
    for i in range(len(raw) // fs):
        b = raw[i * fs:(i + 1) * fs]
        out.append([np.frombuffer(b[:W * H], np.uint8).reshape(H, W).astype(np.float32),
                    np.frombuffer(b[W * H:W * H * 5 // 4], np.uint8).reshape(H // 2, W // 2).astype(np.float32),
                    np.frombuffer(b[W * H * 5 // 4:], np.uint8).reshape(H // 2, W // 2).astype(np.float32)])
    return out
def write_yuv(frames, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                          '-c:v', 'libx264', '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                          '-color_trc', 'iec61966-2-1', '-color_range', 'tv', path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(b''.join(np.clip(np.round(x), 0, 255).astype(np.uint8).tobytes() for x in f))
    p.stdin.close(); p.wait()
def track(a, b):
    a8, b8 = a.astype(np.uint8), b.astype(np.uint8)
    p0 = cv2.goodFeaturesToTrack(a8, 600, 0.01, 6, mask=BG)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(a8, b8, p0, None, winSize=(31, 31), maxLevel=4); ok = st.ravel() == 1
    M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=1.5); return np.vstack([M, [0, 0, 1]])
def params(M):                                    # about the frame centre: log scale, angle, centre shift x, y
    s = np.hypot(M[0, 0], M[1, 0]); th = np.arctan2(M[1, 0], M[0, 0]); u = M[:2, :2] @ C + M[:2, 2] - C
    return np.array([np.log(s), th, u[0], u[1]])
def matrix(p):
    s, th = np.exp(p[0]), p[1]; R = s * np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    M = np.eye(3); M[:2, :2] = R; M[:2, 2] = C + p[2:] - R @ C; return M
def warp(img, M, size):
    w = cv2.warpAffine(img, M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)  # never 0: U/V 0 is green
    ok = cv2.warpAffine(np.full(img.shape, 255, np.uint8), M, size, flags=cv2.INTER_LINEAR, borderValue=0)
    ok = cv2.GaussianBlur(cv2.erode(ok, np.ones((3, 3), np.uint8)), (7, 7), 0).astype(np.float32) / 255
    return w * ok + img * (1 - ok)
def retime(src, dst):
    prev, last = opt('--prev', None, str), opt('--prev-last', None, int)
    if not prev or last is None: sys.exit('retime needs --prev <prev.mp4> --prev-last <frame>')
    K1, K2, SIG = opt('--settle', 10, int), opt('--reframe', 14, int), opt('--sigma', 3.0)
    F = read_yuv(src); n = len(F); j = np.arange(n)
    A = [np.eye(3)] + [track(F[0][0], F[i][0]) for i in range(1, n)]
    P = np.array([params(M) for M in A]); end = P[-1]
    Q = np.array([params(track(F[0][0], f[0])) for f in read_yuv(prev, f'between(n,{last - 9},{last})')])
    vin = np.polyfit(np.arange(-10, 0), Q, 1)[0]
    print('arriving: scale %+.3f%%/frame, shift (%+.2f, %+.2f) px/frame; bridge end: scale %.4f shift (%.1f, %.1f)' % (
        100 * vin[0], vin[2], vin[3], np.exp(end[0]), end[2], end[3]))
    T = np.zeros_like(P)
    for k in (0, 2, 3):
        jj = np.minimum(j, K1); settle = vin[k] * (jj - jj ** 2 / (2 * K1))
        u = np.clip((j - K2) / (n - 1 - K2), 0, 1); T[:, k] = settle + (end[k] - vin[k] * K1 / 2) * u * u * (3 - 2 * u)
    T[:, 1] = end[1] * j / (n - 1)
    Cp = T - P; Cp[0] = 0; Cp[-1] = 0
    g = np.exp(-0.5 * (np.arange(-12, 13) / SIG) ** 2); g /= g.sum()
    for k in range(4):
        sm = np.convolve(np.pad(Cp[:, k], 12, mode='reflect', reflect_type='odd'), g, mode='valid')
        Cp[:, k] = sm - (sm[0] + (sm[-1] - sm[0]) * j / (n - 1))
    out = []
    for i in range(n):
        if i in (0, n - 1): out.append(F[i]); continue
        M2 = (matrix(P[i] + Cp[i]) @ np.linalg.inv(matrix(P[i])))[:2]; Mc = M2.copy(); Mc[:, 2] /= 2
        out.append([warp(F[i][0], M2, (W, H)), warp(F[i][1], Mc, (W // 2, H // 2)), warp(F[i][2], Mc, (W // 2, H // 2))])
    write_yuv(out, dst)
    print('correction (zoom) by frame:', ' '.join('%.3f' % np.exp(c) for c in Cp[:, 0]))
def join(prev, pk, bridge, bk, dst):
    lift = [float(x) for x in sys.argv[sys.argv.index('--lift') + 1:sys.argv.index('--lift') + 3]] if '--lift' in sys.argv else None
    a = read_yuv(prev, f'eq(n,{pk})')[0]; B = read_yuv(bridge)
    if lift:
        for i, f in enumerate(B): f[0] = (f[0] - 16) * (lift[0] + (lift[1] - lift[0]) * i / (len(B) - 1)) + 16
    b = B[bk]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fab = dis.calc(a[0].astype(np.uint8), b[0].astype(np.uint8), None); fba = dis.calc(b[0].astype(np.uint8), a[0].astype(np.uint8), None)
    def mid(pa, pb, w, h):
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); sc = W / w
        fa = cv2.resize(fab, (w, h)) / sc; fb = cv2.resize(fba, (w, h)) / sc
        wa = cv2.remap(pa, X - 0.5 * fa[..., 0], Y - 0.5 * fa[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        wb = cv2.remap(pb, X - 0.5 * fb[..., 0], Y - 0.5 * fb[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return 0.5 * wa + 0.5 * wb
    m = [mid(a[0], b[0], W, H), mid(a[1], b[1], W // 2, H // 2), mid(a[2], b[2], W // 2, H // 2)]
    write_yuv([m] + B[bk:], dst)
    d = lambda x, y: np.abs(x - y).mean()
    print('steps: prev -> in-between %.2f, in-between -> bridge %.2f (direct %.2f); %d frames written' % (
        d(a[0], m[0]), d(m[0], b[0]), d(a[0], b[0]), 1 + len(B) - bk))
if __name__ == '__main__':
    a = [x for x in sys.argv[1:]]
    if len(a) >= 3 and a[0] == 'retime': retime(a[1], a[2])
    elif len(a) >= 6 and a[0] == 'join': join(a[1], int(a[2]), a[3], int(a[4]), a[5])
    else: sys.exit(__doc__)
