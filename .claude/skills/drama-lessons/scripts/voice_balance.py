#!/usr/bin/env python3
"""voice_balance.py <wav> <name:start:end> ...: each span's tone balance on its VOWEL frames, relative to 0.5-1 kHz (dB).
Vowel frames only (loud frames whose 100 Hz-1 kHz energy is at least 10 dB above their 4-12 kHz energy): a line full of
s and sh sounds otherwise reads 10 to 20 dB brighter than the same voice on other words, and a shelf chosen from that
number makes the s sounds harsh (C20_GIFTTAG_EN S03d). Compare a clip with the clips the editor approved and move a
speaker's span with one shelf (ffmpeg treble, enable='between(t,a,b)') only when the vowels differ by 5 dB or more."""
import sys, numpy as np, librosa, warnings; warnings.filterwarnings("ignore")
for spec in sys.argv[2:]:
    n,a,b=spec.split(":"); a=float(a); b=float(b)
    y,_=librosa.load(sys.argv[1],sr=48000,mono=True,offset=a,duration=b-a); S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))**2; f=librosa.fft_frequencies(sr=48000,n_fft=2048); e=S.sum(0)
    low=S[(f>=100)&(f<1000)].sum(0); high=S[(f>=4000)&(f<12000)].sum(0)+1e-20
    m=(e>np.percentile(e,50))&(10*np.log10(low/high)>=10)
    if m.sum()<3: print(f"{n:8s} too few vowel frames"); continue
    v=[10*np.log10(S[(f>=lo)&(f<hi)][:,m].mean()+1e-20) for lo,hi in ((500,1000),(1000,3500),(3500,8000),(8000,12000))]
    print(f"{n:8s} vowels {int(m.sum()):3d} frames | 1-3.5k {v[1]-v[0]:6.1f} | 3.5-8k {v[2]-v[0]:6.1f} | 8-12k {v[3]-v[0]:6.1f}")
