#!/usr/bin/env python3
"""The dialogue polish: a restored voice brought from the tone of a raw studio take to the tone of a finished film's dialogue. Free, about
1 s a clip. It changes no word, no timing and no level between the lines; it is the step a dialogue mixer does after the cleaning.

    python3 voice_polish.py <clip> [<clip> ...]              tmp/voice_new/<clip>.wav, else the sound of clips/<clip>.mp4 -> tmp/voice_polish/<clip>.wav
    python3 voice_polish.py --lay <clip> [<clip> ...]          the same, then the polished voice into clips/<clip>.mp4 (picture copied) and tmp/<clip>_close.wav;
                                                              the clip before it stays in clips/unpolished/<clip>.mp4. For an ad whose editor chose the polish:
                                                              plan.json "voice_polish": {"lows": 1, "air": 1, "s": -10} makes finish_wan.sh lay it into every clip it finishes
    python3 voice_polish.py --files <in.wav>=<out.wav> ...     any voice files (a narrator's take, a block's fitted voice)
    [--lows 1.0] [--air 1.0] [--s -10] [--most 6]              how much of the low cut and of the air cut (0 = none, 1 = the house curve),
                                                              the ceiling of the s and sh sounds (dB against the vowels) and the most a frame loses
    python3 voice_polish.py --measure <file> [<file> ...]      only prints a file's spectrum in the bands below and its s level (a reference film's dialogue)

Why (C20_OMA_DE rough cut v1, 2026-12-29, editor: 'Glas še ni spoliran ... spoliraj po studijskih standardih', on an ad whose 47 voices were
already restored, PQ 7.8 like the takes, no hiss, every line within 1.5 LU): the restoration matches each voice to its guide take, and a take
is a raw close recording. Against the dialogue of the ad's own reference film (another brand's finished drama; its voices read the same with
and without Demucs) our dialogue carried +6 to +9 dB at 80 to 160 Hz and +3.5 dB at 160 to 315 Hz (every voice's fundamental at full size:
boom on headphones), the same level from 315 Hz to 3 kHz, +5 dB at 5 to 8 kHz and +8 to +12 dB at 8 to 12 kHz (a top end that makes every s,
breath and lip sound stand out), and its s sounds lay at -9 dB against the vowels where the film's lay at -11.4 (the lead's lines at -2 to -7).
The listening models hear none of it: PQ, P808 and CPPS moved by less than 0.1 for every variant tried, so the ear decides (R45).

What it does, in this order:
  1 a high-pass at 80 Hz (two poles, no phase shift) and the low cut of the house curve: -5 dB at 100 Hz, -4 at 160, -2.5 at 250, 0 from 500 Hz;
  2 the air cut of the house curve: -0.5 dB at 6.3 kHz, -2 at 8, -3.5 at 10, -4.5 at 12, -5 from 16 kHz. The vowels' clearness bands
    (2 to 6 kHz, voice_restore.py's limits) are not touched: a voice does not get darker where 'muffled' is heard;
  3 a de-esser: every 5 ms frame that holds an s or sh sound (voice_restore.clarity) and lies over the ceiling (-10 dB against the clip's
    vowels) loses its excess above 4.6 kHz, at most 6 dB; frames under the ceiling keep their sound, so a soft speaker is not dulled;
  4 the loudness the file came with (the chain's -16 LUFS stays) and the peaks held at -1.7 dB by the same limiter as voice_restore.py:
    cutting the lows turns the phases, so a voice that was limited before stands 1 to 3.5 dB over its old ceiling again. Never scale the
    whole file down for its peak: the first version did, and 57 of 59 voices came out 1 to 3.4 LU quieter, each by another amount.
The house curve is 55 to 70 percent of the measured distance to that reference film, the lows a little more: one film is one mixer's taste,
and the editor's ear had called dark voices muffled on other ads. Give the editor the same lines before and after in one listening file
before a whole ad is laid with it (R45: only the ear changes the chain)."""
import os, subprocess, sys
import numpy as np

SR = 48000
LOWS = [(60, -9.0), (80, -6.0), (100, -5.0), (125, -4.5), (160, -4.0), (200, -3.5), (250, -2.5), (315, -1.5), (400, -0.5), (500, 0.0)]
AIR = [(5000, 0.0), (6300, -0.5), (8000, -2.0), (10000, -3.5), (12000, -4.5), (16000, -5.0), (20000, -5.0)]
BANDS = [(80, 160), (160, 315), (315, 630), (630, 1250), (1250, 2500), (2500, 5000), (5000, 8000), (8000, 12000), (12000, 16000)]

