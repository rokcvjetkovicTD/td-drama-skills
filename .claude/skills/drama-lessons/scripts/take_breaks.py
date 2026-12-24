#!/usr/bin/env python3
"""Where a voice breaks for a moment: a loud vowel loses its period for 25 to 250 ms in the middle of a phrase and comes back.
The ear hears a skip in the word. The video model copies it, so it is checked on the guide take, before a clip is paid.

    python3 take_breaks.py <file.wav|mp3|mp4>[@<start>+<seconds>] ...      any audio: takes, Audio 1, a clip's voice
    python3 take_breaks.py --clip <clip_id>                                the guide lines of tmp/dlg/<clip_id>_plan.json
    python3 take_breaks.py --compare <file@start+s> <file@start+s> ...     several recordings of one line: fewest breaks first

Why (C20_GIFTTAG_EN L07j, 2026-12-24): in the take of 'You will think I'm crazy.' the voice fell from 207 to 100 Hz for
50 ms in 'will' and 90 ms in 'think'. take_squeak.py passed it (it looks for squeals of 0.25 s and more, whispers and
wrong words), the clip came back with both breaks and with 'think' squeezed to 0.12 s, and the editor heard the skip.
A second recording of the same line, already paid for, had none.

How: 5 ms steps, 36 ms windows, 70 to 1000 Hz. The period each frame should have comes from the regular frames within 0.25 s;
a place is listed when the correlation at that period falls under 0.5 while the level stays within 6 dB of the loud speech:
'inside' = regular voice within 50 ms on both sides, 'start' = the first 70 ms or more of a word in a running phrase.
It is a list of places to LISTEN to, not a verdict: cries, hard starts and a glottal t ('wasn't', 'thought you') are listed
too (the ad's 34 line takes, 217 s: 19 places in 14 lines). Two places within 0.35 s are marked SKIP: of the 34 only the line the
editor had heard; of 45 clip voices also three loud or breathy moments nobody had objected to."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 16000
_BP = butter(4, [70, 1000], "bandpass", fs=SR, output="sos")

def load(f, a=0.0, d=None):
    c = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).astype(float)

def _track(y, lo=70, hi=420, hop=.005, win=.036):
    z = sosfiltfilt(_BP, y); n, h = int(win * SR), int(hop * SR); l1, l2 = SR // hi, SR // lo; m = n + 2 * l2; z = np.pad(z, (m // 2, m)); k = np.arange(l1, 2 * l2); e, R = [], []
    for i in range(0, len(y), h):
        a = z[i:i + n + 2 * l2]; x = a[:n]; ex = (x ** 2).sum() + 1e-9; cs = np.concatenate([[0], np.cumsum(a ** 2)])
        c = np.correlate(a[l1:], x, "valid")[:len(k)]; R.append(c / np.sqrt(ex * (cs[k + n] - cs[k]) + 1e-9)); e.append(10 * np.log10(ex / n + 1e-12))
    return np.array(e), np.array(R), l1, l2

def breaks(y):
    """[(second, ms, lowest correlation, level against the loud speech, 'inside' or 'start')]"""
    if len(y) < SR // 4: return []
    e, R, l1, l2 = _track(y); ref = np.percentile(e, 95); f0 = np.zeros(len(e))
    for i in np.where(R[:, :l2 - l1].max(1) > .86)[0]:                  # the shortest lag close to the best one: never an octave too low
        r = R[i][:l2 - l1]; j = int(np.argmax(r > r.max() - .05)); j += int(np.argmax(r[j:j + 12])); f0[i] = SR / (l1 + j)
    good = (f0 > 0) & (e > ref - 16); r1 = np.full(len(e), np.nan)
    for i in np.where(e > ref - 16)[0]:
        nb = f0[max(0, i - 50):i + 51]; nb = nb[nb > 0]
        if len(nb) >= 6: p = SR / np.median(nb); r1[i] = R[i][max(int(p * .8) - l1, 0):int(p * 1.25) - l1 + 1].max()
    bad = (np.nan_to_num(r1, nan=1.0) < .7) & (e > ref - 9); out = []; i = 0
    while i < len(e):
        if not bad[i]: i += 1; continue
        j = i
        while j + 1 < len(e) and (bad[j + 1] or (j + 2 < len(e) and bad[j + 2])): j += 1
        ms, r, lev = (j - i + 1) * 5, float(np.nanmin(r1[i:j + 1])), float(np.median(e[i:j + 1]) - ref); dip = e[max(0, i - 6):j + 7].min() - ref
        inside = ms >= 25 and dip > -14 and good[max(0, i - 10):i].sum() >= 4 and good[j + 1:j + 13].sum() >= 6
        start = ms >= 70 and good[max(0, i - 50):i].sum() >= 6 and good[j + 1:j + 41].sum() >= 12
        if ms <= 250 and r < .5 and lev > -6 and (inside or start): out.append((round(i * .005, 2), ms, round(r, 2), round(lev, 1), "inside" if inside else "start"))
        i = j + 1
    return out

def skip(b): return any(q[0] - (p[0] + p[1] / 1000) <= .35 for p, q in zip(b, b[1:]))

def words_at(words, b):
    """the words (start, end, word) around one place, from a Whisper list"""
    return "/".join(w[2].strip(".,!?") for w in words or [] if w[0] - .08 <= b[0] + b[1] / 2000 <= w[1] + .08)

def show(b, words=None):
    s = "; ".join(f"{x[0]:.2f} s ({x[1]} ms{', ' + words_at(words, x) if words and words_at(words, x) else ''})" for x in b)
    return ("SKIP " if skip(b) else "LISTEN " if b else "OK ") + (s or "no break")

def _arg(a):
    f, _, r = a.partition("@"); s, _, d = r.partition("+"); return f, float(s or 0), float(d) if d else None

def clip_lines(cid):
    """(line number, speaker, text, file, breaks) for each guide line of a clip"""
    for x in json.load(open(f"tmp/dlg/{cid}_plan.json")).get("lines", []):
        f = x["file"] if os.path.exists(x["file"]) else os.path.join("tmp/dlg", os.path.basename(x["file"]))
        if os.path.exists(f): yield x.get("n", x.get("line", "")), x["speaker"], x.get("text", ""), f, breaks(load(f))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(__doc__)
    if a[0] == "--clip":
        for n, who, text, f, b in clip_lines(a[1]): print(f"{who:10s} {show(b)} | {text[:70]} | {f}")
    elif a[0] == "--compare":
        for f, b in sorted(((x, breaks(load(*_arg(x)))) for x in a[1:]), key=lambda t: (skip(t[1]), len(t[1]), sum(q[1] for q in t[1]))): print(f"{f}: {show(b)}")
    else:
        for x in a: print(f"{x}: {show(breaks(load(*_arg(x))))}")
