#!/usr/bin/env python3
"""Is every place of the finished cut alive between the words? Per place, on the layers of the mix, for a listener on a phone.

    python3 room_gaps.py <voices.wav> <effects.wav> [<music.wav>] --places "hook 0,hallway 28.6,kitchen 104,..." [--events "7:50.5 7:51.9 tag into the box,..."]

For the pauses between the words of each place: how far under the speech the effects layer lies (rooms, own sounds, foley) and how much of the pauses holds nothing over -45 dB there.
WARN room = a place with 3 s of pauses or more, and more than half of them empty: only the voice and the music are left, and it is heard as a voice laid on pictures. A low-passed room hum does
not count: a phone does not play it. C20_GIFTTAG_EN was sent back with 'more attention to sound design' while every clip had passed its own checks: the first act 0 to 29 % empty, the kitchen
explanation 82 % of 27 s, the dinner 70 % of 16 s, the call 59 %, the front door 56 %. A place without pauses (a narrator all through, a monologue) reads empty and is not warned about. What fills a place, in this order: HappyWan's own sounds of its clips (own_sound.py, dehiss.py; a list with own_db -60 threw them away), one source
the story has (the family next door, the street behind the open door), then a library bed. An empty pause that is meant (everybody stops when she walks in) stays, and is named to the editor.
--events: each action the way the ear weighs it (K-weighted, 125 ms, against the speech): foreground 14 to 18 dB under, small 19 to 24 (process.md 7, Levels). Never judge it by a percentile
or by 10 ms: those read 10 dB off in either direction."""
import sys
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import lfilter
SR, H = 48000, 480; sec = lambda s: sum(float(v) * 60 ** i for i, v in enumerate(reversed(s.split(":")))); T = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"
lev = lambda x: 10 * np.log10((x[:len(x) // H * H].reshape(-1, H) ** 2).mean(1) + 1e-12)
kw = lambda x: lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x))


def main():
    A = sys.argv[1:]; opt = {}
    for k in ("--places", "--events"):
        if k in A: i = A.index(k); opt[k] = A[i + 1]; del A[i:i + 2]
    if len(A) < 2: sys.exit(__doc__)
    X = [sf.read(f, dtype="float32", always_2d=True) for f in A[:3]]
    if any(sr != SR for _, sr in X): sys.exit("the layers must be 48 kHz")
    n = min(len(x) for x, _ in X); v, e, *m = (x[:n].mean(1) for x, _ in X); V, E = lev(v), lev(e); M = lev(m[0]) if m else None
    sp = np.percentile(V[V > -45], 60); quiet = ~(uniform_filter1d((V > sp - 24).astype(float), 41) > 0); P = [(" ".join(q.split()[:-1]), sec(q.split()[-1])) for q in opt.get("--places", "the film 0").split(",") if q.strip()]; low = []
    for (name, a), b in zip(P, [p[1] for p in P[1:]] + [n / SR]):
        i, j = int(a * 100), min(len(V), int(b * 100)); g = quiet[i:j]
        if g.sum() < 50: print(f"{name:22s} {T(a)}-{T(b)}  hardly a pause"); continue
        d = E[i:j][g] - sp; empty = 100 * (d < -45).mean(); low += [name] if empty > 50 and g.sum() >= 300 else []
        print(f"{name:22s} {T(a)}-{T(b)}  pauses {g.sum() / 100:5.1f} s  rooms and effects {np.median(d):6.1f} dB to the speech, empty {empty:3.0f} %" + (f", music {np.median(M[i:j][g] - sp):6.1f}" if m else ""))
    if low: print("WARN room: more than half of the pauses hold only voice and music in: " + ", ".join(low))
    if "--events" in opt:
        f = lambda x: -0.691 + 10 * np.log10(np.convolve((kw(x)[:len(x) // H * H].reshape(-1, H) ** 2).mean(1), np.ones(12) / 12, "same") + 1e-12); FV, FE = f(v), f(e); say = 10 * np.log10(np.mean(10 ** (FV[FV > np.percentile(FV[FV > -50], 50)] / 10)))
        for q in opt["--events"].split(","):
            a, b, *w = q.split(); i, j = int(sec(a) * 100), int(sec(b) * 100); k = i + int(np.argmax(FE[i:j])); d = FE[k] - say; print(f"  {T(sec(a))} {' '.join(w):28s} {d:6.1f} dB to the speech at {T(k / 100)}" + ("  WARN loud" if d > -12 else "  WARN not heard" if d < -26 else ""))


if __name__ == "__main__": main()
