#!/usr/bin/env python3
"""Whose recording is every voice in the film? For an ad made with ElevenLabs takes in which a speaker was recast (half a minute, free, no model).

    python3 voice_source.py                              from the ad folder: every line file, every guide handed to HappyWan, every spot of edl_final.json (or edl.json)
    python3 voice_source.py --also Sarah=<file>[@<from>-<to>] ...     and a sound laid straight into the film, with its speaker: the voice-over, a phone line, that stretch of the finished cut's layer

A recast leaves two series of takes that say the same words: transcript, captions, levels and every quality meter pass with either. C20_NEIGHBOUR_EN (2026-12-30): Sarah and James were
recast in the first two days; twelve days later, at version 21, the editor asked where the voice-over at the end came from: from the dropped first Sarah, and a phone line of the dropped first
James stood in the film too. Both had been cut again late (a line re-cut, the ending restored) out of takes/<scene>_iso.mp3, the name one reaches for first.
How: the sound is laid over every take (its samples); a take's .json names the voices in it (voice_segments), voices.json the voice each speaker has now. The best place in the takes that hold
the speaker's own voice is compared with the best place in all others, over the whole file: 1.00 a plain cut, 0.4 to 0.9 restored, filtered or re-timed, and chance reaches 0.5 on a short word,
so one number alone says nothing (500 to 2000 Hz: below that two voices of one pitch fit each other).
WARN dropped  another take fits clearly better: a voice that speaker no longer has. Cut the line from the right take.
WARN no line  a stretch of a guide that is none of the files in takes/lines but a plain cut of a take that holds a dropped voice: made before the recast; look at that take.
unclear       both sides at chance: spoken by HappyWan (then its guide counts, and the guides are checked), or a take without a .json.
Right after a recast the dropped voice's own files go to takes/dropped/ (they stay readable here); a series with several speakers stays for the others only."""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.fft import irfft, rfft
SR = 4000; AUDIO = (".mp3", ".wav", ".flac", ".m4a"); T = lambda s: f"{int(s // 60)}:{s % 60:05.2f}"


def rd(f, a=None, b=None):
    cut = (["-ss", str(a)] if a is not None else []) + (["-t", str(b - a)] if b is not None else [])
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *cut, "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=500", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)


def spoken(y, gap=.35, most=2.5):                                                                    # the stretches with speech in them, 0.25 to 2.5 s each
    if len(y) < SR // 4: return []
    e = np.convolve(y ** 2, np.ones(80) / 80, "same"); on = np.nonzero(e > e.max() * .004)[0]; cut = np.nonzero(np.diff(on) > gap * SR)[0]; R = []
    for a, b in zip(on[np.r_[0, cut + 1]], on[np.r_[cut, len(on) - 1]]): R += [(s, min(s + int(most * SR), b)) for s in range(a, b, int(most * SR))]
    return [(a, b) for a, b in R if b - a > .25 * SR]


class Pool:                                                                                          # many sounds in one row, its spectrum kept: one search costs a tenth of a second
    def __init__(self, files, load):
        self.files, self.at, x, n = files, [], [], 0
        for f, y in zip(files, load(files)): self.at.append((n, n + len(y))); x += [y, np.zeros(3 * SR, np.float32)]; n += len(y) + 3 * SR
        x = np.concatenate(x); self.N = 1 << int(np.ceil(np.log2(len(x) + 3 * SR))); self.X = rfft(x, self.N); self.e = np.cumsum(np.r_[0., x.astype(np.float64) ** 2]); self.n = len(x)
    def find(self, y):                                                                               # the best place in every file: [(match, file number, second in it)]
        c = np.abs(irfft(self.X * np.conj(rfft(y, self.N)), self.N))[:self.n - len(y)]; q = c / np.sqrt((self.e[len(y):-1] - self.e[:-len(y) - 1]) * float((y.astype(np.float64) ** 2).sum()) + 1e-6); R = []
        for k, (a, b) in enumerate(self.at):
            z = q[a:max(a + 1, b - len(y))]; i = int(np.argmax(z)); R.append((float(z[i]), k, i / SR))
        return R


