#!/usr/bin/env python3
"""A repaired place in a finished film's sound, everything else bit for bit as it was (the partner of patch_film.py, 10 s for 9 min).

    python3 patch_sound.py <film.mp4> <new sound: m4a or mp4> <out.m4a> <from s> <to s>
    python3 patch_film.py <film.mp4> <out.mp4> <first>-<last>:<shot.mp4> --sound <out.m4a>

The new sound is the whole film's sound encoded again exactly as the film's (same encoder, rate and length, through the same one gain),
changed only between <from> and <to>. Only the packets of that stretch are taken from it, all others are the film's own: a second
encoding spreads its bits differently for minutes behind a change. Give 0.1 to 0.2 s of unchanged sound on both sides; the seams are
measured against the new sound (under about -80 dB nobody hears them). The decoder's own noise (AAC draws hiss at random) still differs a little
behind the place: the packets are the proof, not the decoded sound. Made for C20_NEIGHBOUR_EN 7:11 (2026-12-29): 108 of 24343 packets new."""
import subprocess, sys
import av, numpy as np
if len(sys.argv) != 6: sys.exit(__doc__)
old, new, out, a, b = *sys.argv[1:4], float(sys.argv[4]), float(sys.argv[5])
def packets(f):
    c = av.open(f); s = c.streams.audio[0]; return s, [(p.pts, p.dts, p.duration, bytes(p)) for p in c.demux(s) if p.size], c
so, O, co = packets(old); sn, N, cn = packets(new); tb = float(so.time_base)
if len(O) != len(N) or so.time_base != sn.time_base or [x[0] for x in O] != [x[0] for x in N] or bytes(so.codec_context.extradata) != bytes(sn.codec_context.extradata):
    sys.exit(f"the two sounds do not lie packet on packet ({len(O)} and {len(N)} packets): encode the new one in the film's length, with the film's settings")
use = [a <= x[0] * tb <= b for x in O]; k = [i for i, u in enumerate(use) if u]
if not k: sys.exit("no packet lies between these seconds")
c = av.open(out, "w", format="mp4"); s = c.add_stream_from_template(so)
for x, y, u in zip(O, N, use):
    q = y if u else x; p = av.Packet(q[3]); p.pts, p.dts, p.duration, p.time_base, p.stream = q[0], q[1], q[2], so.time_base, s; c.mux(p)
c.close(); far = [i for i, (x, y) in enumerate(zip(O, N)) if x[3] != y[3]]
print(f"{out}: {len(k)} of {len(O)} packets are new ({O[k[0]][0] * tb:.3f} to {O[k[-1]][0] * tb:.3f} s), every other one is the film's own; a plain new encoding differed in {len(far)}, up to {O[far[-1]][0] * tb if far else 0:.1f} s")
R = so.rate; dec = lambda f, t0, t1: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-map", "0:a", "-af", f"atrim={t0}:{t1}", "-f", "f32le", "-ac", "2", "-ar", str(R), "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
for t, w in ((a, "first"), (b, "last")):
    x, y = dec(out, max(0, t - .05), t + .05), dec(new, max(0, t - .05), t + .05); n = min(len(x), len(y)); d = 20 * np.log10(np.sqrt(((x[:n] - y[:n]) ** 2).mean()) + 1e-12)
    print(f"{'WARN ' if d > -70 else ''}{w} seam at {t:.2f} s: {d:.0f} dB away from the new sound")
