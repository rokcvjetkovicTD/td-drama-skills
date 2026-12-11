"""Phone voice for characters only heard through a phone: 350-3400 Hz band-pass (4th order) on their lines.
  python3 phone_filter.py takes/<id>.mp3 takes/<id>.mp3.align.json "Michael" out.mp3
Run take_align.py first. Several names: "Michael,Lena"."""
import json, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
if len(sys.argv) < 5: print(__doc__); raise SystemExit(1)
from common import lines, load_audio
take, al, names, out = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4]
SR = 44100; L = lines(); A = json.load(open(al)); x = load_audio(take, SR)
sos = butter(4, [350, 3400], btype='band', fs=SR, output='sos')
for n, (s, e, c) in A.items():
    if s is None or L[int(n)]['name'] not in names: continue
    i0, i1 = max(0, int((s - 0.15) * SR)), int((e + 0.3) * SR)
    x[i0:i1] = np.clip(sosfilt(sos, x[i0:i1]) * 1.6, -1, 1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', out], input=x.tobytes(), check=True)
print("phone filter on", names, "->", out)
