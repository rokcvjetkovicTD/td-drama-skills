"""The two alarm inserts from the 24 stills of beacon.py: noise off, a soft bloom, a slow push; A turns once a second, B twice and closer."""
import cv2, numpy as np, subprocess
W,H=480,854; F=[]
for i in range(24):
    f=cv2.imread(f'tmp/beacon/b_{i:03d}.png'); f=cv2.medianBlur(f,3); f=cv2.fastNlMeansDenoisingColored(f,None,7,9,5,15); f=f[:,:].astype(np.float32); hi=np.clip(f-70,0,None); f=f+.32*cv2.GaussianBlur(hi,(0,0),14)+.22*cv2.GaussianBlur(hi,(0,0),55); F.append(np.clip(f,0,255))
def clip(name,n,step,z0,z1,ph):
    o=[]; rng=np.random.default_rng(3)
    for k in range(n+3):
        q=(ph+k*step)%24; a=int(q); f=F[a]; z=z0+(z1-z0)*k/n; h,w=f.shape[:2]; s=max(W/w,H/h)*z; M=np.array([[s,0,W/2-s*w/2],[0,s,H*.45-s*h*.50]],np.float32); g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        o.append(np.clip(g+rng.normal(0,1.6,(H,W,1)),0,255).astype(np.uint8))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-bf','0','-pix_fmt','yuv420p',f'tmp/{name}.mp4'],input=np.stack(o).tobytes(),check=True)
clip('alarm_A',44,1,1.02,1.09,19); clip('alarm_B',40,2,1.16,1.30,20)      # two turns a second: more than three red flashes a second can harm sensitive viewers
