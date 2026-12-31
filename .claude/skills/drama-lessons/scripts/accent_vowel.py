#!/usr/bin/env python3
"""The vowel of one word in numbers: the way to judge the accent of a line that is too short for accent_check.py (under 1.2 s).

    python3 accent_vowel.py "<label>=<file>@<from>-<to>" ["<label>=<file>@<from>-<to>" ...]      from-to = the vowel, or the word, in seconds

One line each: the pitch, then the three lowest resonances of the mouth (F1/F2/F3 in Hz) in five equal steps from the start to the end of the loud
voiced part. Give it the vowel without the n or m behind it (their resonances are the nose's, F1 near 350). Always give the same word from a long
line of the same speaker that reads British (accent_check.py) as the reference: the figures belong to a mouth, so they are compared inside one
voice, never across two. Take from-to from the energy of the sound, not from Whisper's word times: a first reading of 'And?' lay on the silence behind it.

Read on C20_GIFTTAG_EN, 2026-12-29, one woman of about 45, first three steps (F1/F2):
    'And?'  American 540/2740, 620/2800, 730/2330 (starts like 'ee', slides down), the same in take and clip; British 1025/1920, new takes 1120/1730 and
            1170/1960 (open from the first moment): proof
    'How'   American starts at 1020/1910, British at 1010/1700, new takes at 830/1630 and 1150/1750: a hint, no proof
    'fast'  American take 850/1790, then 900/1260 and 990/1140; British 830 to 1000 / 1320 to 1500 all the way: the start alone differs, so a hint
F3 tells whether an r is spoken behind a vowel ('there', 'her', 'years', 'under' before a consonant or a pause): an American r pulls it under 2000 Hz for a man
(about 2200 for a woman), a British mouth leaves it at 2400 or higher. An r before a vowel ('your age', 'Sarah') is spoken by both and shows what the r of this
speaker looks like. C20_NEIGHBOUR_EN, 2026-12-30, one British man: 'There' 2520 to 2610, 'her' 2680 to 2730; his r in the middle of 'Sarah' 1900 to 2020. accent_check.py had
called 'There she is. Sarah!' American 1.00 in the take and in the film: no r, so British, and it read British 0.98 once the voices had their even tone and nothing lay under them.
Why: accent_check.py read 'And?' and 'How many?' as American in 12 of 12 cuts, old and new, and so it did with 5 of 8 equally short pieces of lines that are
surely British; a British half sentence joined behind the word did not help either. The editor's ear decides: play old and new one after the other."""
import subprocess, sys, warnings
import numpy as np
warnings.filterwarnings("ignore")


def pcm(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    if not len(x): sys.exit(f"{f}: no sound ({r.stderr.decode(errors='replace')[-200:].strip()})")
    return x


def course(x, b, e, parts=5):
    """median pitch, [(F1, F2, F3) ...], first and last second of the loud voiced part; None when nothing in it is voiced"""
    import parselmouth
    from parselmouth.praat import call
    s = parselmouth.Sound(x, 16000).extract_part(max(0, b - .05), min(len(x) / 16000, e + .05), preserve_times=True)
    it, p, o = s.to_intensity(100, .005), s.to_pitch(.005, 75, 500), []
    for mx in (5200, 5500, 5800):                       # three ceilings: one alone can take two resonances for one
        fm = s.to_formant_burg(.005, 5, mx, .025, 50)
        for t in np.arange(b, e, .005):
            f0 = p.get_value_at_time(t); q = [fm.get_value_at_time(i, t) for i in (1, 2, 3)]
            if f0 == f0 and all(v == v for v in q): o.append((t, f0, *q, call(it, "Get value at time", t, "cubic")))
    if len(o) < 3 * parts: return None
    o = np.array(o); o = o[o[:, 5] > o[:, 5].max() - 9]; o = o[np.argsort(o[:, 0])]
    return float(np.median(o[:, 1])), [tuple(np.median(t[:, 2:5], 0)) for t in np.array_split(o, parts)], o[0, 0], o[-1, 0]


if __name__ == "__main__":
    if len(sys.argv) < 2 or any("=" not in a or "@" not in a for a in sys.argv[1:]): sys.exit(__doc__)
    for a in sys.argv[1:]:
        n, r = a.split("=", 1); f, s = r.rsplit("@", 1); b, e = map(float, s.split("-")); c = course(pcm(f), b, e)
        print(f"{n:28s} " + ("nothing voiced here" if c is None else f"pitch {c[0]:3.0f}   F1/F2/F3 " + "  ".join("%4.0f/%4.0f/%4.0f" % q for q in c[1]) + f"   ({c[2]:.2f}-{c[3]:.2f} s)"))
