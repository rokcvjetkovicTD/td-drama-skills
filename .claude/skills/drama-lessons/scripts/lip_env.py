#!/usr/bin/env python3
"""How far the lips run ahead of the voice, shot by shot: the mouth's opening against the voice's level, moved from -0.4 to +0.4 s.
usage: lip_env.py <clip.mp4> <t0-t1> [<t0-t1> ...]     one span per shot with one speaking face (cut times of the clip)
Reads the clip's own sound, no word times, so a recogniser whose words run late cannot mislead it (lip_closures.py leans on them).
- = the lips are ahead. HappyWan's 3D animated clips approved by the editor read -60 to -110 ms (C20_MUSEUM_DE S01 to S04); a shot under r 0.4 gives no answer.
Free repair of a clip whose shots all read more: its own sound moved earlier by the difference (atrim=start=0.07, apad), the picture untouched."""
import sys, numpy as np, subprocess, warnings; warnings.filterwarnings("ignore")
import os; S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S)
if len(sys.argv)<3: sys.exit(__doc__)
f=sys.argv[1]; spans=[tuple(map(float,a.split("-"))) for a in sys.argv[2:]]; sys.argv=[f,"a","b","c"]
src=open(S+"/lip_closures.py").read(); src=src[:src.index("def sounds(")]; ns={"__file__":S+"/lip_closures.py","__name__":"lc"}; exec(compile(src,"lc","exec"),ns)
class lc: gaps=staticmethod(ns["gaps"]); band=staticmethod(ns["band"])
g,fps=lc.gaps(f); e=lc.band(f); te=np.arange(len(e))*0.005; tg=(np.arange(len(g))+0.5)/fps
ok=~np.isnan(g); G=lambda t:np.interp(t,tg[ok],g[ok]); env=np.convolve(np.clip(e,-60,0),np.ones(16)/16,"same")
out=[]
for a,b in spans:
    t=np.arange(a+.35,b-.35,.01); x=np.interp(t,te,env); x=(x-x.mean())/x.std(); R=[]
    sh=np.arange(-.4,.401,.01)
    for d in sh:
        y=G(t+d); R.append(float((x*(y-y.mean())/(y.std()+1e-9)).mean()))
    i=int(np.argmax(R)); out.append(f"{a:.1f}-{b:.1f}: {sh[i]*1000:+.0f} ms r {R[i]:.2f} (at 0: {R[40]:.2f})")
print(f.split("/")[-1]," | ".join(out))
