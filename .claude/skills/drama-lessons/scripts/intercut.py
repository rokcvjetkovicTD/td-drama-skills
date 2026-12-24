#!/usr/bin/env python3
"""Cut a scene from coverage: clips with one speaker each, intercut shot by shot, with lines that may run on over the next
face (L-cut) or start before their own shot (J-cut). The mouths stay in sync: a voice is always laid at its clip's own time.

    python3 intercut.py <edl.json> <out.mp4>                                                   (run from the ad folder)

edl.json: {"bed": "sfx/room.wav", "bed_under": 27, "shots": [
    {"clip": "L05f", "in": 0.30, "out": 4.20},                          the voice of the same seconds goes with the picture
    {"clip": "L05c", "in": 0.70, "out": 4.60, "voice": [0.70, 6.30]},   the voice runs on over the next shots (L-cut)
    {"clip": "L05c", "in": 8.40, "out": 9.70, "voice": null},           no voice of its own (a listener)
    {"clip": "L05e", "in": 0.20, "out": 2.30, "own_db": -3}, ...]}      its own sound 3 dB lower
"voice" may be a list of ranges; a third number moves a range by that many seconds (only for words said off screen: their mouth
is not in the picture). "pics": {"L05f": "raw/L05f_t2.mp4"} beside "shots" gives a clip another picture (a second take; never a painted one, R27).
Times are seconds of the clip (24 fps, rounded to frames). Per shot also "zoom": 1.06 and "dy": 0.02 (a punch-in, the picture
moved down by 2 percent of the height; "dx": 0.07 looks 7 percent of the width further right), "cap_y": 1410 (the height of the captions that start on this
shot, of 1920, when a punch-in brings the chin down to them), "note" (printed in the list). A voice range is [from, to], [from, to, move seconds], [from, to, move, gain dB] or
[from, to, move, gain dB, fade-out seconds] (a laugh that runs out under the next shot).
"lufs": -16 brings the whole mix to that loudness (limiter at -2 dB).
"layers": [{"file", "at": scene second, "in", "out", "db" or "env": [[scene second, dB], ...], "fade_in", "fade_out", "lp", "hp",
"loop": seconds, "room": seconds of a dark tail (the next room), "music": true}] lays sounds and music (stems: <out>_fx.wav, _music.wav).

Picture: raw/<clip>_clean.mp4 (the finished clip without captions), else its take in plan.json. Voice: clips/<clip>.mp4 (the
finished voice chain). Own sound: the no_vocals stem of the clip (own_sound.py), levelled as own_sound.py does; a silent clip:
its raw's own sound + 2 dB. The stem keeps some of the speaker's own consonants ("differently": its d was as loud as the word): a WARN names
the seconds; "own_db" -10 to -14 on that shot takes them out. Bed: one continuous loop under the whole scene, <bed_under> dB under the voice.
Captions: the rows of tmp/<clip>_tv.ass whose words are in a laid voice, moved to the scene's time and burned once at the end; a
row keeps its height; a row never starts before its voice or runs into the next row. Writes <out.mp4>, <out>_list.json
(the shots with their scene times) and tmp/<out>_captions.ass, and prints every shot, the mean length and the loudness."""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
SR, FPS, SPF = 48000, 24, 2000
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "assets", "fonts")
E = json.load(open(sys.argv[1])); OUT = sys.argv[2]; NAME = os.path.basename(OUT)[:-4]
P = json.load(open("plan.json")); CL = {c["id"]: c for l in P["locations"] for c in l.get("clips", [])}
def run(*a): return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def pcm(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); return float(m[-1]) if m else None
def hp60(x):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(2, 60, "high", fs=SR, output="sos"), x, axis=0)
def pic(c):
    if c in E.get("pics", {}): return E["pics"][c]
    f = f"raw/{c}_clean.mp4"; return f if os.path.exists(f) and not CL[c].get("silent") else CL[c]["take"]
def expand(x, over=9, ratio=3.0, floor=-20):
    """the clip's hum down (up to 20 dB), its events untouched: the hum of every take differs by up to 28 dB and jumps at the cuts"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    h = 480; m = len(x) // h
    if m < 20: return x
    e = 10 * np.log10((x[:m * h] ** 2).mean(axis=1).reshape(m, h).mean(1) + 1e-12); thr = np.percentile(e, 25) + over
    g = np.clip((e - thr) * (ratio - 1), floor, 0); g = uniform_filter1d(maximum_filter1d(g, 13), 7)
    return x * 10 ** (np.interp(np.arange(len(x)), np.arange(m) * h + h / 2, g) / 20)[:, None]
cache = {}
def sound(c):
    """(finished voice or None, own sound at its level) of a clip, both on the clip's clock"""
    if c in cache: return cache[c]
    if CL[c].get("silent"): cache[c] = (None, expand(hp60(pcm(CL[c]["take"])) * 10 ** (2 / 20))); return cache[c]
    v = pcm(f"clips/{c}.mp4"); st = f"tmp/stems/htdemucs/{c}_src"; g = lufs(f"clips/{c}.mp4") - lufs(f"{st}/vocals.wav") + 2.0
    cache[c] = (v, expand(hp60(pcm(f"{st}/no_vocals.wav")) * 10 ** (g / 20))); return cache[c]
