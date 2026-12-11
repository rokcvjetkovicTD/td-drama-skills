"""TV-drama voice treatment (values in reference/sound_and_edit.md).  usage: python3 tvdialog.py in.(mp4|wav) out.wav"""
import numpy as np,subprocess,sys
if len(sys.argv) < 3: print(__doc__); raise SystemExit(1)
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
SR=48000
src,out=sys.argv[1],sys.argv[2]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
def peq(x,f0,g,q):
    A=10**(g/40);w=2*np.pi*f0/SR;al=np.sin(w)/(2*q)
    b=[1+al*A,-2*np.cos(w),1-al*A];aa=[1+al/A,-2*np.cos(w),1-al/A]
    return lfilter(np.array(b)/aa[0],np.array(aa)/aa[0],x)
def shelf_hi(x,f0,g):
    A=10**(g/40);w=2*np.pi*f0/SR;al=np.sin(w)/2*np.sqrt(2)
    c=np.cos(w);sa=2*np.sqrt(A)*al
    b=[A*((A+1)+(A-1)*c+sa),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-sa)]
    aa=[(A+1)-(A-1)*c+sa,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-sa]
    return lfilter(np.array(b)/aa[0],np.array(aa)/aa[0],x)
# 1 boom-mic perspective: take out proximity bass, keep body
x=sosfilt(butter(2,110,'hp',fs=SR,output='sos'),a)
x=peq(x,230,-3.0,0.9)        # less boxy/close
x=peq(x,2300,+2.0,1.0)       # speech presence like a boom
x=shelf_hi(x,9000,-2.0)      # take off the synthetic top sheen
# 2 short natural room (not an echo): 0.25 s diffuse decay, darkened, about 10 percent wet
rng=np.random.default_rng(7);n=int(0.25*SR);t=np.arange(n)/SR
ir=rng.standard_normal(n)*np.exp(-6.9*t/0.25)
ir=sosfilt(butter(2,4500,'lp',fs=SR,output='sos'),ir); ir[:int(0.004*SR)]=0
ir/=np.sqrt(np.sum(ir**2))
wet=fftconvolve(x,ir)[:len(x)]
ROOM_DB=float(sys.argv[3]) if len(sys.argv)>3 else -26.0
y=x+wet*10**(ROOM_DB/20)
y=y/np.max(np.abs(y))*0.7
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-i',src,
 '-filter_complex','[0:a]acompressor=threshold=-26dB:ratio=2.5:attack=15:release=250:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=8,aformat=channel_layouts=stereo[a]',
 '-map','1:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',out],input=y.tobytes(),check=True)
