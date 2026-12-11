"""For paced clips: what is in every part that was cut out? Prints the level curve of each cut and the words (with
times) the recogniser hears around it in the un-subtitled source, with the words that fall inside the cut marked.
usage: pace_cutcheck.py S18 S20 ..."""
import json, subprocess, sys, warnings, numpy as np
warnings.filterwarnings('ignore')
from faster_whisper import WhisperModel
M = WhisperModel('medium', device='cpu', compute_type='int8'); SR = 16000
pm = json.load(open('tmp/edl/pace_map.json'))
for cid in sys.argv[1:]:
    segs = pm[cid + '_p']['segs']; src = f'tmp/{cid}_TV.mp4'
    x = np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',src,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,timeout=120).stdout,np.float32)
    h = 800; env = np.array([np.sqrt(np.mean(x[i:i+h].astype(float)**2)+1e-12) for i in range(0,len(x)-h,h)]); ref = np.percentile(env,95)
    for (a0,a1),(b0,b1) in zip(segs, segs[1:]):
        if b0 <= a1: continue
        t0, t1 = a1/24, b0/24; e = 20*np.log10(env[int(t0*20):max(int(t0*20)+1,int(t1*20))]/ref)
        if e.max() < -14: continue
        w0, w1 = max(0, t0-2.0), t1+2.0
        sg,_ = M.transcribe(x[int(w0*SR):int(w1*SR)], language='de', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        ws = [(w0+w.start, w0+w.end, w.word.strip()) for s in sg for w in (s.words or [])]
        txt = ' '.join((f"[[{w}]]" if (a < t1 and b > t0) else w) + f"({a:.2f}-{b:.2f})" for a,b,w in ws)
        print(f"{cid} cut {t0:.2f}-{t1:.2f} s, max {e.max():+.0f} dB | levels: {' '.join(f'{v:.0f}' for v in e)}\n     {txt[:420]}", flush=True)
