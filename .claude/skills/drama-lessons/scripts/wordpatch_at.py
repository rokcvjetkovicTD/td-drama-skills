"""Word swap at given times: the same method as drama-ad's wordpatch.py (Seedance background under the patch, length
and loudness matched, crossfaded), for words wordpatch cannot find in the reference because the recogniser reads them
differently there too (compound words such as 'Mahlzeitenersatz-Shakes', loanwords such as 'Taillentrainer').
Find the times yourself (transcribe both files with word timestamps), then run from the ad folder:
    python3 wordpatch_at.py raw.mp4 reference.mp3 out.mp4 "<t0>,<t1>,<r0>,<r1>[,label]" ["..."]
t0-t1 = the wrong word in the clip, r0-r1 = the right word in the reference (seconds, word edges).

R27 (editor 2026-12-16): only for speech whose mouth is not on screen (voice-over with closed lips, a speaker with
the back to the camera, a line under a listening shot); never over a generated mouth."""
import subprocess, sys, os, tempfile, numpy as np
raw, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
tmp = tempfile.mkdtemp(prefix='wpat_')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-vn', '-ac', '2', '-ar', '44100', f'{tmp}/s.wav'], check=True)
subprocess.run(['python3', '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o', tmp, f'{tmp}/s.wav'], capture_output=True, check=True)
orig = load(raw); bed = load(f'{tmp}/htdemucs/s/no_vocals.wav'); voc = load(f'{tmp}/htdemucs/s/vocals.wav'); refa = load(ref)
n = min(len(orig), len(bed), len(voc)); orig, bed, voc = orig[:n], bed[:n], voc[:n]; res = orig.copy()
rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
for spec in sys.argv[4:]:
    p = spec.split(','); t0, t1, r0, r1 = map(float, p[:4]); label = p[4] if len(p) > 4 else ''
    c0, c1 = t0 - 0.04, t1 + 0.06; r0, r1 = r0 - 0.03, r1 + 0.05
    seg = refa[int(r0 * SR):int(r1 * SR)]
    ratio = min(1.4, max(0.7, (c1 - c0) / (r1 - r0)))
    if abs(ratio - 1) > 0.02:
        seg = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={1 / ratio:.4f}', '-f', 'f64le', '-'], input=seg.tobytes(), capture_output=True).stdout, np.float64)
    i0 = int(c0 * SR); L = min(len(seg), n - i0); seg = seg[:L]
    seg = seg * rms(voc[i0:i0 + L]) / rms(seg)
    patch = bed[i0:i0 + L] + seg
    f = np.ones(L); k = min(int(0.03 * SR), L // 3); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k)
    res[i0:i0 + L] = res[i0:i0 + L] * (1 - f) + patch * f
    print(f"  swapped {label} at {c0:.2f}-{c0 + L / SR:.2f}s (fit x{ratio:.2f})")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-i', raw, '-map', '1:v', '-map', '0:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], input=res.tobytes(), check=True)
print("written", out)
