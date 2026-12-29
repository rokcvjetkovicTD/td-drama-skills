#!/usr/bin/env python3
"""Change whole shots of a finished film and leave everything else bit for bit as it was, the sound too (15 s for 9 min).

    python3 patch_film.py <film.mp4> <out.mp4> <first>-<last>:<new.mp4> [<first>-<last>:<new.mp4> ...] [--sound <new sound.m4a>]

first-last  film frames, both included (second * 24), from a key frame to the frame before the next one. x264 sets a key frame on nearly
            every hard cut, so a shot, or two shots in a row, fits. When a border is none, the nearest ones are printed.
new.mp4     exactly that many frames at the film's size, its captions already in the picture: ffmpeg -i shot.mp4 -vf
            "setpts=PTS+<second of the captions' clock>/TB,ass=<captions.ass>:fontsdir=<fonts>,setpts=PTS-STARTPTS" ... (a labelled copy: with its labels)
--sound     the film's new finished sound (AAC), when it changed too. With it a new shot may be longer or shorter than the old one: what lies behind it
            moves by the difference (C20_GIFTTAG_EN v14: a man's rise and his line in one shot, 95 frames for 83), and the sound must have the new length.
The new shots get the film's own kind of stream header (tried until it is equal), the pieces are joined as a stream, then every frame outside
is proved against the old film. For a caption on a chin, a repeated insert, a retaken shot in an approved cut; for the final the shot lists
are changed as well, or the next full render brings the old picture back. Made for C20_GIFTTAG_EN v9 (2026-12-29)."""
import os, subprocess, sys
X = sys.argv[1:]; SND = None
if "--sound" in X: i = X.index("--sound"); SND = X[i + 1]; del X[i:i + 2]
if len(X) < 3: sys.exit(__doc__)
film, dst, *R = X; T = f"tmp/pf{os.getpid()}"; os.makedirs("tmp", exist_ok=True)
def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def probe(f, *a): return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", *a, "-of", "csv=p=0", f], capture_output=True, text=True).stdout
def head(f): return probe(f, "-show_data_hash", "md5", "-show_entries", "stream=extradata_hash").strip().strip(",")
n = int(probe(film, "-show_entries", "stream=nb_frames").strip().strip(",")); key = [i for i, l in enumerate(sorted((float(x.split(",")[0]), x.split(",")[1]) for x in probe(film, "-show_entries", "packet=pts_time,flags").split("\n") if x)) if "K" in l[1]] + [n]
P = sorted((int(r.split(":", 1)[0].split("-")[0]), int(r.split(":", 1)[0].split("-")[1]) + 1, r.split(":", 1)[1]) for r in R)
M = []
for a, b, f in P:
    for v, w in ((a, "first"), (b, "last + 1")):
        if v not in key: sys.exit(f"{w} = {v} is no key frame of {film}; near it: {[k for k in key if abs(k - v) < 200]}")
    m = int(probe(f, "-count_packets", "-show_entries", "stream=nb_read_packets").strip().strip(","))
    if m != b - a and not SND: sys.exit(f"{f} has {m} frames, {a}-{b - 1} needs {b - a} (another length needs --sound, the film's sound in its new length)")
    M.append(m)
if SND:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SND], capture_output=True, text=True).stdout); w = (n + sum(M) - sum(b - a for a, b, _ in P)) / 24
    if abs(d - w) > .05: sys.exit(f"{SND} is {d:.3f} s long, the new film {w:.3f} s")
H, tb = head(film), probe(film, "-show_entries", "stream=time_base").strip().strip(",").split("/")[1]; size = probe(film, "-show_entries", "stream=width,height").strip().strip(",").replace(",", ":")
def enc(f, o, q, *x): ff("-i", f, *x, "-map", "0:v", "-vf", f"scale={size},setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,format=yuv420p", "-r", "24", "-c:v", "libx264", "-crf", str(q[0]), "-preset", q[1], *(["-bf", str(q[2])] if q[2] is not None else []), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", tb, o)
for q in ((17, "fast", 0), (17, "medium", None), (21, "veryfast", None), (17, "fast", None), (17, "slow", None), (17, "veryfast", None), (17, "faster", None), (17, "medium", 0)):
    enc(P[0][2], T + "_h.mp4", q, "-frames:v", "3")
    if head(T + "_h.mp4") == H: break
else: sys.exit(f"{film}: no x264 preset gives its stream header; render that part again instead")
for k, (a, b, f) in enumerate(P): enc(f, f"{T}_n{k}.mp4", q)
cut = sorted({v for a, b, _ in P for v in (a, b)} - {0, n}); ff("-i", film, "-map", "0:v", "-c", "copy", "-f", "segment", "-segment_frames", ",".join(map(str, cut)), "-reset_timestamps", "1", T + "_%d.mp4")
new = {a: k for k, (a, _, _) in enumerate(P)}; L = [f"file '{os.path.basename(T)}_n{new[a]}.mp4'" if a in new else f"file '{os.path.basename(T)}_{i}.mp4'" for i, a in enumerate([0] + cut)]
open(T + ".txt", "w").write("\n".join(L) + "\n"); ff("-f", "concat", "-safe", "0", "-i", T + ".txt", "-i", SND or film, "-map", "0:v", "-map", "1:a?", "-c", "copy", "-video_track_timescale", tb, "-movflags", "+faststart", dst)
J = [subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-threads", "2", "-i", f, "-map", "0:v", "-f", "framemd5", "-"], stdout=subprocess.PIPE, text=True) for f in (film, dst)]
A, B = [[l.split(",")[-1] for l in j.communicate()[0].split("\n") if l and l[0] != "#"] for j in J]; d, out, i, j = [], [], 0, 0      # frame i of the old film stands at j in the new one
for (a, b, _), m in zip(P + [(len(A), len(A), "")], M + [0]):
    out += [i + k for k in range(a - i) if j + k >= len(B) or A[i + k] != B[j + k]]; j += a - i
    d += [j + k for k in range(m) if j + k >= len(B) or m != b - a or A[a + k] != B[j + k]]; i, j = b, j + m
for f in [T + ".txt", T + "_h.mp4"] + [f"{T}_n{k}.mp4" for k in range(len(P))] + [f"{T}_{i}.mp4" for i in range(len(cut) + 1)]:
    if os.path.exists(f): os.remove(f)
if len(B) != j or out: sys.exit(f"FAIL {dst}: {len(B)} frames of {j}, {len(out)} changed outside the new shots")
print(f"{dst}: {len(B)} frames, {len(d)} changed, all inside {', '.join(f'{a}-{b - 1}' for a, b, _ in P)}{'' if j == len(A) else f' ({j - len(A):+d} frames: ' + ', '.join(f'{b - a} > {m}' for (a, b, _), m in zip(P, M) if m != b - a) + ')'}; the rest {'' if SND else 'and the sound '}as in {film}{', sound ' + SND if SND else ''} (x264 crf {q[0]} {q[1]})")