def pcm(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if not r.stdout: sys.exit(f"no sound in {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)

def ltas(y):
    """the spoken frames' spectrum in BANDS, dB against 315 Hz to 1.25 kHz"""
    n, h = 2048, 512
    if len(y) < 4 * n: return None
    F = np.lib.stride_tricks.sliding_window_view(y, n)[::h] * np.hanning(n); S = np.abs(np.fft.rfft(F, axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    e = 10 * np.log10(S.sum(1) + 1e-20); P = S[e > e.max() - 30].mean(0); ref = 10 * np.log10(P[(f >= 315) & (f < 1250)].sum() + 1e-20)
    return np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-20) - ref for a, b in BANDS])

def loud(x):
    """gated loudness, LUFS (BS.1770 K-weighting, 400 ms blocks)"""
    from scipy.signal import lfilter
    k = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x); k = lfilter([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621], k)
    n, h = int(.4 * SR), int(.1 * SR)
    if len(k) < n: return float(-0.691 + 10 * np.log10((k ** 2).mean() + 1e-12))
    b = np.array([(k[i:i + n] ** 2).mean() for i in range(0, len(k) - n + 1, h)]); l = -0.691 + 10 * np.log10(b + 1e-12); b = b[l > -70]
    if not len(b): return -99.0
    g = -0.691 + 10 * np.log10(b.mean()) - 10; b2 = b[(-0.691 + 10 * np.log10(b + 1e-12)) > g]
    return float(-0.691 + 10 * np.log10((b2 if len(b2) else b).mean()))

