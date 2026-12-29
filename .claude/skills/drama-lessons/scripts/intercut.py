#!/usr/bin/env python3
"""Cut a scene from coverage: clips with one speaker each, intercut shot by shot, with lines that may run on over the next
face (L-cut) or start before their own shot (J-cut). The mouths stay in sync: a voice is always laid at its clip's own time.

    python3 intercut.py <edl.json> <out.mp4> [--sound <old finished file>]                       (run from the ad folder)
--sound: only sounds or levels changed. The picture and the burned captions are taken over from the old file of the same shots as they are
(it stops when a shot or a caption differs), so a new sound takes half a minute and the approved picture stays bit for bit the same.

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
"breath": [[13.94, 15.0]] on a shot lays what the person does with her voice beside the words (a sob, a gasp, a sigh, the breath before a line)
from HappyWan's own voice stem, in sync with the face: "voice": null and narrow ranges drop it, and the viewer sees a mouth open and hears nothing.
[from, to, LU beside the words]; without the number as HappyWan made it, at most -4. WARN person names every such sound that is left out (breaths.py).
"voices": [{"clip": "L07d", "in": 11.2, "out": 14.25, "at": 52.3, "db": 0}, ...] beside "shots" lays words at a second of the scene,
independent of the shots (an explanation that runs on under pictures); give the shots "voice": null then. A shot that shows the same
clip while its words are heard must run on the same clock: WARN lips names every shot whose mouth is more than a frame away.
"takes": {"VO19": {"file": "tmp/voice_new/VO19.wav", "ass": "tmp/VO19_tv.ass"}} beside "shots" gives a dry take (a narrator's line, a voice-over) a name that
"voices" uses like a clip; its captions are the rows of its own .ass, on the take's clock.
A shot may name a file instead of a clip: {"pic": "tmp/still_01.mp4", "in": 0, "out": 2.4}: a picture without its own sound (a
placeholder in a rhythm preview; never in a cut for delivery).
"grades": {"L07j": "eq=gamma=1.11:saturation=.96"} beside "shots" (or "grade" on one shot) is an ffmpeg filter over the whole picture of a clip: the light of a new clip
brought to the shots around it; measure the skin of both first. It changes the light of the shot, never a part of it (R27).
Captions and faces: every caption is compared with the faces of the uncaptioned picture. "cap_auto": true beside "shots" sets the height of each shot's
captions by itself (its own height, else the first of 1350, 1420, 1490 that lies under the chin; "cap_y" on a shot wins); without it a WARN caption names the shot and
the height it needs. A mouth that stays covered even at 1490 (the bottom of the 1:1 zone) is a framing fault: lift the face with "zoom" and a minus "dy".
"lufs": -16 brings the whole mix to that loudness (limiter at -2 dB).
"captions": false beside "shots": no caption file is read and none is burned (a cut whose captions are made elsewhere, such as new
intros for a body with its own caption style, or a rough cut of clips that are not finished yet).
"layers": [{"file", "at": scene second, "in", "out", "db" or "env": [[scene second, dB], ...], "fade_in", "fade_out", "lp", "hp",
"loop": seconds, "room": seconds of a dark tail (the next room), "music": true}] lays sounds and music (stems: <out>_fx.wav, _music.wav). A boom, an impact, a whoosh, a sting
also needs "why": what it adds ("the white flash: the jump to that evening"); without it WARN effect names it, and says when it lies on a hard cut (L670).

Picture: raw/<clip>_clean.mp4 (the finished clip without captions), else its take in plan.json. Voice: clips/<clip>.mp4 (the
finished voice chain), or the file named for it in "voice_files": {"L07h": "tmp/new/L07h.wav"} (to hear another treatment in the
same cut). Own sound: the no_vocals stem of the clip (own_sound.py), without the model's hiss (dehiss.py), levelled as own_sound.py does; a silent clip:
its raw's own sound + 2 dB (none when it was made with its sound off). The stem keeps some of the speaker's own consonants ("differently": its d was as loud as the word): a WARN names
the seconds; "own_db" -10 to -14 on that shot takes them out. Bed: one continuous loop under the whole scene, <bed_under> dB under the voice.
Captions: the rows of tmp/<clip>_tv.ass whose words are in a laid voice, moved to the scene's time and burned once at the end; a
row keeps its height; a row never starts before its voice or runs into the next row, nor stands on the last frame of the shot before; WARN caption names a row that comes up before its
words, WARN cheek a shot over which another shot's words run while the speaker stands at its edge with a still cheek (L669, people_check.py --over), WARN word cut a range that ends or starts inside a word (set it by the sound, not by the transcript), WARN voice track names sound in the voice track where no caption speaks. Writes <out.mp4>, <out>_list.json
(the shots with their scene times) and tmp/<out>_captions.ass, and prints every shot, the mean length and the loudness."""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from dehiss import dehiss
SR, FPS, SPF = 48000, 24, 2000
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "assets", "fonts")
E = json.load(open(sys.argv[1])); OUT = sys.argv[2]; NAME = os.path.basename(OUT)[:-4]
OLD = sys.argv[sys.argv.index("--sound") + 1] if "--sound" in sys.argv else None
if OLD and os.path.abspath(OLD) == os.path.abspath(OUT): sys.exit("--sound: give the new file another name than the old one")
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
src = lambda s: s.get("pic") or pic(s["clip"])
grade = lambda s: (lambda g: "," + g if g else "")(s.get("grade") or E.get("grades", {}).get(s.get("clip") or src(s)))
cache = {}
def sound(c):
    """(finished voice or None, own sound at its level) of a clip, both on the clip's clock"""
    if c in cache: return cache[c]
    if c in E.get("takes", {}): cache[c] = (pcm(E["takes"][c]["file"]), np.zeros((60 * SR, 2))); return cache[c]
    if CL[c].get("silent"):
        x = pcm(CL[c]["take"])              # a clip made with its sound off has none: silence (60 s covers any clip)
        cache[c] = (None, expand(dehiss(hp60(x) * 10 ** (2 / 20))) if len(x) > SR // 10 else np.zeros((60 * SR, 2))); return cache[c]
    vf = E.get("voice_files", {}).get(c) or f"clips/{c}.mp4"; v = pcm(vf); st = f"tmp/stems/htdemucs/{c}_src"; g = lufs(vf) - lufs(f"{st}/vocals.wav") + 2.0
    cache[c] = (v, expand(dehiss(hp60(pcm(f"{st}/no_vocals.wav")) * 10 ** (g / 20)))); return cache[c]
S = E["shots"]; t = 0
for s in S:
    s["fa"], s["fb"] = round(s["in"] * FPS), round(s["out"] * FPS); s["n"] = s["fb"] - s["fa"]; s["at"] = t; t += s["n"]
TOT = t
# picture: every shot cut on its frames from the clean picture, joined once
if OLD:
    k = lambda L: [(q.get("clip") or q.get("pic"), round(q["in"] * FPS), round(q["out"] * FPS)) for q in L]; a, b = k(json.load(open(OLD[:-4] + "_list.json"))), k(S)
    if a != b: sys.exit(f"--sound: the shots of {OLD} are not those of the list (first difference: {next(((x, y) for x, y in zip(a, b) if x != y), (len(a), len(b)))}): render the picture too")
files = sorted({src(s) for s in S}); idx = {f: i for i, f in enumerate(files)}; fc = []
for i, s in enumerate(S):
    z, dy, dx = s.get("zoom", 1), s.get("dy", 0), s.get("dx", 0)
    crop = f",scale=iw*{z}:ih*{z}:flags=lanczos,crop=480:854:clip((iw-480)/2+{dx}*480\\,0\\,iw-480):max(0\\,(ih-854)/2-{dy}*854)" if z != 1 or dy or dx else ""
    fc.append(f"[{idx[src(s)]}:v]trim=start_frame={s['fa']}:end_frame={s['fb']},setpts=PTS-STARTPTS,scale=480:854:flags=lanczos{crop}{grade(s)},setsar=1,format=yuv420p[p{i}]")
fc.append("".join(f"[p{i}]" for i in range(len(S))) + f"concat=n={len(S)}:v=1:a=0[v]")
if not OLD: run(*sum((["-i", f] for f in files), []), "-filter_complex", ";".join(fc), "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", f"tmp/{NAME}_pic.mp4")
# a shot that runs past a hard cut of its own clip shows the clip's next shot for a moment: 7 frames of the wife in her old look (C20_GIFTTAG_EN kitchen v3, 2026-12-24)
w = np.zeros((1, 3), np.int16) if OLD else np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"tmp/{NAME}_pic.mp4", "-vf", "scale=64:114:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 114 * 64 * 3).astype(np.int16)
dd = np.array([np.abs(w[i] - w[i - 1]).mean() for i in range(1, len(w))]); joins = {s["at"] for s in S}
for i in np.nonzero(dd > 14)[0] + 1:
    if i not in joins:
        s = next(x for x in S if x["at"] <= i < x["at"] + x["n"]); print(f"WARN cut    {i / FPS:.2f} s: {s.get('clip') or s['pic']} has a hard cut of its own at {(s['fa'] + i - s['at']) / FPS:.3f} s, inside this shot ({s['in']:.2f}-{s['out']:.2f}): end the shot before it, or start after it")
# sound: the voices at their clip's own times, the own sounds with their shots (40 ms crossfades), one bed under all
voice, own, laid = np.zeros((TOT * SPF, 2)), np.zeros((TOT * SPF, 2)), []
def add(dst, x, at, f_in, f_out):
    x = x.copy(); a, b = int(f_in * SR), int(f_out * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None] ** 2
    i0 = max(0, -at); x = x[i0:]; at = max(0, at); x = x[:max(0, len(dst) - at)]; dst[at:at + len(x)] += x      # a sound that starts after the cut's end is left out
def row_tail(o, s):
    """samples at the head of the shot in which its own sound is still that of the row before: the model cuts its sound up to 0.1 s after its picture"""
    h = SR // 100; a = s["fa"] * SPF; x = o[max(0, a - 6 * h):a + 40 * h].mean(1); m = len(x) // h
    if a < 6 * h or m < 40: return 0
    e = 10 * np.log10((x[:m * h].reshape(m, h) ** 2).mean(1) + 1e-10); pre, head, rest = np.median(e[:6]), e[6:18], max(np.percentile(e[20:], 60), -62)
    if min(pre, head[0]) < rest + 10 or abs(pre - head[0]) > 9: return 0
    n = next((i for i in range(1, 12) if head[i] <= rest + 5), 0)
    if not n: return 0
    w = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src(s), "-vf", f"select='between(n,{max(0, s['fa'] - 4)},{s['fa']})',scale=64:114:flags=area", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 114 * 64 * 3).astype(np.int16)
    return (n + 1) * h if len(w) > 1 and np.abs(w[1:] - w[:-1]).mean(1).max() > 14 else 0
