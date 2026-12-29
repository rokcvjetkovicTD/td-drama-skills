#!/usr/bin/env python3
"""The finishing pass of a long film's picture (C20_GIFTTAG_EN, 9 min, 2026-12-29; R50, tools.md "The final and its package"): the lossless parts of the
approved cut in a row -> one gentle grade (one gain per channel for the clips of one person that differ in skin colour, one curve for everything) -> the time labels with
their fades -> the captions -> one encode with the sound. Labels and captions are never graded and never burned into a part.
    luts                      the cube files          look <out.jpg> f,f,f    before | after of these film frames
    graded                    the whole film without words, qp 0                 final <out.mp4>         labels + captions + sound, one encode (8 to 9 min for 9 min of film)
Needs from the ad: PARTS = (name, lossless picture, captions, frames) in film order (finish_master_example.py), used.rows() = every shot with its film frame, length and source file,
match.json = the gains measured on the skin of each clip."""
import json, os, re, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, "tmp/w340"); sys.path.insert(0, "tmp/final"); import used, master
FD = master.FD; PARTS = [(n, p if n != "opening" else "tmp/_fin_open5_pic.mp4", a, k) for n, p, a, k in master.PARTS]; N = sum(p[3] for p in PARTS)
G = json.load(open("tmp/final/match.json"))["gains"]; GRID = 33
# (picture, film frame where it is still 0, frames up, last full frame, frames down)
LABELS = [("tmp/act1_that_evening_pill.png", 1899 + 4, 5, 1899 + 48, 5), ("tmp/pill_WEEK_1_tl.png", 3811 + 3, 5, 3811 + 34, 5), ("tmp/pill_WEEK_3_tl.png", 4017, 5, 4017 + 28, 5), ("tmp/pill_WEEK_5_tl.png", 4218 + 2, 5, 4218 + 46, 5),
          ("tmp/L04b_six_weeks_pill.png", 4278 + 7, 5, 4278 + 48, 5), ("tmp/L10_eight_weeks_pill.png", 10172 + 1, 6, 10172 + 47, 6)]
def curve(x):                                                       # 0..1 -> 0..1: blacks up by 3, a soft shoulder from 219 (255 -> 246), everything between untouched
    v = x * 255.; v = v + 3. * np.clip(1 - v / 64., 0, 1) ** 1.5
    k, top = 219., 246.; w = np.clip((v - k) / (255. - k), 0, 1); s = (255. - k); a = s; b = top - k; y = k + a * w - (a - b) * w ** 2; return np.where(v > k, y, v) / 255.
def cube(path, f):
    g = np.linspace(0, 1, GRID); B, Gr, R = np.meshgrid(g, g, g, indexing="ij"); o = np.clip(f(np.stack([R, Gr, B], -1).reshape(-1, 3)), 0, 1)
    open(path, "w").write(f"LUT_3D_SIZE {GRID}\n" + "\n".join("%.6f %.6f %.6f" % tuple(r) for r in o) + "\n")
def sat(c, k): l = (c * [.2126, .7152, .0722]).sum(-1, keepdims=True); return l + (c - l) * k
def luts():
    os.makedirs("tmp/final/lut", exist_ok=True); cube("tmp/final/lut/id.cube", lambda c: c)
    for n, g in G.items(): cube(f"tmp/final/lut/{n}.cube", lambda c, g=g: c * np.array(g))
    cube("tmp/final/lut/mirror.cube", lambda c: sat(c, .92))
    x = np.arange(256); open("tmp/final/lut/curve.txt", "w").write(" ".join(f"{a}>{b:.1f}" for a, b in zip(x, curve(x / 255.) * 255) if a % 16 == 0 or a > 215))
    # the curve as a 1D table on R, G and B alike (lut1d, 1024 points: a 33-point cube would bend it at the black end)
    y = curve(np.linspace(0, 1, 1024)); open("tmp/final/lut/curve.cube", "w").write("LUT_1D_SIZE 1024\n" + "\n".join("%.6f %.6f %.6f" % (v, v, v) for v in y) + "\n")