def polish(y, lows=1.0, air=1.0, ceiling=-10.0, most=6.0):
    """(the polished voice, {what was done})"""
    from scipy.signal import butter, sosfiltfilt, firwin2, fftconvolve
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from voice_restore import clarity
    l0 = loud(y); z = sosfiltfilt(butter(2, 80, "high", fs=SR, output="sos"), y) if lows > 0 else y.copy()
    pts = [(f, g * lows) for f, g in LOWS] + [(f, g * air) for f, g in AIR]; fr = [p[0] for p in pts]; g = [p[1] for p in pts]
    z = fftconvolve(z, firwin2(8193, np.r_[0, fr, SR / 2] / (SR / 2), 10 ** (np.r_[g[0], g, g[-1]] / 20)), "same")
    did = {"lows": lows, "air": air, "s_frames": 0, "s_most": 0.0, "s_before": None, "s_after": None}
    v, q, on = clarity(z); did["s_before"] = q
    if v is not None and on.any() and most > 0:
        n, h = 1024, 240; F = np.lib.stride_tricks.sliding_window_view(np.pad(z, (n // 2, n)), n)[::h] * np.hanning(n); P = np.abs(np.fft.rfft(F, axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
        bp = lambda a, b: P[:, (f >= a) & (f < b)].sum(1) + 1e-20; m = len(on); lo, hi = bp(200, 3000)[:m], bp(4500, 11000)[:m]
        from scipy.signal import resample_poly
        from voice_restore import voiced
        vo = np.repeat(voiced(resample_poly(z, 1, 3)), 2)[:m]; e, r = 10 * np.log10(lo + hi), 10 * np.log10(hi / lo); vow = vo & (e > np.percentile(e, 97) - 20) & (r < -10)
        ref = 10 * np.log10(bp(250, 1000)[:m][vow].mean()); H = 10 * np.log10(hi) - ref
        cut = np.where(on, np.clip(H - ceiling, 0, most), 0.0)                                  # dB each s frame loses
        if cut.max() >= .5:
            k = np.convolve(np.maximum.reduce([np.roll(cut, -1), cut, np.roll(cut, 1)]), np.ones(3) / 3, "same")      # a frame early and late, then smooth: no step inside an s
            k = np.interp(np.arange(len(z)) / h, np.arange(len(k)), k)
            hb = fftconvolve(z, firwin2(1025, [0, 3200 / (SR / 2), 4600 / (SR / 2), 1], [0, 0, 1, 1]), "same")
            z = z + hb * (10 ** (-k / 20) - 1); did["s_frames"] = int((cut >= .5).sum()); did["s_most"] = float(cut.max()); did["s_after"] = clarity(z)[1]
    return z, did

def ebu(y):
    """integrated loudness as ffmpeg's ebur128 reads it (voice_restore.level uses the same meter)"""
    import re, tempfile, soundfile as sf
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        sf.write(t.name, y, SR, subtype="FLOAT")
        m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", t.name, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr)
    return float(m[-1]) if m else -99.0

def write(z, out, lufs):
    """the polished voice at the loudness it came with, its peaks held at -1.7 dB: one gain, then voice_restore.py's limiter, here with its
    own delay taken out (latency=1), so the polished voice stays on the sample of the voice it was made from (a second pass of the plain
    limiter came out 3 ms late: nothing for the lips, but every check that lays one voice file over another read it as another sound)"""
    import soundfile as sf
    y = z / (np.abs(z).max() + 1e-9) * .5; t = out + ".t.wav"; sf.write(t, y, SR, subtype="FLOAT"); i = ebu(y)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t, "-af", f"volume={lufs - i:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false:latency=1",
                    "-c:a", "pcm_s24le", "-ar", str(SR), out], check=True); os.remove(t); return 20 * np.log10(np.abs(y).max()) + lufs - i

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    def opt(n, d): return float(a[a.index(n) + 1]) if n in a else d
    if a[0] == "--measure":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from voice_restore import clarity
        print("dB against 315 Hz to 1.25 kHz   " + "  ".join(f"{x}-{y}" for x, y in BANDS) + "   s, sh")
        for f in a[1:]:
            y = pcm(f); t = ltas(y); _, q, _ = clarity(y[:SR * 300]); print(f"{os.path.basename(f)[:30]:30s} " + "  ".join(f"{v:6.1f}" for v in t) + f"   {q if q is None else round(q, 1)}")
        sys.exit()
    import soundfile as sf
    lows, air, ceil_, most = opt("--lows", 1.0), opt("--air", 1.0), opt("--s", -10.0), opt("--most", 6.0); skip = set()
    for n in ("--lows", "--air", "--s", "--most"):
        if n in a: skip |= {a.index(n), a.index(n) + 1}
    lay = "--lay" in a
    if "--lows" not in a and "--air" not in a and "--s" not in a and os.path.exists("plan.json"):          # the ad's own setting, when the editor chose one
        import json; q = json.load(open("plan.json", encoding="utf-8")).get("voice_polish")
        if isinstance(q, dict): lows, air, ceil_, most = float(q.get("lows", lows)), float(q.get("air", air)), float(q.get("s", ceil_)), float(q.get("most", most))
    names = [x for i, x in enumerate(a) if i not in skip and x not in ("--files", "--lay")]; jobs = []
    if "--files" in a: jobs = [tuple(x.split("=", 1)) for x in names]
    else:
        os.makedirs("tmp/voice_polish", exist_ok=True)
        for c in names:
            src = next((p for p in (f"tmp/voice_new/{c}.wav", f"clips/{c}.mp4") if os.path.exists(p)), None)
            if not src: print(f"{c}: no voice (tmp/voice_new/{c}.wav or clips/{c}.mp4)"); continue
            jobs.append((src, f"tmp/voice_polish/{c}.wav"))
    for src, out in jobs:
        y = pcm(src); z, d = polish(y, lows, air, ceil_, most); L0 = ebu(y); pk = write(z, out, L0); miss = L0 - ebu(pcm(out))
        if miss > .15: pk = write(z, out, L0 + miss)                     # the limiter took a little loudness: once more, that much higher
        z = pcm(out)
        b, c2 = ltas(y), ltas(z); s = "" if d["s_before"] is None else f"; s sounds {d['s_before']:.1f}" + (f" > {d['s_after']:.1f} dB ({d['s_frames']} frames, at most {d['s_most']:.1f} dB)" if d["s_frames"] else " (under the ceiling)")
        if lay and out.startswith("tmp/voice_polish/"):
            import shutil
            c = os.path.basename(out)[:-4]; clip = f"clips/{c}.mp4"
            if os.path.exists(clip):
                os.makedirs("clips/unpolished", exist_ok=True)
                if not os.path.exists(f"clips/unpolished/{c}.mp4"): shutil.copy(clip, f"clips/unpolished/{c}.mp4")
                d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout.strip().strip(","))
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", clip, "-i", out, "-filter_complex", f"[1:a]apad,atrim=0:{d},afade=t=out:st={d - .3:.3f}:d=0.3,aformat=channel_layouts=stereo[a]",
                                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"clips/{c}.new.mp4"], check=True)
                os.replace(f"clips/{c}.new.mp4", clip); shutil.copy(out, f"tmp/{c}_close.wav")
        print(f"{out}: " + ("laid into clips; " if lay else "") + f"loudness {ebu(y):.1f} > {ebu(z):.1f} LUFS, peak {pk:+.1f} dB before the limiter; " + ("too short to read" if b is None else f"80-160 Hz {b[0]:.1f} > {c2[0]:.1f}, 160-315 {b[1]:.1f} > {c2[1]:.1f}, 2.5-5 kHz {b[5]:.1f} > {c2[5]:.1f}, 5-8 {b[6]:.1f} > {c2[6]:.1f}, 8-12 {b[7]:.1f} > {c2[7]:.1f}") + s)
