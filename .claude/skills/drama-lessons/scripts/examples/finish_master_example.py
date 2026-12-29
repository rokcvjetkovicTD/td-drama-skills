#!/usr/bin/env python3
"""Before the grade: every caption of the scenes on the film's clock, and the proof that the film built again from its lossless parts is the approved cut (C20_GIFTTAG_EN,
2026-12-29; tools.md "The final and its package"). Parts: the scene lists rendered by intercut.py without captions (qp 0) and one finished clip from its raw file.
    caps                  all.ass: every caption on exactly the frames it has in its scene, the few corrected times written in by hand
    against <film.mp4>    the ungraded film with captions against the approved one, frame by frame (psnr): every place under 37 dB is looked at and has its reason"""
import json, os, re, subprocess, sys, math
FD = "/home/user/td-drama-skills/.claude/skills/drama-ad/assets/fonts"
PARTS = [("opening", "tmp/_fin_opening_pic.mp4", "tmp/_fin_opening_captions.ass", 4278), ("mirror", "tmp/final/mirror_pic.mp4", "tmp/L04c_tv.ass", 577), ("dinner", "tmp/_fin_dinner_pic.mp4", "tmp/_fin_dinner_captions.ass", 1640),
         ("kitchen", "tmp/_fin_kitchen_pic.mp4", "tmp/_fin_kitchen_captions.ass", 3677), ("call", "tmp/_fin_call_pic.mp4", "tmp/_fin_call_captions.ass", 1121), ("ending", "tmp/_fin_ending_pic.mp4", "tmp/_fin_ending_captions.ass", 1653)]
def run(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def nf(f): return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(","))
ts = lambda x: sum(float(p) * m for p, m in zip(x.split(":"), (3600, 60, 1))); st = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
def caps():
    heads, rows, at = set(), [], 0
    for name, _, ass, n in PARTS:
        s = open(ass, encoding="utf-8").read(); heads.add(re.sub(r"\s+", " ", s[:s.index("Dialogue:")]).strip()); head = s[:s.index("Dialogue:")]
        for m in re.finditer(r"^Dialogue: 0,([^,]+),([^,]+),(.*)$", s, re.M):
            a, b = math.ceil(round(ts(m[1]) * 24, 4)), min(n, math.ceil(round(ts(m[2]) * 24, 4)))          # first frame with it, first frame without it
            t = m[3]; t = re.sub(r"(\\pos\(540,)1410(\)\}More beautiful than)", r"\g<1>1490\2", t); t = re.sub(r"(\\pos\(540,)\d+(\)\}You look beautiful, sweetheart)", r"\g<1>1374\2", t)          # as approved in v14: off two chins, and the first line where it stood
            rows.append((at + a, at + b, t, name))
        at += n
    for i, r in enumerate(rows):                                                                       # the finish: captions that stood before their words (caps_voice.py, the voice's level)
        t = re.sub(r"\{[^}]*\}", "", r[2].split(",", 6)[-1]).replace("\\N", " ")
        if t == "How long?" and 700 < r[0] < 780: rows[i] = (746, r[1], r[2], r[3])
        if t.startswith("Keep drinking it, one cup"): rows[i] = (r[0], 9039, r[2], r[3])
        if t.startswith("and then take a good look"): rows[i] = (9041, r[1], r[2], r[3])
    if len(heads) > 1: print("heads differ:", len(heads)); [print("  ", h[:400]) for h in heads]
    for x, y in zip(rows, rows[1:]):
        if y[0] < x[1]: print("overlap", x, y)
    open("tmp/final/all.ass", "w", encoding="utf-8").write(head + "\n".join(f"Dialogue: 0,{st((a - .5) / 24 if a else 0)},{st((b - .5) / 24)},{t}" for a, b, t, _ in rows) + "\n")
    json.dump([(a, b, re.sub(r"\{[^}]*\}", "", t.split(",", 6)[-1]).replace("\\N", " "), n) for a, b, t, n in rows], open("tmp/final/all_caps.json", "w"), ensure_ascii=False, indent=0); print(len(rows), "captions,", at, "frames")
def mirror(src="raw/L04c_t1_smooth.mp4", out="tmp/final/mirror_pic.mp4"):
    run("-i", src, "-i", "tmp/L04b_six_weeks_pill.png", "-filter_complex", "[0:v]trim=end_frame=577,setpts=PTS-STARTPTS,scale=480:854:flags=lanczos,setsar=1,format=yuv420p[a];[a][1:v]overlay=0:0:enable='0':format=auto,format=yuv420p[v]", "-map", "[v]", "-r", "24", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", out); print(out, nf(out))
def against(film):
    for p in PARTS:
        if nf(p[1]) != p[3]: sys.exit(f"{p[1]}: {nf(p[1])} frames, {p[3]} expected")
    I = [x for p in PARTS for x in ("-i", p[1])]; k = len(PARTS)
    g = "".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,ass=tmp/final/all.ass:fontsdir={FD}[a];[{k}:v]setpts=PTS-STARTPTS[b];[a][b]psnr=stats_file=tmp/final/psnr.txt"
    run(*I, "-i", film, "-filter_complex", g, "-f", "null", "-")
    v = [float(x) if x != "inf" else 99. for x in re.findall(r"psnr_y:([\d.inf]+)", open("tmp/final/psnr.txt").read())]; print(len(v), "frames, median", sorted(v)[len(v) // 2], "min", min(v))
    bad = [i for i, x in enumerate(v) if x < 37]; g = []
    for i in bad:
        if g and i - g[-1][1] <= 2: g[-1][1] = i
        else: g.append([i, i])
    print(len(bad), "frames under 37 dB in", len(g), "places:"); print(" ".join(f"{a}-{b}({int(a / 24 // 60)}:{a / 24 % 60:05.2f} {min(v[a:b + 1]):.0f})" for a, b in g))
if __name__ == "__main__": {"caps": caps, "mirror": mirror, "against": against}[sys.argv[1]](*sys.argv[2:])
