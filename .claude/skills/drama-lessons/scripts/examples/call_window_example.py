#!/usr/bin/env python3
"""The listener's small window over a video call (C20_GIFTTAG_EN lines 52-60, approved by the editor 2026-12-29; L677, L678): both women were filmed full-frame, looking into a steady lens, and
nothing said "call". The window is cut for free from the silent moments of the same two clips. No buttons, no words, no phone maker's look; none over a cut-in to a memory.
    layer    the window alone on a transparent film as long as the scene (also the package's overlay)
    pic      the scene's lossless picture with it, BEFORE the grade (finish_film_example.py)
    same     proof: not one pixel outside the window and its shadow changed, and the window stands on exactly the planned frames
Needs from the ad: edl_call_v1.json (the scene's shot list), SRC = its lossless picture, FILM0 = the film frame it starts on, raw/<clip>_t1.mp4 of both callers.
To adapt: CROP (head and shoulders in each setup of each clip, all the same size in the window), T (which silent stretch under which shot: judge the lips on an enlarged sheet, 8 pictures a second),
keep a product or lettering out of the crop's edge (the first crop cut the pouch in half),
and the window's place: measure the free edge beside the speaker's face with the face landmarks in every shot, inside 1:1 (here x 96 was the nearest a face came to the left edge)."""
import json, subprocess, sys
import numpy as np, cv2
W, H, TW, TH, X0, Y0, RAD = 480, 854, 96, 144, 12, 190, 14; FILM0 = 10172; SRC = "tmp/_fin_call_pic.mp4"; LAYER = "tmp/final/call_window.mov"; PIC = "tmp/final/call_window_pic.mp4"
CROP = {"P": (102, 118, 250), "Q": (14, 60, 452), "G": (128, 128, 250), "H": (14, 40, 452)}                      # x, y, width of the head and shoulders in the clip (2:3)
# shot of edl_call_v1.json -> clip of the listener, lowest and highest frame of one silent stretch, how it starts ("end": ends on that frame), which frame. The window walks to and fro inside
# the stretch, so it never jumps; where the same woman is full-frame just before or after, it starts or ends on the neighbouring frame of her clip.
T = {3: ("L08c", 0, 33, "end", 33), 4: ("L08s", 568, 592, "up", 568), 5: ("L08c", 395, 419, "up", 395), 7: ("L08c", 444, 482, "end", 482), 10: ("L08s", 361, 391, "up", 361), 11: ("L08c", 171, 195, "up", 171), 12: ("L08s", 568, 592, "down", 592), 13: ("L08c", 266, 309, "up", 266),
     14: ("L08s", 470, 494, "down", 494), 15: ("L08c", 395, 419, "up", 395), 16: ("L08s", 470, 494, "up", 477), 17: ("L08c", 444, 482, "end", 482), 18: ("L08s", 568, 592, "up", 576), 19: ("L08c", 503, 527, "up", 509)}
WHO = {"L08s": "Sarah", "L08c": "Charlotte"}
E = json.load(open("edl_call_v1.json"))["shots"]; SHOTS, _a = [], 0
for _i, _s in enumerate(E): _n = round(_s["out"] * 24) - round(_s["in"] * 24); SHOTS.append((_i, _a, _n)); _a += _n
N = _a
def setup(c, k): t = k / 24; return ("Q" if 4.6 <= t < 12.92 or 17.42 <= t < 20.62 else "P") if c == "L08s" else ("H" if t < 3.42 or 12.92 <= t < 17.5 else "G")
def seq(i, n):
    c, lo, hi, how, k = T[i]; d = -1 if how in ("down", "end") else 1; o = [k]                          # "end": walk backwards from the last frame, then turn the list round
    while len(o) < n:
        if not lo <= o[-1] + d <= hi: d = -d
        o.append(o[-1] + d)
    return c, o[::-1] if how == "end" else o
def pieces():                                                                                         # for the shot list and the package: film frame, length, listener, clip, seconds of the stretch
    return {FILM0 + a: dict(n=n, who=WHO[T[i][0]], clip=T[i][0] + "_t1", lo=T[i][1], hi=T[i][2], first=seq(i, n)[1][0], crop=CROP[setup(T[i][0], T[i][1])]) for i, a, n in SHOTS if i in T}
def shape():
    m = np.zeros((TH * 4, TW * 4), np.uint8); r = RAD * 4; cv2.rectangle(m, (r, 0), (TW * 4 - r, TH * 4), 255, -1); cv2.rectangle(m, (0, r), (TW * 4, TH * 4 - r), 255, -1); [cv2.circle(m, (x, y), r, 255, -1) for x in (r, TW * 4 - r - 1) for y in (r, TH * 4 - r - 1)]
    M = np.zeros((H, W), np.float32); M[Y0:Y0 + TH, X0:X0 + TW] = cv2.resize(m, (TW, TH), interpolation=cv2.INTER_AREA) / 255.; S = np.roll(cv2.GaussianBlur(M, (0, 0), 7), 3, 0) * .42; S[S < .004] = 0; return M, S
def layer():
    C = {c: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"raw/{c}_t1.mp4", "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3) for c in WHO}
    M, S = shape(); al = M + (1 - M) * S; p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "png", "-pix_fmt", "rgba", LAYER], stdin=subprocess.PIPE)
    empty = np.zeros((H, W, 4), np.uint8).tobytes(); A = (al * 255 + .5).astype(np.uint8)
    for i, a, n in SHOTS:
        if i not in T: [p.stdin.write(empty) for _ in range(n)]; continue
        c, o = seq(i, n)
        for k in o:
            x, y, w = CROP[setup(c, k)]; h = round(w * TH / TW); f = np.zeros((H, W, 3), np.float32); f[Y0:Y0 + TH, X0:X0 + TW] = cv2.resize(C[c][k][y:y + h, x:x + w], (TW, TH), interpolation=cv2.INTER_AREA)
            p.stdin.write(np.dstack([np.where(al[..., None] > 0, f * M[..., None] / np.maximum(al, 1e-6)[..., None], 0).clip(0, 255) + .5, A]).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(LAYER, N, "frames")
def pic():
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", SRC, "-i", LAYER, "-filter_complex", "[1:v]scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuva420p[w];[0:v][w]overlay=0:0:format=yuv420,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]", "-map", "[v]", "-r", "24", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", PIC], check=True); print(PIC)
def same():
    g = lambda f: subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE); a, b = g(SRC), g(PIC); Z = W * H * 3 // 2; M, S = shape(); out = (M + S) == 0; n = moved = 0; worst = 0; inside = set(); on = {k for i, s, m in SHOTS if i in T for k in range(s, s + m)}
    while True:
        x, y = a.stdout.read(Z), b.stdout.read(Z)
        if len(x) < Z or len(y) < Z: break
        x, y = (np.frombuffer(v, np.uint8)[:W * H].reshape(H, W).astype(np.int16) for v in (x, y)); d = np.abs(x - y); worst = max(worst, int(d[out].max())); inside |= {n} if d.max() else set(); n += 1
    print(n, "frames; biggest change outside the window and its shadow:", worst, "| frames with a window:", len(inside), "as planned:", inside == on)
if __name__ == "__main__": {"layer": layer, "pic": pic, "same": same}[sys.argv[1]]()
