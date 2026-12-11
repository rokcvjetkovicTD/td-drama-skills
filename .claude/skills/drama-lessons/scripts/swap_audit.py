"""Audit of word swaps: does every swapped stretch still sit at the speaker's own pitch?
Compares the best raw of a clip with the unswapped raw of the same take, finds the stretches that were replaced and
prints the pitch of the swap, of the original voice at that place and of the words around it. More than about 10
percent off is heard as another voice (lessons L134, L142): rebuild that word from the speaker's own sounds.
usage (from the ad folder): swap_audit.py <swapped raw.mp4> <original raw.mp4> [...pairs]"""
import subprocess, sys, numpy as np
SR = 16000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
def f0(x):
    out = []; w = 640
    for i in range(0, len(x) - w, 160):
        s = x[i:i + w]
        if np.sqrt((s ** 2).mean()) < 0.008: continue
        s = s - s.mean(); c = np.correlate(s, s, 'full')[w - 1:]; lo = SR // 350; hi = SR // 90; k = lo + np.argmax(c[lo:hi])
        if c[k] > 0.45 * c[0]: out.append(SR / k)
    return float(np.median(out)) if len(out) > 3 else None
for sw, og in zip(sys.argv[1::2], sys.argv[2::2]):
    a = load(sw); b = load(og); n = min(len(a), len(b)); a, b = a[:n], b[:n]; w = int(0.05 * SR); reg = []
    for i in range(0, n - w, w):
        ro = np.sqrt((b[i:i + w] ** 2).mean()); rs = np.sqrt((a[i:i + w] ** 2).mean()); rd = np.sqrt(((a[i:i + w] - b[i:i + w]) ** 2).mean())
        if max(ro, rs) > 0.01 and rd > 0.6 * max(ro, rs):
            t = i / SR
            if reg and t - reg[-1][1] < 0.15: reg[-1][1] = t + 0.05
            else: reg.append([t, t + 0.05])
    print(sw)
    for t0, t1 in reg:
        if t1 - t0 < 0.15: continue
        fs = f0(a[int(t0 * SR):int(t1 * SR)]); fo = f0(b[int(t0 * SR):int(t1 * SR)])
        ctx = f0(np.concatenate([a[max(0, int((t0 - 0.8) * SR)):int(t0 * SR)], a[int(t1 * SR):int((t1 + 0.8) * SR)]]))
        off = fs and fo and abs(fs / fo - 1) > 0.10
        print(f"   {t0:6.1f}-{t1:5.1f} s  swap {fs and round(fs)} Hz | original there {fo and round(fo)} | around {ctx and round(ctx)}" + ("   <- another pitch" if off else ""))
