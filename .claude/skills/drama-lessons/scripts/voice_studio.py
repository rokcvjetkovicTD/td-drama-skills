"""Studio-grade check of voice samples before a voice is shortlisted (R14; editor 2026-12-16: 'studio grade, no squeal').
A low noise floor in the pauses is not enough: a sample can be digitally silent between the words and still squeak,
ring, sound boxed-in or sit in a room. Run on the raw library previews (never on a generated audition):
    python3 voice_studio.py <sample.mp3 | folder> [...] [--json out.json]
Per sample it prints: length, noise floor (quietest 3 percent of 20 ms frames), band (highest frequency within 55 dB
of the long-term maximum), whine (share of speech frames with a steady narrow tone above 2.5 kHz, and its frequency),
shrill and sib (2 to 5 kHz and 5 to 10 kHz against 0.25 to 2 kHz), median pitch and its 95th percentile, tail (median
time for the level to fall 30 dB after a word: a dry studio is short), then PASS or the reasons it fails.
Hard limits: at least 5 s; floor at or under -78 dB; band at least 15 kHz; whine at or under 0.5 percent; shrill at or
under -9 dB and sib at or under -11 dB; a woman's median pitch at or under 232 Hz, a man's at or under 140 Hz (a voice
above that squeaks on emotional lines). The 95th percentile is printed for information only: pitch peaks are not reliable
on breathy sound, so no limit hangs on them. The tail is a rough figure: use it
to rank (shorter is drier) and say so when it is over 0.35 s. A measurement cannot approve a voice: the editor listens
on headphones and picks (Command Center forbids generated auditions)."""
import glob, json, os, sys, warnings
import numpy as np, librosa, scipy.ndimage as ndi
warnings.filterwarnings("ignore")

def analyse(p):
    y, sr = librosa.load(p, sr=None, mono=True)
    n, hop = 4096, 512
    S = np.abs(librosa.stft(y, n_fft=n, hop_length=hop)) ** 2; f = librosa.fft_frequencies(sr=sr, n_fft=n); dB = 10 * np.log10(S + 1e-14)
    e = 10 * np.log10(S.sum(0) + 1e-14); act = e > np.percentile(e, 95) - 35
    lt = 10 * np.log10(S[:, act].mean(1) + 1e-14); bw = float(f[np.where(lt > lt.max() - 55)[0].max()])
    k = int(600 / (f[1] - f[0])) | 1; band = (f >= 2500) & (f <= 14000)
    prom = (dB - ndi.median_filter(dB, size=(k, 1)) > 15) & band[:, None] & act[None, :] & (dB > dB.max() - 75)
    steady = ndi.minimum_filter1d(prom.astype(np.uint8), size=int(0.2 * sr / hop), axis=1)
    whine = float(steady.any(0).sum() / max(1, act.sum())); wf = float(f[np.argmax(steady.sum(1))]) if steady.any() else 0.0
    bandE = lambda a, b: 10 * np.log10(S[(f >= a) & (f < b)][:, act].mean() + 1e-14)
    shrill = bandE(2000, 5000) - bandE(250, 2000); sib = bandE(5000, 10000) - bandE(250, 2000)
    # the median of all voiced frames (it agrees with an autocorrelation median); values at the tracker's upper limit
    # are dropped, because on breaths it reports its own ceiling
    f0, _, _ = librosa.pyin(y, fmin=65, fmax=650, sr=sr, frame_length=2048, hop_length=512)
    v = f0[(~np.isnan(f0)) & (f0 < 620)]
    med = float(np.median(v)) if len(v) else 0.0; hi = float(np.percentile(v, 95)) if len(v) else 0.0
    r = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]; rd = 20 * np.log10(r + 1e-9); top = np.percentile(rd, 95)
    tails = []; i = 1
    while i < len(rd) - 1:
        if rd[i - 1] > top - 12 and rd[i] <= top - 12:
            j = i
            while j < len(rd) and rd[j] > top - 42 and j - i < int(0.8 * sr / 256): j += 1
            if j < len(rd) and rd[j] <= top - 42: tails.append((j - i) * 256 / sr)
            i = j
        i += 1
    tail = float(np.median(tails)) if len(tails) >= 3 else float("nan")
    fr = librosa.util.frame(y, frame_length=int(sr * 0.02), hop_length=int(sr * 0.02))
    floor = float(np.percentile(20 * np.log10(np.sqrt((fr ** 2).mean(0) + 1e-12)), 3))
    return {"dur": round(len(y) / sr, 1), "floor": round(floor, 1), "bw": round(bw), "whine": round(100 * whine, 1), "whine_hz": round(wf),
            "shrill": round(float(shrill), 1), "sib": round(float(sib), 1), "f0": round(med), "f0_95": round(hi), "tail": round(tail, 2)}

def verdict(s):
    bad = []
    if s["dur"] < 5: bad.append("sample under 5 s")
    if s["floor"] > -78: bad.append(f"floor {s['floor']} dB")
    if s["bw"] < 15000: bad.append(f"band {s['bw'] / 1000:.1f} kHz")
    if s["whine"] > 0.5: bad.append(f"steady tone near {s['whine_hz']} Hz")
    if s["shrill"] > -9 or s["sib"] > -11: bad.append("harsh")
    woman = s["f0"] >= 150
    if woman and s["f0"] > 232: bad.append(f"high voice, squeak risk (median {s['f0']} Hz)")
    if not woman and s["f0"] > 140: bad.append(f"high for a man (median {s['f0']} Hz)")
    note = "" if not (s["tail"] == s["tail"]) or s["tail"] <= 0.35 else f" (roomy: tail {s['tail']} s)"
    return ("PASS" + note) if not bad else "FAIL: " + ", ".join(bad)

if __name__ == "__main__":
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a != jout]
    if not args: sys.exit(__doc__)
    files = []
    for a in args: files += sorted(glob.glob(os.path.join(a, "*.mp3")) + glob.glob(os.path.join(a, "*.wav"))) if os.path.isdir(a) else [a]
    out = {}
    for p in files:
        try: s = analyse(p)
        except Exception as ex: print(f"{os.path.basename(p)}: could not read ({ex})"); continue
        s["verdict"] = verdict(s); out[p] = s
        print(f"{os.path.basename(p)[:40]:40s} {s['dur']:5} s  floor {s['floor']:6}  band {s['bw'] / 1000:4.1f}k  whine {s['whine']:4}%  shrill {s['shrill']:6}  sib {s['sib']:6}  pitch {s['f0']:3}/{s['f0_95']:3}  tail {s['tail']:4}  {s['verdict']}")
    if jout: json.dump(out, open(jout, "w"), indent=1)
