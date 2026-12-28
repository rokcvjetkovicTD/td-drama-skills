#!/usr/bin/env python3
"""Engagement cut on the edit list of a finished rough cut (R30, R49; made on C20_NEIGHBOUR_EN v9 > v10, 2026-12-28:
41 pauses shortened, 9:20 > 8:39, no word lost). Frames go only at shot changes, off the end of the outgoing shot and
off the start of the incoming one; nothing is re-encoded and every other frame stays the same.
Run from the ad folder, right after roughcut.py built <old.mp4> from edl.json (tmp/asm_starts.json is that cut's).

  pace_edl.py scan  <edl.json> <old.mp4> [--min 0.6]    every pause, read from the clean voices, with the shot changes in
                                                        it and the SOUNDS in it (a laugh, a step, a door): look at the
                                                        frames of each pause before you decide
  pace_edl.py apply <trims.json> <edl.json>             the new edl.json (the old one is kept as tmp/edl_before_pace.json);
                                                        prints every sound a trim would cut away
  (roughcut.py edl.json <new.mp4>)
  pace_edl.py check <trims.json> <old.mp4> <new.mp4>    every kept frame equal to its old frame, the last word's sound at
                                                        every new join, a sheet of the joins (tmp/pace_joins_<n>.png)
trims.json: [{"cut": 40.21, "tail": 0, "head": 13, "why": "he already looks at her"}, ...]
  cut = the shot change in the old cut (s); tail / head = frames off the outgoing / incoming shot.
Clean voices: tmp/voice_new/<clip>.wav, else --voice "<pattern with {clip}>", else the clip's own sound.
Keep: 0.05 to 0.3 s after the last word, 0.1 to 0.4 s before the next, the 2 to 5 s beat of a turn, every place the
editor fixed. A trim that starts right on the shot change can clip the end of the last word: apply carries that sound on
over the next shot (tmp/edl_pace/<clip>.mov, picture copied)."""
import json, math, os, shutil, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor

FPS, SR = 24, 48000
T5 = lambda n: math.floor(n / FPS * 1e5) / 1e5                         # assemble_sync's rounding: never over the frame
fr = lambda v: int(round(v * FPS))
clip = lambda e: os.path.splitext(os.path.basename(e["file"]))[0]
db = lambda x: 10 * np.log10(np.mean(np.square(x)) + 1e-12) if len(x) else -120.0
clock = lambda t: f"{int(t // 60)}:{t % 60:05.2f}"
VOICE = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else "tmp/voice_new/{clip}.wav"
MIN = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 0.6

