"""Sound profile of a stretch of speech in 20 ms steps: level, spectral centroid, voicing and pitch.
Use it on the vocal stem (demucs vocals.wav) to find the exact sounds of a wrong word and clean donor sounds of the
same speaker for phoneme_fix.py: a fricative (f, s, ch) is unvoiced with a high centroid; a plain 'a' has a centroid of
about 550 to 800 Hz, an 'i' or a nasal about 200 to 450 Hz; a glide shows as the centroid moving.
usage: sound_profile.py <audio or video file> <t0> <t1> [<t0> <t1> ...]"""
import subprocess, sys, numpy as np
SR = 16000
f = sys.argv[1]
x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
for a, b in zip(sys.argv[2::2], sys.argv[3::2]):
    print(f"-- {a} to {b}\n  t      dB  centroid  voicing   f0"); t = float(a)
    while t < float(b):
        i = int(t * SR); s = x[i:i + 320]; e = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        S = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fr = np.fft.rfftfreq(len(s), 1 / SR); cen = (S * fr).sum() / (S.sum() + 1e-12)
        w = x[i:i + 640] - x[i:i + 640].mean(); c = np.correlate(w, w, 'full')[639:]; lo = SR // 350; hi = SR // 90; k = lo + np.argmax(c[lo:hi])
        print(f"{t:7.2f} {e:5.0f} {cen:8.0f} {c[k] / (c[0] + 1e-12):8.2f} {SR / k:5.0f}"); t += 0.02
