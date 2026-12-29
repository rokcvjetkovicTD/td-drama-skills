#!/usr/bin/env python3
"""skip_smooth.py <clip.mp4> [<clip.mp4> ...] [--every 24] [--jobs 4] [--sheet sheet.jpg]
skip_smooth.py --check <clip.mp4> [...]      only looks: one line `WARN jumps` for a clip that still has the pattern, nothing written
                                             (finish_wan.sh runs it on every raw clip it is given, 2026-12-29)
Takes the small jumps out of HappyWan clips and writes <clip>_smooth.mp4 next to each: same number of frames, same length,
same sound, so frame numbers, lip sync and a build made from the clips stay as they are.
HappyWan leaves one frame a second out (the step into raw frames 24, 48, 72 ... is double; a few clips: every 20). Around
each such step the two frames there are made anew so that the movement runs evenly. Run it on the raw clip right after the
generation, before the cut: no captions yet, and every clip still has one phase. A clip without the pattern is left alone.
How a new frame is made: its place is the optical flow between the two real frames times the share of the way (RIFE alone
leaves movements under 6 px almost where they were: 7% of the way instead of 17%), its texture the nearest real frame.
RIFE 4.25 lite (ONNX, MIT, 22 MB, fetched once from Hugging Face) only where that flow does not hold: uncovered parts and
hands too fast to follow, and there never further than a sixth of the way from a real frame (further out a hand turns
transparent). Still parts keep the real frame's own bytes. About 1 s a place with 4 jobs.
Look at --sheet before using the clip: per place the real frame before, the two new ones, the real frame after."""
import argparse, hashlib, json, os, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
RIFE = os.path.expanduser('~/.cache/td-drama/rife_v425lite.onnx'); SHA = '702802d0862ab78f2d72133c6bc3768e7e89b81756f7cd51d1055a2fe3d06577'
URL = 'https://huggingface.co/t9749/rife-4.25-lite-onnx/resolve/main/rife_v425lite.onnx'
LK = dict(winSize=(21, 21), maxLevel=4, criteria=(3, 40, .003)); G = {}

def model():
    """path of the RIFE model, fetched when missing; None when it cannot be had (then fast parts stay as in the real frame)"""
    try:
        import onnxruntime  # noqa: F401
        if not os.path.exists(RIFE):
            os.makedirs(os.path.dirname(RIFE), exist_ok=True); b = urllib.request.urlopen(URL, timeout=60).read()
            if hashlib.sha256(b).hexdigest() != SHA: raise ValueError('the file is not the one that was tested')
            open(RIFE, 'wb').write(b)
        return RIFE
    except Exception as e:
        print(f'WARN no RIFE ({e}): parts too fast to follow stay as in the nearest real frame (pip install onnxruntime)'); return None

def setup(path, w, h, rife):
    """per worker: the clip as raw yuv420p on disk, the pixel grid, the flow, RIFE"""
    cv2.setNumThreads(1); fs = w * h * 3 // 2; f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(0); f.setGradientDescentIterations(25); f.setVariationalRefinementIterations(5)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); G.update(F=np.memmap(path, np.uint8, 'r').reshape(-1, fs), w=w, h=h, xx=xx, yy=yy, flow=f, quick=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM), sess=None)
    if rife:
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = o.inter_op_num_threads = 1; G['sess'] = ort.InferenceSession(rife, o, providers=['CPUExecutionProvider'])

