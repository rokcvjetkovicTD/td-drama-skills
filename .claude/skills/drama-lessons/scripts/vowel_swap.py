#!/usr/bin/env python3
"""Swap one wrong vowel for the same speaker's right one, free: her own vowel from another word of the same sentence, given the old vowel's pitch line and level.
usage: vowel_swap.py <base.wav> <t0> <t1> <donor.wav> <a> <b> <length_s> <pitch,pitch,...> <out.wav> [gain_db]     48 kHz mono wavs; prints how much longer the sound became
t0-t1 = the wrong vowel, from the end of the breath after the stop to the start of the fricative (vowel_check.py finds it); a-b = the steady part of the right vowel.
pitch = the old vowel's own line in Hz, evenly spread (181,171,158). Take the extra milliseconds out of the next silence, so the lips stay in time.
Works where the vowel stands between two noises (T-a-ss, K-a-ff): the joins lie in the breath and in the s. Needs praat-parselmouth. Not for whole words: those joins were heard."""
import parselmouth as pm, numpy as np, soundfile as sf
from parselmouth.praat import call
SR=48000
def psola(src,a,b,contour,L):
    m=.06; s=pm.Sound(src).extract_part(a-m,b+m,preserve_times=False); man=call(s,"To Manipulation",.005,100,400)
    pt=call("Create PitchTier","p",0,s.duration)
    for r,f in contour: call(pt,"Add point",m+r*(b-a),f)
    call([pt,man],"Replace pitch tier")
    dt=call("Create DurationTier","d",0,s.duration); k=L/(b-a)
    for t,v in ((m-.001,1),(m,k),(b-a+m,k),(b-a+m+.001,1)): call(dt,"Add point",t,v)
    call([dt,man],"Replace duration tier"); y=call(man,"Get resynthesis (overlap-add)").values[0]
    return y,int(m*SR),int(L*SR)     # with margins for the crossfades
def swap(base,t0,t1,src,a,b,L,contour,gain,out,xf=.008):
    B=pm.Sound(base).values[0]; y,o,n=psola(src,a,b,contour,L); X=int(xf*SR); i0,i1=int(t0*SR),int(t1*SR)
    rms=lambda v:np.sqrt((v**2).mean()); g=rms(B[i0:i1])/rms(y[o:o+n])*10**(gain/20); seg=y[o-X:o+n+X]*g; r=np.sin(np.linspace(0,np.pi/2,2*X)); seg[:2*X]*=r; seg[-2*X:]*=r[::-1]
    N=len(B)+n-(i1-i0); O=np.zeros(N); l=B[:i0+X].copy(); l[-2*X:]*=r[::-1]; O[:len(l)]+=l; q=B[i1-X:].copy(); q[:2*X]*=r; O[i0+n-X:i0+n-X+len(q)]+=q; O[i0-X:i0-X+len(seg)]+=seg; sf.write(out,O,SR); return n-(i1-i0)
if __name__=="__main__":
    import sys
    if len(sys.argv)<10: sys.exit(__doc__)
    v=sys.argv; c=[float(q) for q in v[8].split(",")]; k=max(1,len(c)-1)
    print("longer by",round(swap(v[1],float(v[2]),float(v[3]),v[4],float(v[5]),float(v[6]),float(v[7]),[(i/k,f) for i,f in enumerate(c)],float(v[10]) if len(v)>10 else 0,v[9],.006)/SR,3),"s")