def pcm(f, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def voice(e):
    f = VOICE.replace("{clip}", clip(e)); return f if os.path.exists(f) else e["file"]
def entries(edl):
    E, S = json.load(open(edl)), json.load(open("tmp/asm_starts.json"))
    if len(E["clips"]) != len(S): sys.exit(f"{edl} has {len(E['clips'])} entries, tmp/asm_starts.json {len(S)}: build this edl with roughcut.py first")
    return E, [(fr(a), fr(b)) for _, a, b in S]
def shots(mp4):
    """frame-exact shot changes: a jump against its 20 neighbours in the picture and in the colours"""
    import cv2
    out = f"tmp/pace_shots_{os.path.basename(mp4)[:-4]}.json"
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(mp4): return json.load(open(out))
    c, p, D, H = cv2.VideoCapture(mp4), None, [], []
    while True:
        ok, x = c.read()
        if not ok: break
        s = cv2.resize(x, (90, 160), interpolation=cv2.INTER_AREA).astype(np.float32)
        h = np.concatenate([np.histogram(s[..., k], 16, (0, 256))[0] for k in range(3)]).astype(np.float32) / 14400
        if p is not None: D.append(float(np.abs(s - p).mean())); H.append(float(np.abs(h - q).sum()))
        p, q = s, h
    D, cuts = np.array(D), [0]
    for i in range(len(D)):
        med = np.median(np.r_[D[max(0, i - 10):i], D[i + 1:i + 11]])
        if D[i] > 14 and D[i] > 3.2 * med + 4 and H[i] > .35 and D[i] == D[max(0, i - 3):i + 4].max(): cuts.append(i + 1)
    json.dump(cuts, open(out, "w")); return cuts
def ranges(trims, S):
    """[first frame out, first frame back, why, needs the word's tail]; a cut must sit on a join or on a shot change"""
    R = []
    for t in sorted(json.load(open(trims)), key=lambda t: t["cut"]):
        k = min(CUTS or [fr(t["cut"])], key=lambda c: abs(c - t["cut"] * FPS))
        if abs(k / FPS - t["cut"]) > .06: sys.exit(f"no shot change at {t['cut']} s (the nearest: {k / FPS:.2f} s)")
        R.append([k - t.get("tail", 0), k + t.get("head", 0), t.get("why", "")])
    for a, b in zip(R, R[1:]):
        if a[1] > b[0]: sys.exit(f"two trims overlap at {clock(b[0] / FPS)}")
    return R
def sounds(E, S, a, b, cache):
    """what is loud in frames a to b of the cut although nobody speaks: [(s, dBFS)], 50 ms steps, over -40 dBFS"""
    out = []
    for e, (A, B) in zip(E["clips"], S):
        if B <= a or A >= b: continue
        for f in (e["file"], voice(e)): cache.setdefault(f, pcm(f, 16000))
        for t in np.arange(max(a, A) / FPS, min(b, B) / FPS - .049, .05):
            k = int((t - A / FPS + e["in"]) * 16000); x, v = db(cache[e["file"]][k:k + 800]), db(cache[voice(e)][k:k + 800])
            if x > -40: out.append((round(float(t), 2), round(x), "voice" if v > -40 else "sound"))
    return out
def merged(ev):
    o = []
    for t, x, w in ev:
        if o and t - o[-1][1] < .12 and o[-1][3] == w: o[-1][1] = t; o[-1][2] = max(o[-1][2], x)
        else: o.append([t, t, x, w])
    return ", ".join(f"{w} {clock(a)}-{clock(b + .05)} ({x} dB)" for a, b, x, w in o)

def scan(edl, mp4):
    E, S = entries(edl); C = shots(mp4); T = S[-1][1] * 100 // FPS + 1; on = np.zeros(T, bool)
    with ThreadPoolExecutor(4) as p: V = list(p.map(lambda e: pcm(voice(e), 16000), E["clips"]))
    for e, (A, B), x in zip(E["clips"], S, V):
        l = 10 * np.log10((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1) + 1e-12)
        if l.max() < -60: continue
        r = l > np.percentile(l[l > np.percentile(l, 97) - 20], 60) - 26
        for keep, n in ((True, 18), (False, 7)):                        # bridge holes under 0.18 s, drop blips under 0.07 s
            i = 0
            while i < len(r):
                j = i
                while j < len(r) and r[j] == r[i]: j += 1
                if r[i] != keep and j - i < n and i > 0 and j < len(r): r[i:j] = keep
                i = j
        i, k = int(A / FPS * 100), int(e["in"] * 100); w = r[k:k + int((B - A) / FPS * 100)]; on[i:i + len(w)] = w
    i, n, tot, cache = 0, 0, 0, {}
    while i < T:
        j = i
        while j < T and on[j] == on[i]: j += 1
        if not on[i] and (j - i) / 100 >= MIN:
            a, b = i / 100, j / 100; tot += b - a; q = [c for c in C if a <= c / FPS <= b]
            print(f"#{n:<3d} {clock(a)}-{clock(b)} {b - a:5.2f} s | shot changes {' '.join(f'{c / FPS:.2f}' for c in q) or '- (inside one shot: leave it)'}"
                  + (f" | {merged(sounds(E, S, fr(a + .15), fr(b - .1), cache))}" if q else "")); n += 1
        i = j
    print(f"{n} pauses of {MIN} s or more, {tot:.0f} s of {T / 100:.0f} s")

def apply(trims, edl):
    import soundfile as sf
    E, S = entries(edl); R = ranges(trims, S); cache = {}; os.makedirs("tmp/edl_pace", exist_ok=True)
    shutil.copy(edl, "tmp/edl_before_pace.json"); shutil.copy("tmp/asm_starts.json", "tmp/asm_starts_before_pace.json")
    for a, b, w in R:
        ev = sounds(E, S, a, b, cache)
        if ev: print(f"LOOK {clock(a / FPS)}: goes with this trim: {merged(ev)}")
    new, first = [], {}
    for i, (c, (A, B)) in enumerate(zip(E["clips"], S)):
        k, src, cut = math.ceil(c["in"] * FPS - 1e-3), c["file"], [r for r in R if r[0] < B and r[1] > A]
        # a word whose end still sounds in the first 0.12 s that go: carried on over the next shot
        v = [pcm(voice(c)), pcm(src)] if cut else []; loud = np.percentile(np.abs(v[0]), 99) if cut else 0; tails = []
        for r in cut:
            p = int((r[0] - A + k) / FPS * SR)
            if r[0] >= A and r[1] < B and max(db(y[p:p + int(.06 * SR)]) for y in v) > 20 * np.log10(loud + 1e-9) - 36: tails.append(r)
        if tails:
            x = v[1]; n = int(.25 * SR); m = int(.12 * SR); w = np.ones(n); w[m:] = np.linspace(1, 0, n - m)
            for r in tails:
                p, q = int((r[0] - A + k) / FPS * SR), int((r[1] - A + k) / FPS * SR); x[q:q + n] += x[p:p + n] * w
            o = f"tmp/edl_pace/{clip(c)}"; sf.write(o + ".wav", x.astype(np.float32), SR, subtype="FLOAT")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-i", o + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s24le", o + ".mov"], check=True)
            src = o + ".mov"; print(f"word end carried over the cut in {clip(c)}: {', '.join(clock(r[0] / FPS) for r in tails)}")
        p = A
        for a, b in [(max(r[0], A), min(r[1], B)) for r in cut] + [(B, B)]:
            if a > p:
                first.setdefault(i, len(new)); new.append({**c, "file": src, "in": T5(p - A + k), "out": T5(a - 1 - A + k)})
                if a - p < 12: print(f"WARN a piece of {a - p} frames at {clock(p / FPS)} (R41: 12 or more)")
            p = max(p, b)
    for s in E.get("spots", []):                                         # their t stays in the clip's own seconds
        s["clip"] = next((n for n in range(first[s["clip"]], len(new)) if clip(new[n]) == clip(E["clips"][s["clip"]]) and new[n]["in"] - 1e-3 <= s["t"] <= new[n]["out"] + .05), first[s["clip"]])
    E["clips"] = new; json.dump(E, open(edl, "w"), indent=1)
    print(f"{len(R)} places, {sum(b - a for a, b, _ in R) / FPS:.1f} s off; {len(new)} entries in {edl}. Now roughcut.py, then pace_edl.py check")