S = E["shots"]; t = 0
for s in S:
    s["fa"], s["fb"] = round(s["in"] * FPS), round(s["out"] * FPS); s["n"] = s["fb"] - s["fa"]; s["at"] = t; t += s["n"]
TOT = t
# picture: every shot cut on its frames from the clean picture, joined once
files = sorted({pic(s["clip"]) for s in S}); idx = {f: i for i, f in enumerate(files)}; fc = []
for i, s in enumerate(S):
    z, dy, dx = s.get("zoom", 1), s.get("dy", 0), s.get("dx", 0)
    crop = f",scale=iw*{z}:ih*{z}:flags=lanczos,crop=480:854:clip((iw-480)/2+{dx}*480\\,0\\,iw-480):max(0\\,(ih-854)/2-{dy}*854)" if z != 1 or dy or dx else ""
    fc.append(f"[{idx[pic(s['clip'])]}:v]trim=start_frame={s['fa']}:end_frame={s['fb']},setpts=PTS-STARTPTS,scale=480:854:flags=lanczos{crop},setsar=1,format=yuv420p[p{i}]")
fc.append("".join(f"[p{i}]" for i in range(len(S))) + f"concat=n={len(S)}:v=1:a=0[v]")
run(*sum((["-i", f] for f in files), []), "-filter_complex", ";".join(fc), "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", f"tmp/{NAME}_pic.mp4")
# sound: the voices at their clip's own times, the own sounds with their shots (40 ms crossfades), one bed under all
voice, own, laid = np.zeros((TOT * SPF, 2)), np.zeros((TOT * SPF, 2)), []
def add(dst, x, at, f_in, f_out):
    x = x.copy(); a, b = int(f_in * SR), int(f_out * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None] ** 2
    i0 = max(0, -at); x = x[i0:]; at = max(0, at); x = x[:len(dst) - at]; dst[at:at + len(x)] += x
