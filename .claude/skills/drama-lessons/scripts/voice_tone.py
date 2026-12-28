#!/usr/bin/env python3
"""voice_tone.py: is a voice muffled beside the others? HappyWan keeps the tone of the guide take (Audio 1) within 1 to 3 dB up to 6 kHz and is darker still
above it, so a dark ElevenLabs take gives a muffled clip: check the takes BEFORE the clips are generated, and the clips before a scene goes out.
    python3 voice_tone.py --takes                              every speaker's takes in takes/lines (from the ad folder)
    python3 voice_tone.py --clips L05f L05g ...                the isolated voices of finished clips (tmp/iso/<clip>_voice.wav)
    python3 voice_tone.py Olivia=a.wav:1.1:4.5,b.wav Sarah=c.wav ...        any files or spans
Prints each voice's level per band against 250 Hz to 1 kHz on the spoken frames (dB), the clearness of its vowels (3.5-6 kHz) and of its s and sh sounds apart, and
MUFFLED when its 3.5 to 9 kHz lies 8 dB or more under the middle of the other voices and its vowels or its s sounds are darker than any approved voice (2026-12-28: a
short line without an s, 'Then when?', reads 9 dB dark in the bands and is not muffled; lifting it brought hiss). A muffled take: record it again with a clearer reading
or brighten it before it becomes Audio 1; a muffled clip: voice_restore.py <clip> --bright 3, for an ad with the chain "close" clear_voice.py.
C20_GIFTTAG_EN 2026-12-24: Olivia's takes read -27 and -35 dB at 3.5-6 and 6-9 kHz, Sarah's -13 to -17 and -10 to -13; the clip came out muffled and the editor heard it."""
import sys, os, glob, re, subprocess, numpy as np
SR = 48000; B = [(250, 500), (500, 1000), (1000, 2000), (2000, 3500), (3500, 6000), (6000, 9000), (9000, 13000)]
def load(f, a=0, b=None):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
def bands(y):
    n, h = 2048, 480
    if len(y) < 4 * n: return None
    w = np.hanning(n); F = np.lib.stride_tricks.sliding_window_view(y, n)[::h] * w; S = np.abs(np.fft.rfft(F, axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); e = 10 * np.log10(S[:, (f > 150) & (f < 9000)].sum(1) + 1e-20); P = S[e > e.max() - 32].mean(0)
    r = 10 * np.log10(P[(f >= 250) & (f < 1000)].sum() + 1e-20); return np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-20) - r for a, b in B])
CL = {}                                        # voice: (vowels at 3.5-6 kHz, s and sh sounds), None where there is too little of it
def clearness(y):
    try: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from voice_restore import clarity; v, q, _ = clarity(y.astype(np.float64)); return None if v is None else float(v[1]), q
    except ImportError: return None, None
def voices(argv):
    V = {}
    if argv[0] == "--takes":
        for f in sorted(glob.glob("takes/lines/*.wav")):
            m = re.match(r"\d+[a-z]?_(.+?)(?:_v\d+|_[a-z])?\.wav$", os.path.basename(f))
            if m: V.setdefault(m[1], []).append(load(f))
    elif argv[0] == "--clips":
        for c in argv[1:]: V[c] = [load(f"tmp/iso/{c}_voice.wav")]
    else:
        for q in argv:
            n, fs = q.split("=", 1)
            for p in fs.split(","): p = p.split(":"); V.setdefault(n, []).append(load(p[0], *map(float, p[1:3])))
    CL.update({n: clearness(np.concatenate(ys)) for n, ys in V.items()}); return {n: b for n, ys in V.items() if (b := bands(np.concatenate(ys))) is not None}
def muffled(T):
    """{voice: how many dB its 3.5-9 kHz lies under the middle of the others}, only those 8 dB or more under whose vowels or s sounds are dark too (the limits: voice_restore.py CLEAR, SIB)"""
    t = {n: (b[4] + b[5]) / 2 for n, b in T.items()}; dark = lambda n: (c := CL.get(n, (None, None)))[0] is None or c[0] < -28.6 or c[1] is not None and c[1] < -15.8
    return {n: d for n in t if len(t) > 1 and (d := float(np.median([v for k, v in t.items() if k != n]) - t[n])) >= 8 and dark(n)}
if __name__ == "__main__":
    T = voices(sys.argv[1:]); M = muffled(T); print(f"{'dB against 0.25-1 kHz':24s}" + " ".join(f"{a / 1000:g}-{b / 1000:g}k".rjust(8) for a, b in B) + "   vowels  s, sh")
    for n, b in sorted(T.items(), key=lambda q: -(q[1][4] + q[1][5])): print(f"{n:24s}" + " ".join(f"{x:8.1f}" for x in b) + "".join(f"{x:8.1f}" if x is not None else "       -" for x in CL.get(n, (None, None))) + (f"   MUFFLED: 3.5-9 kHz {M[n]:.0f} dB under the others" if n in M else ""))
