"""Make the generated low sounds audible on a phone speaker and steady enough for a bed.
Reads sfx/raw_el/<name>.mp3 (the ElevenLabs originals), writes sfx/<name>.wav.
- low sounds (boom, swell, thump, tense bed, whoosh): high-pass 40 Hz, add harmonics of the low band (soft saturation,
  kept above 150 Hz) until 150-1000 Hz carries a good share of the energy;
- tense bed: the middle 16 s, level evened out (slow envelope divided out, within +-9 dB), so its loop does not pulse;
- lift: gentle low-pass at 8 kHz."""
import subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
def filt(x, lo=None, hi=None, order=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); g = np.ones_like(f)
    if lo: g *= 1/np.sqrt(1 + (lo/np.maximum(f, 1e-6))**(2*order))
    if hi: g *= 1/np.sqrt(1 + (f/hi)**(2*order))
    return np.fft.irfft(X*g, len(x))
def bands(x):
    S = np.abs(np.fft.rfft(x*np.hanning(len(x))))**2; f = np.fft.rfftfreq(len(x), 1/SR); tot = S.sum() + 1e-20
    return ' '.join(f"{a}-{b}:{100*S[(f>=a)&(f<b)].sum()/tot:.0f}%" for a, b in ((0,60),(60,150),(150,400),(400,1000),(1000,4000),(4000,24000)))
def save(x, n):
    x = x/np.max(np.abs(x))*0.7
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',f'sfx/{n}.wav'],input=x.tobytes(),check=True)
def phone(x, drive=6.0, mix=1.0):
    x = filt(x, lo=40); p = np.max(np.abs(x)) + 1e-9
    u = x/p; h0 = np.tanh(drive*u); h0 = h0 - (h0 @ u)/(u @ u)*u                # the saturation's harmonics without the fundamental
    h = filt(h0, lo=170, hi=1400, order=4)                                       # kept in 170-1400 Hz, where a phone speaker plays
    h *= np.sqrt(np.mean(x**2))/(np.sqrt(np.mean(h**2)) + 1e-12)
    return x + mix*h
for n in ('sting_boom','sting_swell','sting_thump','tense_bed','whoosh','sting_lift','shutter','street_room'):
    x = load(f'sfx/raw_el/{n}.mp3'); before = bands(x)
    if n == 'tense_bed':
        x = x[2*SR:18*SR]; x = phone(x, 8.0, 1.2)
        w = SR; env = np.sqrt(np.convolve(x**2, np.ones(w)/w, 'same')) ; ref = np.median(env)
        x = x*np.clip(ref/np.maximum(env, 1e-6), 10**(-9/20), 10**(9/20))
    elif n in ('sting_boom','sting_swell','sting_thump'): x = phone(x, 6.0, 1.0)
    elif n == 'whoosh': x = phone(x, 4.0, 0.8)
    elif n == 'sting_lift':            # warm rise (second take, low: harmonics added) + the airy shimmer of the first take on its peak
        w = phone(load('sfx/raw_el/sting_lift2.mp3'), 6.0, 1.5); a = filt(x, lo=1500, hi=7000); a *= 0.30*np.sqrt(np.mean(w**2))/np.sqrt(np.mean(a**2))
        x = np.zeros(int(4.9*SR)); x[:len(w)] += w; i0 = int(1.9*SR); x[i0:i0+len(a)] += a[:len(x)-i0]
    elif n == 'street_room': x = filt(x, lo=60)
    save(x, n)
    y = load(f'sfx/{n}.wav'); h = 480; e = np.array([np.sqrt(np.mean(y[i:i+h]**2)+1e-12) for i in range(0, len(y)-h, h)]); db = 20*np.log10(e/e.max())
    print(f"{n:12s} {len(y)/SR:5.2f} s peak at {np.argmax(e)*h/SR:4.2f} s | before {before}\n{'':12s} level p10..p90 {np.percentile(db,10):.0f}..{np.percentile(db,90):.0f} dB | after  {bands(y)}")
