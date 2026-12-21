#!/usr/bin/env python3
"""Line files cut inside a sound: the first 20 ms or the last 50 ms of sound in a takes/lines file is nearly as loud
as its speech (digital silence padded onto the edges is skipped).

Why (C20_NEIGHBOUR_EN, 2026-12-21): the per-line files were cut from the location takes at their alignment times, and
an alignment can start a line late or end it early: line 16 lost 'Oliver!', line 40 began on '-two' of 'Twenty-two'
(Whisper heard 'Two' and 'few Christmases'), line 53 'Coffee?' lost its rising end. The clip performs Audio 1 again,
so a clipped word in the take becomes a clipped word in a paid clip. Run it once on the ad, and again before each batch
on the lines the batch uses; re-cut every flagged line from its source take at the energy boundary (the loud run that
holds the word, then the first pause of 150 ms or more), never at the alignment time, and keep the old file aside.

Run from the ad folder:
    python3 line_edges.py [<first line> [<last line>]] [--db 18]
Prints one row per flagged line: the line, the speaker, how loud its first 20 ms and last 50 ms of sound are against
the speech (0 dB = the speech level, the 95th percentile of 10 ms frames), and the start of its text. A file that starts or ends
within --db (default 18) of the speech level was most likely cut inside a word or a breath; a breath at the edge is
harmless, a word is not: listen, or transcribe the source take around the cut, before re-cutting.
"""
import glob, json, os, subprocess, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
lo = int(args[0]) if args else 1
hi = int(args[1]) if len(args) > 1 else 10 ** 6
lim = float(sys.argv[sys.argv.index("--db") + 1]) if "--db" in sys.argv else 18.0
L = json.load(open("lines.json")) if os.path.exists("lines.json") else {}

def levels(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    n = len(x) // 160
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i * 160:(i + 1) * 160] ** 2)) + 1e-9) for i in range(n)])

flagged = 0
for f in sorted(glob.glob("takes/lines/[0-9][0-9][0-9]_*.wav")):
    n = int(os.path.basename(f)[:3])
    if not lo <= n <= hi:
        continue
    db = levels(f)
    if len(db) < 10:
        continue
    speech = np.percentile(db, 95)
    sig = np.where(db > -100)[0]                 # skip digital silence padded onto the edges (the old cuts had 20 ms of zeros)
    if len(sig) < 10:
        continue
    a, b = sig[0], sig[-1] + 1
    # our trim is 0.02 s before the first word and 0.12 s after the last: the first 20 ms and the last 50 ms of sound stay quiet
    first, last = db[a:a + 2].max() - speech, db[b - 5:b].max() - speech
    if first > -lim or last > -lim:
        flagged += 1
        where = " and ".join(w for w, v in (("starts", first), ("ends", last)) if v > -lim)
        text = L.get(str(n), {}).get("text", "")[:50]
        print(f"{n:03d} {os.path.basename(f)[4:-4]:8s} {where:15s} start {first:+5.1f} dB  end {last:+5.1f} dB  | {text}")
print(f"{flagged} line file(s) cut inside a sound" if flagged else "no line file starts or ends inside a sound")
