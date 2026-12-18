"""Insert a short word of the approved take into a SILENT gap of a clip (a word the model left out).
The word is matched to the speaker's voice in the clip: a voice EQ from the same lines (as patch_match.py), the level
from the ratio word/neighbour in the take applied to the neighbour in the clip, pitch untouched unless given.
usage: insert_word.py <src.mp4> <out.mp4> <take.mp3> <t_insert> <r0> <r1> --voice "<clip ranges>|<take ranges>" --level "<clip neighbour a-b>|<take neighbour a-b>" [--pitch ratio]

R27 (editor 2026-12-16): only for speech whose mouth is not on screen (voice-over with closed lips, a speaker with
the back to the camera, a line under a listening shot); never over a generated mouth."""
import subprocess, sys, numpy as np
SR = 48000
def load(f, a=None, b=None, sr=SR):
    cmd = ['ffmpeg','-v','error'] + (['-ss',str(a),'-to',str(b)] if a is not None else []) + ['-i',f,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).astype(np.float64)
def ranges(s): return [tuple(float(x) for x in r.split('-')) for r in s.split(',')]
def welch_db(x, n=4096):
    w = np.hanning(n); acc = [np.abs(np.fft.rfft(x[i:i+n]*w))**2 for i in range(0, len(x)-n, n//2) if np.sqrt(np.mean(x[i:i+n]**2)) >= 0.004]
    return 10*np.log10(np.mean(acc, axis=0) + 1e-12)
def smooth_log(freq, db, frac=1/3):
    out = np.empty_like(db)
    for i, f in enumerate(freq):
        if f <= 0: out[i] = db[1]; continue
        m = (freq >= f*2**(-frac/2)) & (freq <= f*2**(frac/2)); out[i] = db[m].mean()
    return out
rms = lambda v: np.sqrt(np.mean(v**2)) + 1e-9
src, out, take, t_ins, r0, r1 = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
opt = dict(zip(sys.argv[7::2], sys.argv[8::2]))
cr, rr = opt['--voice'].split('|'); clipv = np.concatenate([load(src, a, b) for a, b in ranges(cr)]); refv = np.concatenate([load(take, a, b) for a, b in ranges(rr)])
freq = np.fft.rfftfreq(4096, 1/SR); d = smooth_log(freq, welch_db(clipv) - welch_db(refv)); d -= d[(freq >= 200) & (freq <= 2000)].mean(); d = np.clip(d, -14, 8)
seg = load(take, r0, r1); raw_word_rms = rms(seg)
pad = np.concatenate([np.zeros(2048), seg, np.zeros(2048)]); seg = np.fft.irfft(np.fft.rfft(pad) * 10**(np.interp(np.fft.rfftfreq(len(pad), 1/SR), freq, d)/20), len(pad))[2048:2048+len(seg)]
if '--pitch' in opt and abs(float(opt['--pitch']) - 1) > 0.01:
    seg = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-af',f"rubberband=pitch={float(opt['--pitch']):.4f}",'-f','f64le','-'], input=seg.tobytes(), capture_output=True).stdout, np.float64)
(ca, cb), = ranges(opt['--level'].split('|')[0]); (ta, tb), = ranges(opt['--level'].split('|')[1])
target = rms(load(src, ca, cb)) * raw_word_rms / rms(load(take, ta, tb)); seg = seg * target / rms(seg)
k = int(0.012*SR); f = np.ones(len(seg)); f[:k] = np.linspace(0, 1, k); f[-k:] = np.linspace(1, 0, k); seg *= f
full = load(src); i0 = int(t_ins*SR); gap_db = 20*np.log10(rms(full[i0:i0+len(seg)])); full[i0:i0+len(seg)] += seg
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-i',src,'-map','1:v','-map','0:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out], input=full.tobytes(), check=True)
print(f"inserted {r1-r0:.2f} s at {t_ins:.2f} s; the gap was at {gap_db:.0f} dB; word level {20*np.log10(target):.1f} dB; EQ 500 Hz {np.interp(500,freq,d):+.1f}, 4 kHz {np.interp(4000,freq,d):+.1f} dB")
