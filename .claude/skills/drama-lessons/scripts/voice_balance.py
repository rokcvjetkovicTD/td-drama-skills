#!/usr/bin/env python3
"""voice_balance.py <wav> <name:start:end> ...: each span's balance on its loud frames, relative to 0.5-1 kHz (dB).
Reference of this ad (clips the editor approved): Sarah 3.5-8k about -17 to -21, 8-12k about -19 to -28; James 3.5-8k about -5 to -7, 8-12k about -15."""
import sys, numpy as np, librosa, warnings; warnings.filterwarnings("ignore")
for spec in sys.argv[2:]:
    n,a,b=spec.split(":"); a=float(a); b=float(b)
    y,_=librosa.load(sys.argv[1],sr=48000,mono=True,offset=a,duration=b-a); S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))**2; f=librosa.fft_frequencies(sr=48000,n_fft=2048); e=S.sum(0); m=e>np.percentile(e,60)
    v=[10*np.log10(S[(f>=lo)&(f<hi)][:,m].mean()+1e-20) for lo,hi in ((500,1000),(1000,3500),(3500,8000),(8000,12000))]
    print(f"{n:8s} 1-3.5k {v[1]-v[0]:6.1f} | 3.5-8k {v[2]-v[0]:6.1f} | 8-12k {v[3]-v[0]:6.1f}")