def Y(n): return np.ascontiguousarray(G['F'][n][:G['w'] * G['h']]).reshape(G['h'], G['w'])
def rgb(b):
    w, h = G['w'], G['h']; y = (b[:w * h].reshape(h, w).astype(np.float32) - 16) * 1.164383; n = w * h // 4
    u, v = (np.repeat(np.repeat(b[w * h + k * n:w * h + (k + 1) * n].reshape(h // 2, w // 2), 2, 0), 2, 1).astype(np.float32) - 128 for k in (0, 1))
    return np.stack([y + 1.596027 * v, y - .391762 * u - .812968 * v, y + 2.017232 * u], -1)
def yuv(x):
    w, h = G['w'], G['h']; r, g, b = x[..., 0], x[..., 1], x[..., 2]; half = lambda c: c.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    return 16 + .256788 * r + .504129 * g + .097906 * b, half(128 - .148223 * r - .290993 * g + .439216 * b), half(128 + .439216 * r - .367788 * g - .071427 * b)
def gray(x): return np.clip(x @ np.float32([.299, .587, .114]), 0, 255).astype(np.uint8)
def med(f): return np.dstack([cv2.medianBlur(f[..., k], 5) for k in (0, 1)])
def move(x, g, how=cv2.INTER_LINEAR): return cv2.remap(x, G['xx'] + g[..., 0], G['yy'] + g[..., 1], how, borderMode=cv2.BORDER_REPLICATE)
def back(f, t):
    """from the wanted moment back to the frame the flow f starts from"""
    g = -t * f
    for _ in range(6): g = -t * move(f, g)
    return g
def rife(a, b, t):
    w, h = G['w'], G['h']; px, py = -w % 64, -h % 64; pad = lambda x: (cv2.copyMakeBorder(np.clip(x, 0, 255), py // 2, py - py // 2, px // 2, px - px // 2, cv2.BORDER_REPLICATE).transpose(2, 0, 1)[None] / 255).astype(np.float32)
    r = G['sess'].run(None, {'img0': pad(a), 'img1': pad(b), 'timestep': np.full((1, 1, 1, 1), t, np.float32)})[0][0]; return np.clip(r[:, py // 2:py // 2 + h, px // 2:px // 2 + w].transpose(1, 2, 0) * 255, 0, 255)

def make(p, t):
    """the frame at t (0..1) between the real frames p['i'] and p['i'] + 1, and the share of it that is RIFE's own pixels"""
    w, h = G['w'], G['h']; gA, gB = back(p['fa'], t), back(p['fb'], 1 - t); mA, mB = move(p['a'], gA, cv2.INTER_LANCZOS4), move(p['b'], gB, cv2.INTER_LANCZOS4); first = t <= .5
    g, f, r_, main, oth, src, s = (gA, p['fa'], p['fb'], mA, mB, p['a'], G['F'][p['i']]) if first else (gB, p['fb'], p['fa'], mB, mA, p['b'], G['F'][p['i'] + 1])
    f0 = move(f, g); again = cv2.remap(r_, G['xx'] + g[..., 0] + f0[..., 0], G['yy'] + g[..., 1] + f0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); c = np.hypot(*(f0 + again).transpose(2, 0, 1))      # there and back again
    e = cv2.GaussianBlur(np.abs(main - oth).max(-1), (0, 0), 1.2); k = np.clip(2 - c / (.5 + .06 * np.hypot(f0[..., 0], f0[..., 1])), 0, 1) * np.clip(2 - e / 10, 0, 1)
    k = cv2.GaussianBlur(cv2.erode(k.astype(np.float32), np.ones((3, 3))), (0, 0), 1.5)[..., None]; out, only = main, 0.
    if (k < .98).mean() > 2e-4:
        if G['sess']:
            r = rife(p['a'], p['b'], t); mv = move(src, med(G['quick'].calc(gray(r), gray(src), None)), cv2.INTER_LANCZOS4); z = cv2.GaussianBlur(np.abs(mv - r).max(-1), (0, 0), 1.2)
            q = cv2.GaussianBlur(np.clip(1 - (z - 7) / 9, 0, 1).astype(np.float32), (0, 0), 1.5)[..., None]; only = float(((1 - k) * (1 - q)).mean()); fill = mv * q + r * (1 - q)
        else: fill = src
        out = main * k + fill * (1 - k)
    out = np.clip(out, 0, 255); still = cv2.erode((cv2.blur(np.hypot(g[..., 0], g[..., 1]), (7, 7)) < .06).astype(np.uint8), np.ones((5, 5))) & (cv2.blur(np.abs(out - src).max(-1), (5, 5)) < 5).astype(np.uint8)
    m = cv2.GaussianBlur(still.astype(np.float32), (0, 0), 1); m[still > 0] = 1; mc = m.reshape(h // 2, 2, w // 2, 2).max((1, 3)); o = np.empty(w * h * 3 // 2, np.uint8); n = w * h // 4; y, u, v = yuv(out)
    o[:w * h] = (y * (1 - m) + s[:w * h].reshape(h, w) * m).round().clip(16, 235).ravel()
    for i, c in enumerate((u, v)): o[w * h + i * n:w * h + (i + 1) * n] = (c * (1 - mc) + s[w * h + i * n:w * h + (i + 1) * n].reshape(h // 2, w // 2) * mc).round().clip(16, 240).ravel()
    return o, only

def tracks(n, a, b):
    """points of frame n-1 through the double step into n: d, and their steps before and after it, as far as the shot a..b goes"""
    A, B = Y(n - 1), Y(n); p = cv2.goodFeaturesToTrack(A, 500, .008, 7)
    if p is None: return {}
    go = lambda x, y, p: cv2.calcOpticalFlowPyrLK(x, y, p, None, **LK)[:2]; q, s = go(A, B, p); r, s2 = go(B, A, q); ok = (s & s2).ravel().astype(bool) & (np.hypot(*(r - p)[:, 0].T) < .7); v = {'d': q - p}
    if n - 2 >= a:
        u, s = go(A, Y(n - 2), p); v['before'] = p - u; ok &= s.ravel() == 1
        if n - 3 >= a: z, s = go(Y(n - 2), Y(n - 3), u); v['before2'] = u - z; ok &= s.ravel() == 1
    if n + 1 <= b:
        u, s = go(B, Y(n + 1), q); v['after'] = u - q; ok &= s.ravel() == 1
        if n + 2 <= b: z, s = go(Y(n + 1), Y(n + 2), u); v['after2'] = z - u; ok &= s.ravel() == 1
    return {k: x[ok, 0].astype(np.float64) for k, x in v.items()}
def double(v):
    """does this step look double: 8 or more points move over a third more than in the steps next to it"""
    if 'before' not in v or 'after' not in v or len(v['d']) < 15: return None
    L = [np.hypot(*v[k].T) for k in ('d', 'before', 'after')]; return bool(((L[0] > 1) & (L[0] > 1.35 * np.maximum(L[1], L[2]) + .3)).sum() >= 8)
def when(v):
    """the two moments in the gap that make the steps run most evenly; for an even movement 1/6 and 5/6"""
    if 'before' not in v or 'after' not in v: return 1 / 6, 5 / 6
    L = np.hypot(*v['d'].T); go = (L > .8) & (L < 80); v = {k: x[go] for k, x in v.items()}; d = v['d']
    if len(d) < 8: return 1 / 6, 5 / 6
    z = np.zeros_like(d); R = [(-2 * d, d, -v['before']), (d, -2 * d, v['after'] + d), (.5 * d, z, -d / 12), (z, .5 * d, -d * 5 / 12)]
    if 'before2' in v: R.append((d, z, v['before'] - v['before2']))
    if 'after2' in v: R.append((z, d, v['after2'] - v['after'] - d))
    w = 1 / (np.hypot(*d.T) + 2)[:, None] ** .5; M = np.concatenate([np.stack([(x * w).ravel(), (y * w).ravel()], 1) for x, y, _ in R]); x = np.linalg.lstsq(M, -np.concatenate([(k * w).ravel() for *_, k in R]), rcond=None)[0]
    return float(np.clip(x[0], .06, .3)), float(np.clip(x[1], .7, .94))
def looks(j): return double(tracks(*j))
def place(j):
    """the new frames of the double step into n, in the shot a..b"""
    n, a, b = j; v = tracks(n, a, b); A, B = Y(n - 1), Y(n); p = dict(i=n - 1, a=rgb(G['F'][n - 1]), b=rgb(G['F'][n]), fa=med(G['flow'].calc(A, B, None)), fb=med(G['flow'].calc(B, A, None)))
    if n - 1 == a or n == b:                                                            # right at a cut: one frame, so that the step equals the one next to it
        first = n - 1 == a; k = v.get('after' if first else 'before'); t = .5
        if k is not None and len(k) >= 8: d = v['d']; w = 1 / (np.hypot(*d.T) + 2)[:, None]; q = (d * d * w).sum(); r = ((d * k * w).sum() + .15 * q) / (1.3 * q + 1e-6); t = float(np.clip(1 - r if first else r, .3, .7))
        o, only = make(p, t); return n, [(n - 1 if first else n, o)] if only <= .0015 else [], only > .0015
    R = [make(p, t) for t in when(v)]; fast = max(x[1] for x in R) > .0015
    if fast: R = [make(p, t) for t in (1 / 6, 5 / 6)]
    return n, [(n - 1, R[0][0]), (n, R[1][0])], fast

def clip(path, o, model_):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,color_space', '-of', 'json', path], capture_output=True, text=True, check=True).stdout)['streams'][0]; w, h = s['width'], s['height']
    if w % 2 or h % 2: sys.exit(f'FAIL {path}: odd size {w}x{h}')
    out = os.path.splitext(path)[0] + '_smooth.mp4'
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as tmp:
        raw = tmp + '/raw.yuv'; subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', raw], check=True); F = np.memmap(raw, np.uint8, 'r').reshape(-1, w * h * 3 // 2); N = len(F)
        S = np.stack([cv2.resize(np.ascontiguousarray(f[:w * h]).reshape(h, w), (30, 53), interpolation=cv2.INTER_AREA) for f in F]).astype(np.int16); cuts = [0] + [int(i) + 1 for i in np.where(np.abs(np.diff(S, axis=0)).mean((1, 2)) > 13)[0]] + [N]; shot = lambda n: next((a, b - 1) for a, b in zip(cuts, cuts[1:]) if a <= n < b)
        J = lambda p, off: [(n, *shot(n)) for n in range(p + off, N - 1, p) if n not in cuts]
        with ProcessPoolExecutor(o.jobs, initializer=setup, initargs=(raw, w, h, model_)) as ex:
            rate = {}
            for p in ([o.every] if o.every else [24, 20]):                              # share of double steps at the model's places and halfway between them
                a, b = ([x for x in ex.map(looks, J(p, off)) if x is not None] for off in (0, p // 2)); rate[p] = (np.mean(a) if a else 0, np.mean(b) if b else 0, len(a))
            p = max(rate, key=lambda k: rate[k][0] - rate[k][1]); hit, ctl, n = rate[p]
            if o.check:
                if hit >= .3 and hit >= ctl + .25: print(f'WARN jumps  {path}: {hit:.0%} of {n} steps into every {p}th frame are double (HappyWan left a frame a second out; seen where a hand, a head or the camera moves just then): python3 skip_smooth.py {path} --sheet tmp/skips.jpg, look at the sheet, then finish and cut {os.path.splitext(path)[0]}_smooth.mp4 (standing step 7)')
                return
            print(f'{path}: {N} frames, {len(cuts) - 2} cut(s); every {p}: {hit:.0%} of {n} steps double, {ctl:.0%} halfway between')
            if not o.every and (hit < .3 or hit < ctl + .25): print('  no regular jumps found (or nothing moves): left alone. --every 24 forces it'); return
            R = list(ex.map(place, J(p, 0))); new = {m: f for _, fs, _ in R for m, f in fs}
        enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{w}x{h}', '-r', s['r_frame_rate'], '-i', '-', '-i', path, '-map', '0:v', '-map', '1:a?', *(['-vf', 'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'] if s.get('color_space', 'unknown') in ('unknown', 'bt709') else []), '-c:v', 'libx264', '-crf', '8', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for i in range(N): enc.stdin.write((new[i] if i in new else F[i]).tobytes())
        enc.stdin.close()
        if enc.wait(): sys.exit(f'FAIL {out}')
        print(f'  {len(R)} places, {len(new)} frames made anew, {sum(f for *_, f in R)} too fast to follow -> {out}')
        if o.sheet and R:
            G.update(w=w, h=h); im = lambda b: cv2.resize(np.clip(rgb(b), 0, 255).astype(np.uint8)[..., ::-1], (180, 180 * h // w)); T = []
            for n, fs, _ in R: d = dict(fs); c = np.hstack([im(F[n - 1])] + [im(d.get(m, F[m])) for m in (n - 1, n)] + [im(F[n])]); cv2.putText(c, str(n), (4, 18), 0, .55, (255, 255, 255), 2); T.append(c)
            T += [np.zeros_like(T[0])] * (len(T) % 2); f = o.sheet if len(o.clips) == 1 else os.path.splitext(o.sheet)[0] + '_' + os.path.splitext(os.path.basename(path))[0] + '.jpg'; cv2.imwrite(f, np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)]), [1, 88]); print('  sheet:', f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('clips', nargs='+'); ap.add_argument('--every', type=int); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--sheet'); ap.add_argument('--check', action='store_true'); o = ap.parse_args(); m = None if o.check else model()
    for c in o.clips: clip(c, o, m)
