"""One-word swap: replace only the wrongly spoken words (from <clip>.qa.json) with the same words from the ElevenLabs
reference. Everything else keeps Seedance's own sound. The swapped words get Seedance's background underneath,
are matched in length and loudness, and crossfaded in. usage: python3 wordpatch.py raw.mp4 qa.json reference.mp3 first last out.mp4"""
import json, subprocess, sys, re, os, numpy as np
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
from common import lines, nw, LANG, TMP
raw, qaf, ref, a, b, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
SR = 48000
errs = json.load(open(qaf))
if not errs: subprocess.run(['cp', raw, out]); print("nothing to patch"); sys.exit()
META = lines()
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout, np.float32).astype(np.float64)
S = [nw(w) for n in range(a, b + 1) for w in META[n]['text'].split() if nw(w)]
# word times of the script words in the reference
M = WhisperModel('medium', device='cpu', compute_type='int8')
refa = load(ref)
segs, _ = M.transcribe(refa[::3].astype(np.float32), language=LANG, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
W = [(nw(w.word), w.start, w.end) for s in segs for w in s.words if nw(w.word)]
sm = SequenceMatcher(None, S, [w[0] for w in W], autojunk=False); mt = {}
for bl in sm.get_matching_blocks():
    for k in range(bl.size): mt[bl.a + k] = bl.b + k
# Seedance background under the patch
tmp = os.path.join(TMP, f'wp_{os.getpid()}'); os.makedirs(tmp, exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-vn','-ac','2','-ar','44100',f'{tmp}/s.wav'], check=True)
subprocess.run(['python3','-m','demucs','--two-stems=vocals','-n','htdemucs','-o',tmp,f'{tmp}/s.wav'], capture_output=True, check=True)
orig = load(raw); bed = load(f'{tmp}/htdemucs/s/no_vocals.wav'); voc = load(f'{tmp}/htdemucs/s/vocals.wav')
n = min(len(orig), len(bed), len(voc)); orig, bed, voc = orig[:n], bed[:n], voc[:n]
res = orig.copy()
for e in errs:
    idx = [i for i in range(e['i1'], e['i2']) if i in mt]
    if not idx: print("  cannot find in reference:", e['script']); continue
    r0, r1 = W[mt[idx[0]]][1] - 0.03, W[mt[idx[-1]]][2] + 0.05
    c0, c1 = e['t0'] - e.get('pre', float(os.environ.get('PRE', '0.04'))), e['t1'] + e.get('post', float(os.environ.get('POST', '0.06')))
    seg = refa[int(r0 * SR):int(r1 * SR)]
    if (c1 - c0) / (r1 - r0) < 0.9:                        # room in the following pause? let the word run at natural speed
        rmsv = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
        speech = rmsv(voc[int(c0 * SR):int(c1 * SR)])
        want = c0 + (r1 - r0) * 0.95; t = c1
        while t < want and rmsv(voc[int(t * SR):int((t + 0.05) * SR)]) < 0.25 * speech: t += 0.05
        c1 = min(t, want)
    ratio = min(1.4, max(0.7, (c1 - c0) / (r1 - r0)))
    if abs(ratio - 1) > 0.02:
        seg = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={1/ratio:.4f}','-f','f64le','-'],input=seg.tobytes(),capture_output=True).stdout, np.float64)
    i0 = int(c0 * SR); L = min(len(seg), n - i0); seg = seg[:L]
    rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
    seg = seg * rms(voc[i0:i0 + L]) / rms(seg)                  # same loudness as Seedance's voice there
    patch = bed[i0:i0 + L] + seg
    f = np.ones(L); k = min(int(0.03 * SR), L // 3); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k)
    res[i0:i0 + L] = res[i0:i0 + L] * (1 - f) + patch * f
    print(f"  swapped '{e['heard']}' -> '{e['script']}' at {c0:.2f}-{c0 + L / SR:.2f}s (fit x{ratio:.2f})")
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-i',raw,'-map','1:v','-map','0:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out], input=res.tobytes(), check=True)
print("written", out)
