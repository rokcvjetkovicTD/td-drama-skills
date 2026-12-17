"""The 'close studio microphone' treatment of a voice (editor 2026-12-17: voices realistic and close, as spoken into a
studio microphone from near; approved by ear on the voice test of C20_GIFTTAG_EN, 'različica A je top').
    python3 close_mic.py <in: the clip's isolated voice, wav or mp3> <out.wav>
Use it on the clip's own voice AFTER voice isolation (voice_iso.py) and INSTEAD of the room tail of the team's TV
dialogue treatment: dereverb (WPE, 12 taps), high-pass 60 Hz, +3 dB proximity shelf at 170 Hz, -2.5 dB at 420 Hz,
+1.5 dB at 3.8 kHz, -2 dB shelf from 8 kHz, a light de-esser, a gentle expander, 3:1 compression, -16 LUFS with the
peak at -1.5 dB. Needs nara_wpe (pip). Afterwards check the brightness on the words (8 to 12 kHz against 500 to
1000 Hz at or under about -14 dB, L401); the test clips came out at -15.5 and -16.3 dB. How close a voice sounds is
judged by the editor's ear; the printed reverberation score is only informative and may be missing."""
import sys, subprocess, numpy as np, soundfile as sf, librosa, warnings
warnings.filterwarnings("ignore")
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft
def srmr_of(y, sr):
    try:
        from srmrpy import srmr
        return float(srmr(librosa.resample(y, orig_sr=sr, target_sr=16000), 16000, norm=True)[0])
    except Exception as e: return float("nan")
def close(inp, out):
    y, sr = librosa.load(inp, sr=48000, mono=True)
    before = srmr_of(y, sr)
    Y = stft(y[None, :], size=1024, shift=256).transpose(2, 0, 1)            # (freq, channels, frames)
    Z = wpe(Y, taps=12, delay=3, iterations=4, statistics_mode='full').transpose(1, 2, 0)
    z = istft(Z, size=1024, shift=256)[0][:len(y)]
    import os; os.makedirs("tmp/close", exist_ok=True); sf.write("tmp/close/_wpe.wav", z / (np.abs(z).max() + 1e-9) * 0.7, sr)
    chain = ("highpass=f=60,bass=g=3:f=170:w=0.7,equalizer=f=420:t=q:w=1.0:g=-2.5,equalizer=f=3800:t=q:w=1.0:g=1.5,"
             "highshelf=g=-2:f=8000,deesser=i=0.3,agate=threshold=0.012:ratio=2:range=0.35:attack=4:release=140,"
             "acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=9")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "tmp/close/_wpe.wav", "-af", chain, "-ar", "48000", out], check=True)
    y2, _ = librosa.load(out, sr=48000, mono=True)
    return before, srmr_of(y2, sr)
if __name__ == "__main__":
    b, a = close(sys.argv[1], sys.argv[2]); print(f"{sys.argv[1]}: reverberation score {b:.2f} -> {a:.2f}")