def main():
    also = [a for a in sys.argv[1:] if "=" in a]
    if "-h" in sys.argv or "--help" in sys.argv or not (os.path.exists("voices.json") and os.path.isdir("takes")): sys.exit(__doc__)
    V = {k: (v if isinstance(v, str) else v.get("voice_id") or v.get("id")) for k, v in json.load(open("voices.json")).items()}; ids, home = {}, {}
    for j in sorted(glob.glob("takes/**/*.json", recursive=True), key=len, reverse=True):               # the longest name first: L04_91.json before L04.json
        try: d = json.load(open(j)); v = {s["voice_id"] for s in d["voice_segments"]}
        except Exception: continue
        home.setdefault(os.path.dirname(j), []).append(v); F = [f for f in glob.glob(glob.escape(j[:-5]) + "*") if f.endswith(AUDIO) and f not in ids]
        for f in F: ids[f] = v
    if not ids: sys.exit("no take in takes/ has a .json with voice_segments beside it: nothing to compare with (an ad whose voices HappyWan makes needs no such check)")
    for d, v in home.items():                                                                        # a take without a .json in a folder of one voice
        if len(v) > 1 and len(set.union(*v)) == 1: ids.update({f: v[0] for f in glob.glob(glob.escape(d) + "/*") if f.endswith(AUDIO) and f not in ids})
    iso = {re.sub(r"_iso.*$", "", os.path.splitext(f)[0]) for f in ids if "_iso" in os.path.basename(f)}; F = sorted(f for f in ids if f.endswith("_iso.mp3") or f.endswith("_iso.wav") or os.path.splitext(f)[0] not in iso and "_iso" not in f and "phone" not in f)
    lines = sorted(f for f in glob.glob("takes/lines/*.wav") if re.match(r"\d+_", os.path.basename(f))); bad = 0
    name = lambda f: next((n for n in sorted(V, key=len, reverse=True) if re.search(rf"(^|[_\W]){re.escape(n)}([_\W]|$)", os.path.basename(f), re.I)), None)
    with ThreadPoolExecutor(4) as E:
        load = lambda q: list(E.map(rd, q)); takes = Pool(F, load); L = Pool(lines, load) if lines else None; jobs = [(f, name(f), None, None) for f in lines if name(f)]
        for e in ("edl_final.json", "edl.json"):
            if os.path.exists(e): jobs += [(s["file"], name(s["file"]), None, None) for s in json.load(open(e)).get("spots", []) if name(s["file"]) and os.path.exists(s["file"])]; break
        for a in also:
            who, f = a.split("=", 1); m = re.fullmatch(r"(.+)@([\d.]+)-([\d.]+)", f); jobs.append((m[1], who, float(m[2]), float(m[3])) if m else (f, who, None, None))
            if who not in V: sys.exit(f"{who} is not in voices.json: {', '.join(V)}")
        def trace(job):
            f, who, a, b = job; y = rd(f, a, b); own = other = w = 0.; where = {}
            for p, q in spoken(y):
                R = takes.find(y[p:q]); o = max([r for r in R if V[who] in ids[F[r[1]]]], default=(0., None, 0.)); x = max([r for r in R if V[who] not in ids[F[r[1]]]], default=(0., None, 0.)); n = q - p
                own += o[0] * n; other += x[0] * n; w += n; k = max(o, x); where[F[k[1]]] = where.get(F[k[1]], 0) + n * (k[0] - min(o[0], x[0]))
            return job, own / (w or 1), other / (w or 1), max(where, key=where.get) if where else "nothing"
        unclear = 0
        for (f, who, a, b), own, other, where in E.map(trace, jobs):
            lab = f + (f"@{a:g}-{b:g}" if a is not None else "")
            if other > own + .08: bad += 1; print(f"WARN dropped  {lab}: {who} fits {where} ({other:.2f}), her or his own takes only {own:.2f}")
            elif own < other + .08: unclear += 1; print(f"unclear       {lab}: {who}, own takes {own:.2f}, others {other:.2f}")
            elif f not in lines: print(f"ok            {lab}: {who}, {where} ({own:.2f}, others {other:.2f})")
        print(f"{len(lines)} line files and {len(jobs) - len(lines)} other sounds against {len(F)} takes"); use = {}
        for j in glob.glob("comfy*/**/*.json", recursive=True):                                          # Audio 1 of every order is its guide; the samples behind it are not lines
            try: d = json.load(open(j))
            except Exception: continue
            for q in d if isinstance(d, list) else [d]:
                if isinstance(q, dict) and q.get("audio") and q.get("out"):
                    a = q["audio"][0] if isinstance(q["audio"], list) else q["audio"]
                    if isinstance(a, str) and os.path.exists(a): use.setdefault(a, os.path.splitext(os.path.basename(q["out"]))[0])
        def guide(a):
            y = rd(a); R = []
            for p, q in spoken(y, .15) if L else []:
                if max(L.find(y[p:q]))[0] < .9: s, k, t = max(takes.find(y[p:q])); R += [(p / SR, F[k], t)] if s >= .95 and ids[F[k]] - set(V.values()) else []
            return a, R
        for a, R in E.map(guide, sorted(use)):
            if R: bad += 1; print(f"WARN no line  {use[a]}, its guide: " + ", ".join(f"{T(t)} is {k} at {T(u)}" for t, k, u in R[:4]))
        print(f"{len(use)} guides"); print(f"{bad} to look at" if bad else "VOICE SOURCE OK: every voice comes from its speaker's own takes" + (f" ({unclear} unclear, see above)" if unclear else ""))


if __name__ == "__main__": main()