def ranges():
    D = {}
    for r in used.rows():
        m = re.search(r"L07[a-z]", r["src"])
        if m and m[0] in G and r["part"].startswith("kitchen"): D.setdefault(m[0], []).append((r["film"], r["film"] + r["n"] - 1))
    D["mirror"] = [(4278, 4278 + 576)]; return D
IN = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=gbrp16le"
OUT = "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p"
TAG = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
def grade():
    c = [IN]
    for n, R in ranges().items():
        g = []
        for a, b in sorted(R):
            if g and a == g[-1][1] + 1: g[-1][1] = b
            else: g.append([a, b])
        c.append(f"lut3d=file=tmp/final/lut/{n}.cube:interp=tetrahedral:enable='" + "+".join(f"between(n,{a},{b})" for a, b in g) + "'")
    return ",".join(c + ["lut1d=file=tmp/final/lut/curve.cube:interp=linear", OUT, TAG])
def concat(): return "".join(f"[{i}:v]" for i in range(len(PARTS))) + f"concat=n={len(PARTS)}:v=1:a=0,{TAG}"
def graded(out="tmp/final/graded.mp4"):
    for p in PARTS:
        if master.nf(p[1]) != p[3]: sys.exit(f"{p[1]}: {master.nf(p[1])} frames, {p[3]} expected")
    master.run(*[x for p in PARTS for x in ("-i", p[1])], "-filter_complex", f"{concat()},{grade()}[v]", "-map", "[v]", "-r", "24", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", out); print(out, master.nf(out))
def frame(f, k):                                                    # one frame of the film out of its part, as BGR
    at = 0
    for n, p, _, c in PARTS:
        if k < at + c: break
        at += c
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, (k - at) / 24 - .001):.4f}", "-i", p if f is None else f, "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(854, 480, 3)
def apply(img, k):                                                  # the same grade on one BGR frame, for a look
    c = img[..., ::-1].astype(np.float64) / 255
    for n, R in ranges().items():
        if any(a <= k <= b for a, b in R): c = sat(c, .92) if n == "mirror" else c * np.array(G[n])
    return (np.clip(curve(np.clip(c, 0, 1)), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
def look(out, ks):
    rows = []
    for k in [int(x) for x in ks.split(",")]:
        a = frame(None, k); b = apply(a, k); t = np.hstack([a, b]).copy(); cv2.putText(t, f"{k // 1440}:{k / 24 % 60:05.2f}", (8, 26), 0, .7, (0, 255, 255), 2, cv2.LINE_AA); rows.append(t)
    w = 4; g = [np.hstack(rows[i:i + w] + [np.zeros_like(rows[0])] * (w - len(rows[i:i + w]))) for i in range(0, len(rows), w)]; x = np.vstack(g); s = min(1, 1950 / x.shape[1]); cv2.imwrite(out, cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [1, 92]); print(out, x.shape)
def final(out, sound="tmp/final/mix.wav", src="tmp/final/graded.mp4"):
    I, g, last = ["-i", src], [], "0:v"
    for i, (png, z, up, full, dn) in enumerate(LABELS):
        L = full + dn - z; I += ["-loop", "1", "-framerate", "24", "-t", f"{(L + 1) / 24:.4f}", "-i", png]
        g.append(f"[{i + 1}:v]format=rgba,fade=t=in:s=0:n={up}:alpha=1,fade=t=out:s={full - z}:n={dn}:alpha=1,setpts=PTS-STARTPTS+{z}/24/TB[l{i}]"); g.append(f"[{last}][l{i}]overlay=0:0:eof_action=pass:enable='between(n,{z},{full + dn})':format=auto[o{i}]"); last = f"o{i}"
    g.append(f"[{last}]format=yuv420p,{TAG},ass=tmp/final/all.ass:fontsdir={FD}[v]"); I += ["-i", sound]
    master.run(*I, "-filter_complex", ";".join(g), "-map", "[v]", "-map", f"{len(LABELS) + 1}:a", "-r", "24", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-x264-params", "deblock=1,1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
               "-af", "alimiter=limit=0.8:level=false:latency=1", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out); print(out, master.nf(out))
if __name__ == "__main__": {"luts": luts, "look": look, "graded": graded, "final": final}[sys.argv[1]](*sys.argv[2:])
