#!/usr/bin/env python3
"""The voice chain "raw": a clip keeps the sound HappyWan made for it, voice, room and events together, with one gain and nothing else.

Why (editor 2026-12-30, C20_JACKET_EN, on the pilot's two files, the finished one and the raw one: 'Surova različica iz Wana je zelo
dobra, bravo! Nadaljujemo v tej smeri.'; the same day: what native Wan makes is the best quality, it understands the context best when
it makes the whole scene). Nothing is separated, restored, cleaned or laid under it: no voice_restore.py, no bed, no own_sound.py.

    python3 raw_sound.py <clip_id> <raw.mp4> [--silent]        from the ad folder; finish_wan.sh runs it when plan.json "voice_chain" is "raw"

A spoken clip gets one gain that brings its words to -16 LUFS, read on its loud blocks alone (the 400 ms blocks within 10 LU of the
loudest: in a clip with one short line the usual gate lets the room in, and C20_JACKET_EN S01 read -30 LUFS for a line at -22), and
never more than its highest peak allows under -1.5 dB: no limiter, so nothing is pressed (S01: +5.3 dB, the peak decided; the level
of the film is set once, on the whole cut). A clip without speech (--silent) is set so that its room, the floor of its sound (the
20th percentile of its 100 ms levels), lies where the room of the ad's spoken clips lies after their gain (tmp/raw_gains.json; 5 dB
before the first spoken clip): with the middle gain of the spoken clips instead, three clips without speech stood 7 dB over the
dialogue beside them and the room jumped at the cut (C20_JACKET_EN intro 1, 2026-12-30). It writes what finish_wan.sh needs: tmp/iso/<clip>_src.wav (the
untouched sound), tmp/voice_new/<clip>.wav and tmp/iso/<clip>_voice.wav (the levelled sound) and raw/<clip>_clean.mp4 (the picture with it).
What this chain cannot do: the rooms of two clips are not the same room, so a cut between them can jump; read every join of a sequence
(scene_check.py seq) and name a jump to the editor before any repair is laid over it."""
import json, math, os, re, statistics, subprocess, sys

def meter(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    p = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)
    v = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = [float(x) for x in re.findall(r"\bM:\s*(-?[0-9.]+)", v)]; m = [x for x in m if x > -70]
    if not m: return None, (float(p[-1]) if p else None)
    top = [x for x in m if x > max(m) - 10]
    return 10 * math.log10(sum(10 ** (x / 10) for x in top) / len(top)), (float(p[-1]) if p else None)

def floor(f, gain=0.0):
    """the room of a clip: the 20th percentile of its 100 ms levels (dBFS), after a gain"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    import array
    x = array.array("f"); x.frombytes(r[:len(r) // 4 * 4]); n = len(x) // 4800
    if n < 5: return None
    v = sorted(10 * math.log10(sum(y * y for y in x[i * 4800:(i + 1) * 4800]) / 4800 + 1e-12) for i in range(n))
    return v[int(0.2 * (n - 1))] + gain

def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    c, raw, silent = a[0], a[1], "--silent" in a
    for d in ("tmp/iso", "tmp/voice_new", "raw"): os.makedirs(d, exist_ok=True)
    src = f"tmp/iso/{c}_src.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s24le", src], check=True)
    book = "tmp/raw_gains.json"; G = json.load(open(book)) if os.path.exists(book) else {}
    lu, pk = meter(src)
    if silent or lu is None or lu < -60:
        others = [v for k, v in G.items() if k != c and not k.startswith("_")]; rooms = [v for k, v in G.get("_floor", {}).items() if k != c]; own = floor(src)
        if rooms and own is not None:
            g = statistics.median(rooms) - own; what = f"a clip without speech: its room laid where the room of {len(rooms)} spoken clip(s) lies"
        else:
            g = statistics.median(others) if others else 5.0; what = f"a clip without speech: the middle gain of {len(others)} spoken clip(s)" if others else "a clip without speech: 5 dB, no spoken clip yet"
        if pk is not None: g = min(g, -1.5 - pk)
    else:
        want = -16.0 - lu; g = min(want, -1.5 - pk) if pk is not None else want
        what = f"its words {lu:.1f} LUFS as made" + (f", {want - g:.1f} dB short of -16 because its peak stands at {pk:.1f} dB" if want - g > 0.5 else "")
        G[c] = round(g, 2); fl = floor(src, g)
        if fl is not None: G.setdefault("_floor", {})[c] = round(fl, 2)
        json.dump(G, open(book, "w"), indent=1)
    out = f"tmp/voice_new/{c}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", f"volume={g:.2f}dB",
                    "-ar", "48000", "-c:a", "pcm_s24le", out], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-ac", "1", f"tmp/iso/{c}_voice.wav"], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", f"raw/{c}_clean.mp4"], check=True)
    lu2, pk2 = meter(out)
    print(f"{c}: voice chain raw, HappyWan's own sound with one gain of {g:+.1f} dB ({what}) -> words {lu2:.1f} LUFS, peak {pk2:.1f} dB")

if __name__ == "__main__":
    main()