for i, s in enumerate(S):
    v, o = sound(s["clip"]); a, b = s["fa"] * SPF, s["fb"] * SPF; k = int(.02 * SR); a0, b0 = max(0, a - k), min(len(o), b + k)
    add(own, o[a0:b0] * 10 ** (s.get("own_db", 0) / 20), s["at"] * SPF - (a - a0), .04, .04)
    r = s["voice"] if "voice" in s else [s["fa"] / FPS, s["fb"] / FPS]
    if v is not None and r:
        for q in (r if isinstance(r[0], list) else [r]):
            x = v[int(q[0] * SR):int(q[1] * SR)]; at = s["at"] / FPS + q[0] - s["fa"] / FPS + (q[2] if len(q) > 2 else 0); add(voice, x * 10 ** ((q[3] if len(q) > 3 else 0) / 20), int(round(at * SR)), .008, q[4] if len(q) > 4 else .02); laid.append((s["clip"], q[0], q[1], at))
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
# the no_vocals stem keeps some of the speaker's own consonants: under the words they double them and the voice sounds thick
from scipy.signal import butter, sosfiltfilt
hf = lambda x: (lambda y: 10 * np.log10((y[:len(y) // 480 * 480].reshape(-1, 480) ** 2).mean(1) + 1e-12))(sosfiltfilt(butter(4, [2500, 9000], "band", fs=SR, output="sos"), x.mean(1)))
hv, ho = hf(voice), hf(own); lk = [i for i in range(len(ho)) if hv[i] > -50 and ho[i] > hv[i] - 6 and ho[i] == ho[max(0, i - 20):i + 21].max()]
if lk: print("WARN own sound as loud as the word it falls on, a leaked consonant or a real object? Look, then lower that shot's own_db: " + ", ".join(f"{i / 100:.2f} s" for i in lk[:12]))
lv = [db(voice[i:i + 4800]) for i in range(0, len(voice) - 4800, 4800)]; vl = np.percentile([v for v in lv if v > -45], 60)
mix = voice + own
if E.get("bed"):
    x = pcm(E["bed"]); reps = int(np.ceil(len(mix) / len(x))) + 1; bed = np.vstack([x] * reps)[:len(mix)]
    bed *= 10 ** ((vl - E.get("bed_under", 27) - db(bed)) / 20); mix = mix + bed
LAY = np.zeros_like(mix); MUS = np.zeros_like(mix)
for y in E.get("layers", []):
    x = pcm(y["file"]); a = y.get("in", 0); x = x[int(a * SR):int(y["out"] * SR) if "out" in y else None]
    if y.get("loop"): x = np.vstack([x] * (int(np.ceil(y["loop"] * SR / len(x))) + 1))[:int(y["loop"] * SR)]
    from scipy.signal import butter, sosfiltfilt, fftconvolve
    if y.get("lp"): x = sosfiltfilt(butter(4, y["lp"], "low", fs=SR, output="sos"), x, axis=0)
    if y.get("hp"): x = sosfiltfilt(butter(2, y["hp"], "high", fs=SR, output="sos"), x, axis=0)
    if y.get("room"):                       # heard from the next room: a short dark tail
        n = int(y["room"] * SR); r = np.random.default_rng(5).normal(size=n) * np.exp(-5 * np.arange(n) / n); r /= np.sqrt((r ** 2).sum()); x = .55 * x + .6 * np.stack([fftconvolve(x[:, i], r)[:len(x)] for i in (0, 1)], 1)
    e = y.get("env", [[0, y.get("db", 0)]]); g = np.interp(np.arange(len(x)) / SR + y["at"], [p[0] for p in e], [p[1] for p in e]); x = x * 10 ** (g / 20)[:, None]
    add(MUS if y.get("music") else LAY, x, int(round(y["at"] * SR)), y.get("fade_in", .01), min(y.get("fade_out", .03), len(x) / SR / 2))
mix = mix + LAY + MUS; sf.write(f"tmp/{NAME}_music.wav", MUS.astype(np.float32), SR); sf.write(f"tmp/{NAME}_fx.wav", (own + LAY).astype(np.float32), SR)
k = int(.02 * SR); mix[:k] *= np.linspace(0, 1, k)[:, None]; mix[-k:] *= np.linspace(1, 0, k)[:, None]
sf.write(f"tmp/{NAME}_mix.wav", mix.astype(np.float32), SR); sf.write(f"tmp/{NAME}_voice.wav", voice.astype(np.float32), SR)
# captions: the rows of the clips whose words are laid, on the scene's clock
ts = lambda x: sum(float(p) * m for p, m in zip(x.split(":"), (3600, 60, 1))); st = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
rows, head = [], None
for c, a, b, at in laid:
    s = open(f"tmp/{c}_tv.ass", encoding="utf-8").read(); head = head or s[:s.index("Dialogue:")]
    for m in re.finditer(r"^Dialogue: 0,([^,]+),([^,]+),(.*)$", s, re.M):
        u, w = ts(m[1]), ts(m[2])
        if min(w, b) - max(u, a) > .5 * (w - u): rows.append([at + max(u, a - .05) - a, at + min(w, b + .3) - a, m[3], at + w - .25 - a])
rows.sort(key=lambda r: r[0]); cuts = [x["at"] / FPS for x in S[1:]]
for r in rows:
    for c in cuts:
        if r[0] < c < r[1] + .001 and c >= r[3] - .09: r[1] = c - .01; break
for r in rows:                              # a punched-in shot with its own caption height
    k = next((x for x in S if x["at"] / FPS <= r[0] + .06 < (x["at"] + x["n"]) / FPS), None)
    if k and k.get("cap_y"): r[2] = re.sub(r"pos\((\d+),\d+\)", lambda m: f"pos({m[1]},{k['cap_y']})", r[2])
rows = [r[:3] for r in rows]
for q, r in zip(rows, rows[1:]): q[1] = min(q[1], r[0] - .02)
open(f"tmp/{NAME}_captions.ass", "w", encoding="utf-8").write(head + "\n".join(f"Dialogue: 0,{st(max(0, a))},{st(min(b, TOT / FPS))},{x}" for a, b, x in rows) + "\n")
G = (E["lufs"] - lufs(f"tmp/{NAME}_mix.wav")) if E.get("lufs") else 0
run("-i", f"tmp/{NAME}_pic.mp4", "-i", f"tmp/{NAME}_mix.wav", "-vf", f"ass=tmp/{NAME}_captions.ass:fontsdir={FD}", "-map", "0:v", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-af", f"volume={G:.2f}dB,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", OUT)
json.dump([{**{k: s[k] for k in ("clip", "in", "out")}, "t0": round(s["at"] / FPS, 3), "t1": round((s["at"] + s["n"]) / FPS, 3), "note": s.get("note", "")} for s in S], open(OUT[:-4] + "_list.json", "w"), indent=1, ensure_ascii=False)
for s in S: print(f"{s['at'] / FPS:7.2f} {s['n'] / FPS:5.2f} s  {s['clip']} {s['fa'] / FPS:6.2f}-{s['fb'] / FPS:6.2f}  {s.get('note', '')}")
r = subprocess.run(["ffmpeg", "-nostdin", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
L = [s["n"] / FPS for s in S]
print(f"{OUT}: {TOT / FPS:.2f} s, {len(S)} shots, mean {np.mean(L):.2f} s, longest {max(L):.2f}, shortest {min(L):.2f}; {len(rows)} captions; {re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]} LUFS, peak {re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]}")
