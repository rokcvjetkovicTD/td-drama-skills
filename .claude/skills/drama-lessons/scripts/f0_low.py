"""Median pitch of a span by autocorrelation inside a given range (for low male voices the usual estimate jumps an octave).
usage: f0_low.py <lo Hz> <hi Hz> <file> <t0-t1> [<file> <t0-t1> ...]"""
import sys, subprocess, numpy as np
lo, hi = float(sys.argv[1]), float(sys.argv[2]); SR = 16000
for f, w in zip(sys.argv[3::2], sys.argv[4::2]):
    a, b = [float(v) for v in w.split('-')]
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-to',str(b),'-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
    n = int(0.05*SR); out = []
    for i in range(0, len(x)-n, n//4):
        s = x[i:i+n]*np.hanning(n)
        if np.sqrt(np.mean(s**2)) < 0.01: continue
        r = np.correlate(s, s, 'full')[n-1:]; r /= r[0] + 1e-12
        l0, l1 = int(SR/hi), int(SR/lo); k = l0 + int(np.argmax(r[l0:l1]))
        if r[k] > 0.45: out.append(SR/k)
    print(f"{f} {w}: median {np.median(out):.0f} Hz over {len(out)} frames" if out else f"{f} {w}: no voiced frames")
