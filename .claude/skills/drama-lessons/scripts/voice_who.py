#!/usr/bin/env python3
"""Does every line of the film, and every half of a long line, sound like its own speaker? HappyWan swaps two voices inside one clip now and then, for one sentence, and words, pitch,
quality and captions all pass (C20_OMA_DE S23: a reviewer sent the film back for it, 2026-12-31).

    python3 voice_who.py <voices layer.wav> <phrases.json>          phrases: [[from, to, "Maria"], ...] (cut_layers.py writes them); about a minute for 12 minutes of film

Each speaker's lines of 1.2 s and more are pooled into one embedding (resemblyzer), then every line of 0.9 s and more, and each half of a line over 2.2 s, is ranked against all pools.
WARN who = nearer to another speaker by more than 0.05: listen there, then voice_to.py (free). A line within 0.05 either way is short or shouted: no finding. The narrator is left out
where she is one of the speakers. Run it on the cut before every final, and on a new clip with two women or two men in it."""
import sys, os, json, subprocess, numpy as np
PK=os.path.expanduser('~/.cache/td_voice/who')
if not os.path.isdir(PK+'/resemblyzer'): subprocess.run([sys.executable,'-m','pip','install','-q','--target',PK,'--no-deps','resemblyzer==0.1.4','webrtcvad-wheels'],check=True,capture_output=True)
sys.path.insert(0,PK); import torch; _l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'weights_only':False})
from resemblyzer import VoiceEncoder
SR=16000
def main():
    if len(sys.argv)!=3: sys.exit(__doc__)
    enc=VoiceEncoder('cpu',verbose=False); X=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); Q=[q for q in json.load(open(sys.argv[2])) if q[2]!='Narrator']
    def emb(a,b): x=X[int(a*SR):int(b*SR)]; x=np.clip(x*(.05/(np.sqrt((x**2).mean())+1e-9)),-1,1); x=np.pad(x,(0,max(0,int(1.6*SR)-len(x)))); return enc.embed_utterance(x,rate=4)
    P={}
    for s in sorted({q[2] for q in Q}):
        e=[emb(a,b) for a,b,w in Q if w==s and b-a>1.2]
        if len(e)>=3: m=np.median(e,0); P[s]=m/np.linalg.norm(m)
    print('pooled:',', '.join(P)); n=bad=0
    for a,b,s in Q:
        if s not in P or b-a<.9: continue
        m=(a+b)/2
        for x,y in [(a,b)]+([(a,m+.15),(m-.15,b)] if b-a>2.2 else []):
            e=emb(x,y); o=max((q for q in P if q!=s),key=lambda q:e@P[q]); d=float(e@P[s]-e@P[o]); n+=1
            if d<-.05: bad+=1; print(f"WARN who  {int(x//60)}:{x%60:05.2f}-{int(y//60)}:{y%60:05.2f} {s} sounds like {o} ({float(e@P[s]):.2f} against {float(e@P[o]):.2f})")
    print(n,'stretches,',bad,'in another voice')
if __name__=='__main__': main()
