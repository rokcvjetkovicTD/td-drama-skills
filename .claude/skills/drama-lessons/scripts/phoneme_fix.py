"""Repair ONE sound inside a word with the speaker's own sound from the same clip (pitch, tone and loudness of the
word stay the original). usage: phoneme_fix.py <src.mp4> <out.mp4> <stems dir with vocals.wav / no_vocals.wav of src>
   "<t0>,<t1>,<d0>,<d1>[,gain_db]" ...   t0-t1 = the wrong sound in the clip, d0-d1 = the donor sound (same speaker)."""
import sys, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
src, out, stems = sys.argv[1:4]
orig = load(src); voc = load(f'{stems}/vocals.wav'); bed = load(f'{stems}/no_vocals.wav')
n = min(len(orig), len(voc), len(bed)); orig, voc, bed = orig[:n], voc[:n], bed[:n]; res = orig.copy()
for spec in sys.argv[4:]:
    p = [float(x) for x in spec.split(',')]; t0, t1, d0, d1 = p[:4]; g = 10 ** ((p[4] if len(p) > 4 else 0) / 20)
    L = int((t1 - t0) * SR); i0 = int(t0 * SR); j0 = int(d0 * SR); Ld = int((d1 - d0) * SR)
    don = voc[j0:j0 + Ld] * g
    if Ld < L:                                   # too short: repeat the middle of the donor with crossfades
        mid = don[Ld // 4: 3 * Ld // 4]; k = int(0.008 * SR); parts = [don[:3 * Ld // 4]]
        while sum(len(x) for x in parts) < L + 2 * k: parts.append(mid)
        y = parts[0]
        for x in parts[1:]:
            f = np.linspace(0, 1, k); y = np.concatenate([y[:-k], y[-k:] * (1 - f) + x[:k] * f, x[k:]])
        don = np.concatenate([y[:L - Ld // 4], don[-(Ld // 4):]])[:L] if L > Ld // 4 else y[:L]
    don = don[:L]
    patch = bed[i0:i0 + L] + don
    k = int(0.010 * SR); f = np.ones(L); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k)
    res[i0:i0 + L] = res[i0:i0 + L] * (1 - f) + patch * f
    print(f"  sound replaced at {t0:.3f}-{t1:.3f}s with the speaker's own sound from {d0:.3f}-{d1:.3f}s ({(p[4] if len(p)>4 else 0):+.1f} dB)")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-i',src,'-map','1:v','-map','0:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest',out], input=res.tobytes(), check=True)
