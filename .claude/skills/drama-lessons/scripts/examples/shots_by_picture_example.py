"""every film frame against every frame of every generated clip (by picture), then the shots"""
import cv2,numpy as np,glob,os,re,json
from concurrent.futures import ProcessPoolExecutor
W,H=27,48
def th(f):
    c=cv2.VideoCapture(f); o=[]; 
    while 1:
        ok,x=c.read()
        if not ok: break
        g=cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); o.append(g)
    return f,np.array(o,np.float32)
if __name__=="__main__":
    cv2.setNumThreads(1)
    R=[f for f in sorted(glob.glob("raw/*.mp4")) if not re.search(r"_clean|_smooth|_jm|v1p\.|v2p\.|v1even|v1c\.|v1e\.|v1b\.|v1r\.|v1j\.|v2b\.|v2q|v2s|v2p|VOw",f)]
    with ProcessPoolExecutor(4) as p: D=dict(p.map(th,["tmp/ins/v24.mp4"]+R))
    F=D.pop("tmp/ins/v24.mp4"); 
    def nz(a):
        a=a.copy()[:,4:32].reshape(len(a),-1); a-=a.mean(1,keepdims=True); return a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-3)
    N=[(os.path.basename(f)[:-4],len(D[f])) for f in R]; off=np.cumsum([0]+[n for _,n in N]); A=np.concatenate([nz(D[f]) for f in R]); X=nz(F)
    best=np.zeros((len(X),len(N)),np.float32); arg=np.zeros((len(X),len(N)),np.int32)
    for i in range(0,len(X),1000):
        S=X[i:i+1000]@A.T
        for k in range(len(N)): s=S[:,off[k]:off[k+1]]; best[i:i+1000,k]=s.max(1); arg[i:i+1000,k]=s.argmax(1)
    d=np.abs(np.diff(F,axis=0)).mean((1,2)); np.savez("tmp/hand/match.npz",best=best,arg=arg,d=d,names=[n for n,_ in N])
    m=best.argmax(1); print(len(F),"film frames,",len(N),"clips,",len(A),"clip frames; frames with best match under .9:",(best.max(1)<.9).sum())
    cut=[0]+[i+1 for i in range(1,len(d)-1) if d[i]>9 and d[i]>2.2*max(d[i-1],d[i+1])]+[len(F)]; print(len(cut)-1,"shots by picture cuts")
    for a,b in zip(cut,cut[1:]):
        s=best[a:b].mean(0); o=np.argsort(-s)[:2]; q=arg[a:b,o[0]]; print("%5d-%5d %6.2f %3d %-10s %.3f (%s %.3f) raw %d-%d"%(a,b-1,a/24,b-a,N[o[0]][0],s[o[0]],N[o[1]][0],s[o[1]],q[0],q[-1]))
