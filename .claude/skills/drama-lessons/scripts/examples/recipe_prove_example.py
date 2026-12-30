"""picture + all.ass against the film: every frame's caption area and upper half"""
import subprocess,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
FD="/home/user/td-drama-skills/.claude/skills/drama-ad/assets/fonts"; H=250
def part(q):
    a,b=q; n=b-a; vf=lambda ass:(f"setpts=PTS+{a/24}/TB,ass=tmp/recipe/all.ass:fontsdir={FD}," if ass else "")+f"crop=480:{H}:0:430,format=gray"
    P=[subprocess.Popen(["ffmpeg","-nostdin","-v","error","-threads","1","-ss",f"{max(0,a/24-.001):.4f}","-i",f,"-an","-vf",vf(k),"-frames:v",str(n),"-f","rawvideo","-"],stdout=subprocess.PIPE) for f,k in (("tmp/ins/v24.mp4",0),("tmp/recipe/picture.mp4",1))]; o=[]
    for i in range(n):
        x,y=[np.frombuffer(p.stdout.read(480*H),np.uint8).astype(np.int16) for p in P]
        if len(x)<480*H or len(y)<480*H: o.append((a+i,-1,-1)); continue
        d=np.abs(x-y); o.append((a+i,int((d>90).sum()),float(d.mean())))
    return o
if __name__=="__main__":
    K=np.linspace(0,12463,5).astype(int); 
    with ProcessPoolExecutor(4) as e: R=sum(e.map(part,zip(K,K[1:])),[])
    bad=[r for r in R if r[1]>40 or r[1]<0]; print("frames",len(R),"mean difference %.2f"%np.mean([r[2] for r in R]),"| frames whose captions differ:",len(bad))
    s=None
    for i,n,m in bad:
        if s and i==s[1]+1: s[1]=i; s[2]=max(s[2],n)
        else:
            if s: print("  ",*s)
            s=[i,i,n]
    if s: print("  ",*s)