for i, s in enumerate(S):
    if s.get("pic"): continue
    v, o = sound(s["clip"]); a, b = s["fa"] * SPF, s["fb"] * SPF; k = int(.02 * SR); a0, b0 = max(0, a - k), min(len(o), b + k); n = row_tail(o, s)
    if n: a0 = a + n; print(f"own tail {s['at'] / FPS:.2f} s: {s['clip']} still sounds of its row before for {n * 1000 // SR} ms after its own cut at {s['fa'] / FPS:.2f} s: left out")
    add(own, o[a0:b0] * 10 ** (s.get("own_db", 0) / 20), s["at"] * SPF - (a - a0), .02 if n else .04, .04)
    r = s["voice"] if "voice" in s else [s["fa"] / FPS, s["fb"] / FPS]
    if v is not None and r:
        for q in (r if isinstance(r[0], list) else [r]):
            x = v[int(q[0] * SR):int(q[1] * SR)]; at = s["at"] / FPS + q[0] - s["fa"] / FPS + (q[2] if len(q) > 2 else 0); add(voice, x * 10 ** ((q[3] if len(q) > 3 else 0) / 20), int(round(at * SR)), .008, q[4] if len(q) > 4 else .02); laid.append((s["clip"], q[0], q[1], at))
for y in E.get("voices", []):
    v = sound(y["clip"])[0]; add(voice, v[int(y["in"] * SR):int(y["out"] * SR)] * 10 ** (y.get("db", 0) / 20), int(round(y["at"] * SR)), .008, y.get("fade_out", .02)); laid.append((y["clip"], y["in"], y["out"], y["at"]))
    for s in S:                             # the mouth of the same clip on screen while its words are heard: the same clock, to a frame
        t0, t1 = s["at"] / FPS, (s["at"] + s["n"]) / FPS; ov = min(t1, y["at"] + y["out"] - y["in"]) - max(t0, y["at"]); off = (y["at"] - t0) - (y["in"] - s["fa"] / FPS)
        if not s.get("pic") and s["clip"] == y["clip"] and ov > .15 and abs(off) > 1.01 / FPS and not s.get("mouth_hidden"):
            print(f"WARN lips  {t0:.2f}-{t1:.2f} s: {s['clip']} is on screen but its words are heard {off * 1000:+.0f} ms from its mouth: set its \"in\" to {y['in'] - (y['at'] - t0):.3f}")
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
import breaths                              # the sobs, sighs, laughs and breaths that HappyWan made with the face: laid where the list names them, named where it does not
heard = list(laid)
for o in breaths.cut_off(laid, {**{k: v["file"] for k, v in E.get("takes", {}).items()}, **E.get("voice_files", {})}, breaths.soft_ends(E)): print(breaths.warn_cut(o))
for o in breaths.pressed(laid, {**{k: v["file"] for k, v in E.get("takes", {}).items()}, **E.get("voice_files", {})}): print(breaths.warn_pressed(o))      # a word's end, a breath or a zip that the cleaned voice no longer holds
BREATH = breaths.lay(S, voice, heard)
for c, a, b, at, lu in BREATH: print(f"breath {at:.2f} s: {c} {a:.2f}-{b:.2f}, {lu:+.0f} LU beside the words")
for o in breaths.left_out(S, heard, {c for c in CL if CL[c].get("silent")} | set(E.get("takes", {})), E.get("voice_files", {})): print(breaths.warn(o))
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
for y in E.get("layers", []):               # an accent has a job that the picture, the voice and the music do not do already, or it is left out (L670: the editor took two out of one ad)
    if y.get("music") or y.get("why") or not re.search(r"boom|impact|whoosh|swoosh|sting|riser|thud|slam|(?<![a-z])hit(?![a-z])", os.path.basename(y["file"]), re.I): continue
    d, k = min((abs(y["at"] - s["at"] / FPS), k) for k, s in enumerate(S)); plain = d < .12 and not any("fade" in str(s.get("grade", "")) for s in S[max(0, k - 1):k + 1])
    print(f"WARN effect  {y['at']:.2f} s: {os.path.basename(y['file'])}" + (" lies on a hard cut, where R31 lays no effect" if plain else "") + ': what does it add that the picture, the voice and the music do not? Write it in the layer as "why", or take the layer out (L670)')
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
# hiss between the words, layer by layer, at 1 to 4 kHz where the ear hears it: "static, as if badly recorded" (C20_NEIGHBOUR_EN L04, editor 2026-12-24)
# was a bed at -43, own sounds at -35 to -49 in most shots and voices at -38 and -46 dB to the speech; the repaired cut: -56, under -66, under -56
from scipy.ndimage import uniform_filter1d
band = lambda x: (lambda y: 10 * np.log10((y[:len(y) // 480 * 480].reshape(-1, 480) ** 2).mean(1) + 1e-12))(sosfiltfilt(butter(4, [1000, 4000], "band", fs=SR, output="sos"), x.mean(1)))
ev = 10 * np.log10((voice.mean(1)[:len(voice) // 480 * 480].reshape(-1, 480) ** 2).mean(1) + 1e-12)
if (ev > -45).sum() > 50:
    sp = np.percentile(ev[ev > -45], 60); quiet = ~(uniform_filter1d((ev > sp - 24).astype(float), 41) > 0); bv, bo = band(voice), band(own); bad = {"voice": [], "own sound": []}
    for s in S:
        i, j = int(s["at"] / FPS * 100) + 3, int((s["at"] + s["n"]) / FPS * 100) - 3; w = quiet[i:j]
        if s.get("pic") or w.sum() < 12: continue
        for n, x in (("voice", bv), ("own sound", bo)):
            if np.median(x[i:j][w]) - sp > -52: bad[n].append(f"{s['at'] / FPS:.1f} s {s['clip']} {np.median(x[i:j][w]) - sp:.0f}")
    for n, fix in (("voice", 'voice_restore.py, plan.json "voice_chain": "restore" (or clean_voice.py, "clean")'), ("own sound", "a real sound of the place, or dehiss.py missed it: look at the stem")):
        if bad[n]: print(f"WARN hiss  {n} between the words (dB to the speech at 1 to 4 kHz, clean is under -52): " + ", ".join(bad[n][:14]) + f": {fix}")
    if E.get("bed") and quiet.any() and np.median(band(bed)[:len(quiet)][quiet]) - sp > -52:
        print(f"WARN hiss  the bed is {np.median(band(bed)[:len(quiet)][quiet]) - sp:.0f} dB to the speech at 1 to 4 kHz (clean is under -52): between the lines it reads as static; low-pass it (6 dB per octave from about 600 Hz and again from 2.6 kHz), do not only turn it down")
mix = mix + LAY + MUS; sf.write(f"tmp/{NAME}_music.wav", MUS.astype(np.float32), SR); sf.write(f"tmp/{NAME}_fx.wav", (own + LAY).astype(np.float32), SR)
k = int(.02 * SR); mix[:k] *= np.linspace(0, 1, k)[:, None]; mix[-k:] *= np.linspace(1, 0, k)[:, None]
sf.write(f"tmp/{NAME}_mix.wav", mix.astype(np.float32), SR); sf.write(f"tmp/{NAME}_voice.wav", voice.astype(np.float32), SR)
# captions: the rows of the clips whose words are laid, on the scene's clock
ts = lambda x: sum(float(p) * m for p, m in zip(x.split(":"), (3600, 60, 1))); st = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
NOCAP = E.get("captions") is False      # a cut whose captions are made elsewhere (new intros for a body with its own caption style), or a rough cut of unfinished clips
rows, head = [], None
for c, a, b, at in ([] if NOCAP else laid):
    s = open(E.get("takes", {}).get(c, {}).get("ass") or f"tmp/{c}_tv.ass", encoding="utf-8").read(); head = head or s[:s.index("Dialogue:")]
    for m in re.finditer(r"^Dialogue: 0,([^,]+),([^,]+),(.*)$", s, re.M):
        u, w = ts(m[1]), ts(m[2])
        if min(w, b) - max(u, a) > .5 * (w - u): rows.append([at + max(u, a - .05) - a, at + min(w, b + .3) - a, m[3], at + min(w - .25, b) - a])
rows.sort(key=lambda r: r[0]); cuts = [x["at"] / FPS for x in S[1:]]
for r in rows:
    for c in cuts:
        if r[0] < c <= r[0] + .09: r[0] = c + .001                             # not on the last frame of the shot before
        elif r[0] < c < r[1] + .001 and c >= r[3] - .09: r[1] = c - .01; break  # the words end with the shot: so does the row
for r in rows:                              # a punched-in shot with its own caption height
    k = next((x for x in S if x["at"] / FPS <= r[0] + .06 < (x["at"] + x["n"]) / FPS), None)
    if k and k.get("cap_y"): r[2] = re.sub(r"pos\((\d+),\d+\)", lambda m: f"pos({m[1]},{k['cap_y']})", r[2])
def faces(name):
    """seconds -> [(top of the face, lower lip, chin, left and right corner of the mouth)] of every large face there, in the captions' 1080 x 1920"""
    import cv2, mediapipe as mp; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts"))
    from common import FACE_MODEL; from mediapipe.tasks.python import vision, BaseOptions
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2, min_face_detection_confidence=.4)); c = cv2.VideoCapture(name)
    def f(x):
        c.set(cv2.CAP_PROP_POS_FRAMES, min(TOT - 1, max(0, round(x * FPS)))); ok, i = c.read()
        q = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(i, cv2.COLOR_BGR2RGB))).face_landmarks if ok else []
        return [(p[10].y * 1920, p[17].y * 1920, p[152].y * 1920, min(p[61].x, p[291].x) * 1080, max(p[61].x, p[291].x) * 1080) for p in q if p[152].y - p[10].y > .12]
    f.close = lm.close; return f
def cap_fit(rows, auto):
    """captions under the chin: sets (auto) or names the height that a shot's captions need"""
    try: f = faces(f"tmp/{NAME}_pic.mp4")
    except Exception as e: print(f"note  captions not compared with the faces: {e}"); return
    need = {}; of = lambda r: next((i for i, x in enumerate(S) if x["at"] / FPS <= r[0] + .06 < (x["at"] + x["n"]) / FPS), None)
    for r in rows:
        m = re.search(r"pos\((\d+),(\d+)\)", r[2]); T = re.sub(r"\{[^}]*\}", "", r[2].split(",", 6)[-1]).split("\\N"); h = 66 * len(T); y, X, w = int(m[2]), int(m[1]), 13.5 * max(map(len, T))
        for x in (r[0] + .08, (r[0] + r[1]) / 2, r[1] - .08):
            for top, lo, chin, a, b in f(x):
                if b < X - w or a > X + w or top > y or chin < y - h - 10: continue      # beside, above or under the face
                n = chin + 12 + h; q = need.setdefault(of(r), [y, []]); q[0] = max(q[0], next((v for v in (y, 1350, 1420, 1490) if v >= n), 1490)); q[1].append((lo + 6 + h, x))
    f.close()
    for k, (y, L) in need.items():
        if k is None: continue
        if auto and not S[k].get("cap_y"):
            for r in rows:
                if of(r) == k: r[2] = re.sub(r"pos\((\d+),\d+\)", lambda m: f"pos({m[1]},{y})", r[2])
        worst, x = max(L)
        if worst > 1490: print(f"WARN caption  {x:.2f} s, shot {k + 1}: the caption covers the mouth even at the bottom of the 1:1 zone: lift the face (zoom and a minus dy)")
        elif not auto: print(f'WARN caption  {x:.2f} s, shot {k + 1}: the caption lies on the face: set "cap_y": {y} on that shot, or "cap_auto": true')
NOCAP = NOCAP or head is None              # nobody speaks in this cut: no captions to burn
if not NOCAP and not OLD: cap_fit(rows, E.get("cap_auto"))
def cap_words(rows):
    """each row against the laid voice: a row that comes up before its words (whisper stretches a first word over the silence or the breath
    before it), and sound in the voice track where no row speaks (steps that the isolation kept, a laugh, a missing row)"""
    lev = 20 * np.log10(np.sqrt((voice.mean(1)[:len(voice) // 480 * 480].reshape(-1, 480) ** 2).mean(1)) + 1e-9) - vl
    def runs(on, gap):
        q = []
        for i in np.flatnonzero(on):
            if q and i / 100 - q[-1][1] < gap: q[-1][1] = (i + 1) / 100
            else: q.append([i / 100, (i + 1) / 100])
        return q
    words = [q for q in runs(lev > -24, .15) if q[1] - q[0] >= .22]
    for r in rows:
        w = re.sub(r"\{[^}]*\}", "", r[2].split(",", 6)[-1])[:40]; q = next((q for q in words if q[1] > r[0] and q[0] < r[1]), None)
        if q and q[0] - r[0] > .3: print(f'WARN caption  {r[0]:.2f} s: "{w}" comes up {q[0] - r[0]:.1f} s before its words: correct the row in tmp/<clip>_tv.ass (subs_tv.py <clip> --burn)')
    free = lev > -24
    for r in rows: free[max(0, int((r[0] - .1) * 100)):int((r[1] + .1) * 100) + 1] = False
    for c, x, y, at, lu in BREATH: free[max(0, int((at - .1) * 100)):int((at + y - x + .1) * 100) + 1] = False
    for a, b in runs(free, 1.0):
        k = free[int(a * 100):int(b * 100)]; top = lev[int(a * 100):int(b * 100)][k].max()
        if k.sum() >= 12: print(f"WARN voice track  {a:.2f}-{b:.2f} s: {k.sum() / 100:.1f} s of sound where no caption speaks, up to {top:+.0f} dB to the voice: steps or a thud the isolation kept (narrow that shot's \"voice\", its own sound has them), a breath, a laugh, or a missing row")
if not NOCAP: cap_words(rows)
if not OLD:                                 # one shot's words over the picture of another, at whose edge the speaker stands with a cheek that does not move (WARN cheek)
    try: import people_check; people_check.over([(s["at"] / FPS, (s["at"] + s["n"]) / FPS, s.get("clip") or os.path.basename(s["pic"]), None if s.get("pic") else s["clip"], (s["at"] - s["fa"]) / FPS) for s in S], [o for o in laid if o[0] not in E.get("takes", {})], f"tmp/{NAME}_pic.mp4", NAME)
    except Exception as x: print(f"note  the check for the speaker's still cheek did not run ({x}): look yourself at every shot over which another shot's words run")
rows = [r[:3] for r in rows]
for q, r in zip(rows, rows[1:]): q[1] = min(q[1], r[0] - .02)
if OLD and not NOCAP:
    o = f"tmp/{os.path.basename(OLD)[:-4]}_captions.ass"; txt = lambda x: re.sub(r"\{[^}]*\}", "", x); was = open(o, encoding="utf-8").read(); W = [(ts(m[1]), txt(m[2])) for m in re.finditer(r"^Dialogue: 0,([^,]+),[^,]+,(.*)$", was, re.M)]
    bad = next((f"{a:.2f} s {txt(x)[-40:]!r}" for (a, b, x), (c, y) in zip(rows, W) if abs(max(0, a) - c) > .03 or txt(x) != y), None) or (f"{len(rows)} rows, {len(W)} before" if len(rows) != len(W) else None)
    if bad: sys.exit(f"--sound: the captions are no longer those of {OLD} ({bad}): render the picture too")
    if o != f"tmp/{NAME}_captions.ass": open(f"tmp/{NAME}_captions.ass", "w", encoding="utf-8").write(was)
elif not NOCAP: open(f"tmp/{NAME}_captions.ass", "w", encoding="utf-8").write(head + "\n".join(f"Dialogue: 0,{st(max(0, a))},{st(min(b, TOT / FPS))},{x}" for a, b, x in rows) + "\n")
G = (E["lufs"] - lufs(f"tmp/{NAME}_mix.wav")) if E.get("lufs") else 0
if OLD: run("-i", OLD, "-i", f"tmp/{NAME}_mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={G:.2f}dB,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", OUT)
else: run("-i", f"tmp/{NAME}_pic.mp4", "-i", f"tmp/{NAME}_mix.wav", "-vf", "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" + ("" if NOCAP else f",ass=tmp/{NAME}_captions.ass:fontsdir={FD}"), "-map", "0:v", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-af", f"volume={G:.2f}dB,alimiter=limit=0.8:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", OUT)
json.dump([{**{k: s.get(k) for k in ("clip", "pic", "in", "out") if k in s}, "t0": round(s["at"] / FPS, 3), "t1": round((s["at"] + s["n"]) / FPS, 3), "note": s.get("note", "")} for s in S], open(OUT[:-4] + "_list.json", "w"), indent=1, ensure_ascii=False)
for s in S: print(f"{s['at'] / FPS:7.2f} {s['n'] / FPS:5.2f} s  {s.get('clip') or os.path.basename(s['pic'])} {s['fa'] / FPS:6.2f}-{s['fb'] / FPS:6.2f}  {s.get('note', '')}")
r = subprocess.run(["ffmpeg", "-nostdin", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
L = [s["n"] / FPS for s in S]
print(f"{OUT}: {TOT / FPS:.2f} s, {len(S)} shots, mean {np.mean(L):.2f} s, longest {max(L):.2f}, shortest {min(L):.2f}; {len(rows)} captions; {re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]} LUFS, peak {re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]}")
