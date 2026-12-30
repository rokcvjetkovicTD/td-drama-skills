#!/usr/bin/env python3
"""The hiss rule (R45) on a whole cut: what lies under the voices of a rough cut, read at 1 to 4 kHz in the pauses against the speech,
entry by entry, as air_bed.py --check reads one review copy. roughcut.py runs it after every assembly.

    python3 cut_hiss.py <stems prefix> [<limit dB, default -52>] [--edl edl.json]        (from the ad folder)

The stems are the assembler's (ASM_STEMS=<prefix> in front of assemble_sync.py; roughcut.py sets tmp/<cut name>): <prefix>_dia.wav holds
the clips' own sound, <prefix>_fx.wav what the edit added (the rooms, a bed, spots), both on one scale. For every entry of the edit list
the entry's voice (tmp/voice_polish/<clip>.wav, clips/<clip>.mp4, which holds the voice alone, or tmp/voice_new/<clip>.wav: the one that
fits the stem best) is fitted into the dialogue stem; what is left of that stem is the clip's own sound, and with the fx stem it is everything under the voice there.
speech = the 60th percentile of the voice's 20 ms levels; a pause = no word within 0.4 s. Hiss is steady, so the room counts by its
median and the clip's own sound by the 20th percentile of the pauses, and only where an entry holds a second of pause or more (a cup
or a step in an entry's only short pause is no hiss: C20_OMA_DE S19, a cup set down in 0.3 s of pause, read -41 dB).

Why it exists (C20_OMA_DE rough cut v1, 2026-12-29): every review copy read -53 to -60 dB, the cut built from the same clips read
-45 to -53: an edit list's room "db" is the assembler's scale (dB under the RMS of the loud dialogue samples of the whole cut), not
plan.json's "under" (LU under one clip's voice). With the plan's numbers the rooms came out 4 dB louder than in the review copies
the editor had accepted, and up to 10 dB louder under a softly spoken line. A WARN names the room and by how much to lower its "db"."""
import json, os, subprocess, sys
import numpy as np

SR = 48000

def pcm(f, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.5f}"] if ss else []) + (["-t", f"{t:.5f}"] if t else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)

def lev(x, h=960):
    return 10 * np.log10((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-14)

def main(pre, limit=-52., edl_path="edl.json"):
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    from scipy.ndimage import uniform_filter1d
    try: silent = {x["id"] for x in json.load(open("plan.json", encoding="utf-8")).get("clips", []) if x.get("silent")}
    except Exception: silent = set()
    dia, sr = sf.read(pre + "_dia.wav"); fx, _ = sf.read(pre + "_fx.wav")
    if sr != SR: sys.exit(f"{pre}_dia.wav is at {sr} Hz, the assembler writes {SR}")
    starts, E = json.load(open("tmp/asm_starts.json")), json.load(open(edl_path)); edl = E["clips"]
    if len(starts) != len(edl): sys.exit(f"{edl_path} has {len(edl)} entries, tmp/asm_starts.json {len(starts)}: assemble this edit list first")
    band = butter(4, [1000, 4000], "band", fs=SR, output="sos"); rows = []
    for (f, a, b), e in zip(starts, edl):
        c = os.path.splitext(os.path.basename(f))[0]
        if c in silent or b - a < 1.5: continue
        k1 = round(e["in"] * 24); d = dia[int(a * SR):int(b * SR)]; x = fx[int(a * SR):int(b * SR)]; best = None
        for vf in (f"tmp/voice_polish/{c}.wav", f"clips/{c}.mp4", f"tmp/voice_new/{c}.wav"):      # the voice file this cut was built from: the one that fits the stem (a polished
            if not os.path.exists(vf): continue                                                  # voice and the voice it was made from differ in tone, an older one by 3 ms as well)
            v = pcm(vf, k1 / 24 if k1 else None, b - a); n = min(len(v), len(d))
            if n < SR or np.dot(v[:n], v[:n]) < 1e-6: continue
            r = np.dot(v[:n], d[:n]) / np.sqrt(np.dot(v[:n], v[:n]) * np.dot(d[:n], d[:n]) + 1e-20)
            if best is None or r > best[0] + .02: best = (r, v[:n])
        if best is None or best[0] < .5: continue
        v = best[1]; n = len(v); d, x = d[:n], x[:n]
        g = np.dot(v, d) / np.dot(v, v); ev = lev(g * v) if g > 0 else np.zeros(0)
        if (ev > -45).sum() < 25: continue                                    # no words of this voice in the entry
        sp = np.percentile(ev[ev > -45], 60); quiet = ~(uniform_filter1d((ev > sp - 24).astype(float), 41) > 0)
        if quiet.sum() < 8: continue
        own = d - g * v; r_ = float(np.median(lev(sosfiltfilt(band, x))[quiet]) - sp); ob = lev(sosfiltfilt(band, own))[quiet]
        rows.append({"clip": c, "at": a, "loc": e.get("loc"), "room": r_, "own": float(np.percentile(ob, 20) - sp) if quiet.sum() >= 50 else -99., "own_median": float(np.median(ob) - sp),
                     "whole": float(np.median(lev(x + own)[quiet]) - sp)})
    if not rows: print(f"{pre}: no entry with words and a pause to read"); return rows
    clock = lambda t: f"{int(t // 60)}:{t % 60:05.2f}"
    for r in rows:
        if r["own"] > limit: print(f"WARN hiss cut  {clock(r['at'])} {r['clip']}: the clip's own sound lies steadily at {r['own']:.0f} dB to the speech at 1 to 4 kHz (clean is under {limit:.0f}): "
                                   f"read tmp/{r['clip']}_own.wav there (its median in the pauses {r['own_median']:.0f})")
    rooms = E.get("rooms", {})
    for loc in sorted({r["loc"] for r in rows if r["loc"]}):
        rs = [r for r in rows if r["loc"] == loc]; worst = max(rs, key=lambda r: r["room"]); med = float(np.median([r["room"] for r in rs]))
        if worst["room"] > limit:
            db = rooms.get(loc, {}).get("db")
            print(f"WARN hiss cut  room {loc} ({rooms.get(loc, {}).get('file', '?')}): at 1 to 4 kHz {worst['room']:.0f} dB to the speech at {clock(worst['at'])} ({worst['clip']}), median {med:.0f} over "
                  f"{len(rs)} entries (clean is under {limit:.0f}): between the lines it reads as static and the voice as recorded from far away. Lower its \"db\" by "
                  f"{worst['room'] - limit + 2:.0f}" + (f" (to {db - (worst['room'] - limit + 2):.0f})" if db is not None else "") + "; an edit list's db is not plan.json's \"under\"")
    al = [max(r["room"], r["own"]) for r in rows]; rs = [r["room"] for r in rows]
    print(f"hiss: {len(rows)} entries read; the rooms at 1 to 4 kHz: median {np.median(rs):.0f} dB to the speech, loudest {max(rs):.0f} (limit {limit:.0f}); "
          f"{sum(1 for v in al if v > limit)} entries over; under the voice in the whole band: median {np.median([r['whole'] for r in rows]):.0f} dB")
    return rows

if __name__ == "__main__":
    a = [x for x in sys.argv[1:]]
    if not a or a[0].startswith("--"): sys.exit(__doc__)
    edl = a[a.index("--edl") + 1] if "--edl" in a else "edl.json"
    pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--edl")]
    main(pos[0], float(pos[1]) if len(pos) > 1 else -52., edl)