def check(trims, old, new):
    import cv2
    R = ranges(trims, None); w, h = 96, 171
    def grey(f): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", "-i", f, "-an", "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w)
    with ThreadPoolExecutor(4) as p: a, b, x, y = [q.result() for q in (p.submit(grey, old), p.submit(grey, new), p.submit(pcm, old, 16000), p.submit(pcm, new, 16000))]
    keep = np.ones(len(a), bool)
    for r in R: keep[r[0]:r[1]] = False
    keep = np.flatnonzero(keep); n = min(len(b), len(keep)); d = np.array([np.abs(b[i].astype(np.int16) - a[keep[i]]).mean() for i in range(n)]); bad = np.flatnonzero(d > 3)
    print(f"{len(a)} > {len(b)} frames, expected {len(keep)}; other picture than before on {len(bad)} frames" + (f", first at {clock(bad[0] / FPS)}" if len(bad) else ""))
    J, off = [], 0
    for r0, r1, why in R:
        q = r0 - off; off += r1 - r0; J.append(q)
        o = [db(x[int((r0 / FPS + t) * 16000):int((r0 / FPS + t + .04) * 16000)]) for t in np.arange(-.12, .161, .04)]
        m = [db(y[int((q / FPS + t) * 16000):int((q / FPS + t + .04) * 16000)]) for t in np.arange(-.12, .161, .04)]
        if any(u > -40 and v < u - 8 for u, v in zip(o, m)): print(f"LOOK {clock(q / FPS)}: a sound ends earlier than before: old {' '.join(f'{v:.0f}' for v in o)} new {' '.join(f'{v:.0f}' for v in m)}")
    c, cells = cv2.VideoCapture(new), []
    for q in J:
        row = []
        for t in (-7, -4, -1, 0, 3, 6):
            c.set(cv2.CAP_PROP_POS_FRAMES, q + t); ok, f = c.read(); f = cv2.resize(f, (112, 199), interpolation=cv2.INTER_AREA) if ok else np.zeros((199, 112, 3), np.uint8)
            if t == 0: cv2.line(f, (1, 0), (1, 199), (0, 0, 255), 4)
            if t == -7: cv2.putText(f, clock(q / FPS), (3, 14), 0, .42, (0, 0, 0), 3); cv2.putText(f, clock(q / FPS), (3, 14), 0, .42, (0, 255, 255), 1)
            row.append(f)
        cells.append(np.pad(np.hstack(row), ((3, 3), (6, 6), (0, 0))))
    while len(cells) % 3: cells.append(cells[0] * 0)
    rows = [np.hstack(cells[i:i + 3]) for i in range(0, len(cells), 3)]
    for i in range(0, len(rows), 7): cv2.imwrite(f"tmp/pace_joins_{i // 7}.png", np.vstack(rows[i:i + 7])); print(f"look at tmp/pace_joins_{i // 7}.png")
    print("then: the words of both cuts against each other, arc_sheet.py --sections (PACE), and old_vs_new.py for the editor (L532)")

if __name__ == "__main__":
    A = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] not in ("--min", "--voice")]
    if len(A) < 3 or A[0] not in ("scan", "apply", "check"): sys.exit(__doc__)
    CUTS = None
    if A[0] == "scan": scan(*A[1:3])
    elif A[0] == "apply":
        import glob
        c = sorted(glob.glob("tmp/pace_shots_*.json"), key=os.path.getmtime)
        if not c: sys.exit("run pace_edl.py scan first: it finds the shot changes")
        CUTS = json.load(open(c[-1])); apply(*A[1:3])
    else: CUTS = shots(A[2]); check(*A[1:4])
