"""Align a take to its script lines. usage: python3 take_align.py take.mp3 first last -> prints line start/end, coverage"""
import json,subprocess,sys,re,numpy as np
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
from common import lines, nw, LANG
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
META=lines()
m=WhisperModel('small',device='cpu',compute_type='int8')
aud=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
segs,_=m.transcribe(aud,language=LANG,beam_size=5,word_timestamps=True,condition_on_previous_text=False)
W=[(nw(w.word),w.start,w.end) for s in segs for w in s.words if nw(w.word)]
sw,own=[],[]
for n in range(a,b+1):
    for w in META[n]['text'].split():
        if nw(w): sw.append(nw(w)); own.append(n)
sm=SequenceMatcher(None,sw,[w[0] for w in W],autojunk=False); mt={}
for bl in sm.get_matching_blocks():
    for k in range(bl.size): mt[bl.a+k]=bl.b+k
out={}
for n in range(a,b+1):
    idx=[i for i,o in enumerate(own) if o==n]; hit=[mt[i] for i in idx if i in mt]
    out[n]=(W[min(hit)][1],W[max(hit)][2],len(hit)/len(idx)) if hit else (None,None,0)
    s,e,c=out[n]; print(f"{n:3d} {META[n]['name']:8s} {s if s is None else round(s,2)}-{e if e is None else round(e,2)} cov={c:.2f} {META[n]['text'][:60]}")
json.dump(out,open(f+'.align.json','w'))
