"""Speech gate: compare what the clip says with the script, ignoring words the recogniser also gets 'wrong' on the clean
ElevenLabs reference (those are recogniser mistakes, not Seedance mistakes). Writes <clip>.qa.json with real errors.
usage: python3 qa_gate.py clip.mp4 reference.mp3 first last"""
import json, subprocess, sys, re, numpy as np
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
from common import lines, nw, LANG
clip, ref, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
META = lines()
M = WhisperModel('medium', device='cpu', compute_type='int8')
S = [(nw(w), n) for n in range(a, b + 1) for w in META[n]['text'].split() if nw(w)]
def diffs(f):
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout, np.float32)
    segs, _ = M.transcribe(x, language=LANG, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    W = [(nw(w.word), w.start, w.end, w.probability) for s in segs for w in s.words if nw(w.word)]
    sm = SequenceMatcher(None, [s[0] for s in S], [w[0] for w in W], autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':                       # right word, but is it clear? (blurred speech has low recognition confidence)
            for k in range(i2 - i1):
                w = W[j1 + k]
                if w[3] < 0.5 and len(w[0]) > 1:
                    out.append({"line": S[i1 + k][1], "script": S[i1 + k][0], "heard": w[0] + " (blurred)", "t0": w[1], "t1": w[2], "i1": i1 + k, "i2": i1 + k + 1, "blur": True})
            continue
        exp = [s[0] for s in S[i1:i2]]; got = W[j1:j2]
        if not exp and len(got) <= 2: continue                                  # recogniser hallucinations on silence or breaths
        if "".join(exp) == "".join(g[0] for g in got): continue          # same word, only split differently (runter kam)
        out.append({"line": S[min(i1, len(S) - 1)][1], "script": " ".join(exp), "heard": " ".join(g[0] for g in got),
                    "t0": got[0][1] if got else (W[j1 - 1][2] if j1 else 0), "t1": got[-1][2] if got else (W[j1][1] if j1 < len(W) else 0),
                    "i1": i1, "i2": i2})
    return out
def isolated_ok(f, d):
    """second opinion on a 'blurred' flag: transcribe a short window around the word on its own"""
    a0 = max(0, d['t0'] - 1.2)
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a0),'-t','2.6','-i',f,'-vn','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout, np.float32)
    segs, _ = M.transcribe(x, language=LANG, word_timestamps=True, beam_size=5)
    heard = [(nw(w.word), w.probability) for s in segs for w in s.words]
    want = d['script'].split()
    return all(any(h == x and p >= 0.6 for h, p in heard) for x in want)
C, R = diffs(clip), diffs(ref)
C = [d for d in C if not (d['script'] and len(d['script'].split()) <= 2 and isolated_ok(clip, d))]   # second opinion on short flags
ref_noise = {(d['script'], d['heard']) for d in R}
ref_blur = {d['script'] for d in R if d.get('blur')}
real = [d for d in C if (d['script'], d['heard']) not in ref_noise and d['script'] and not (d.get('blur') and d['script'] in ref_blur)]
for d in real: print(f"  {'BLURRED' if d.get('blur') else 'REAL ERROR'} line {d['line']} ~{d['t0']:.1f}s: script '{d['script']}'  heard '{d['heard']}'")
ign = [d for d in C if d not in real]
if ign: print(f"  (ignored {len(ign)} recogniser-only differences)")
json.dump(real, open(clip + '.qa.json', 'w'), ensure_ascii=False)
print(f"{clip}: {'SPEECH OK' if not real else 'SPEECH ERRORS ' + str(len(real))}")
