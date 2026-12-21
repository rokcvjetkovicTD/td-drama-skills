#!/usr/bin/env python3
"""The sound pass of one act as the editor approved it (C20_GIFTTAG_EN kitchen-to-mirror v3a, 116 s, editor 2026-12-21:
'Verzija A'; v5 with the spots on their frames and the gift's own tearing sound; built to the benchmark, reference/benchmark.md V1, R31, R48, R50, process.md 7 Levels). Stereo: the voice
dual mono in the centre, music and rooms wide (the team's mix_bed.py is mono). One continuous music theme
(mk_music_act_example.py): its base 18 dB under the voice, ducked at most 2.5 dB under words (so about 20 under them),
swelling 3 to 8 dB in the wordless gaps, lifted 12 dB to carry a wordless montage (no 10 s window more than 6 LU under
the cut, R50), settling before the next line; the 15 dB floor kept in every second where the voice sounds. Rooms: the
place's own bed per place, switched on the cut; spot effects only on actions the picture shows; one identical whoosh and
low hit on every glare, peaking on its white frame (R31, R48). One fixed gain to -16 LUFS, then a limiter.
Measured on the approved cut: -16.0 LUFS, peak -2.2 dBFS; everything but the voice a median 20.6 dB under it where it
sounds (benchmark V1 18.4); L/R correlation of the rest 0.60, of the voice 1.00.
Copy into the ad folder and change the files, the times (from the cut's frames and the voice's gaps) and the automation
points; run from the ad folder: python3 mix_act.py <music.mp3> <out.mp4>"""
import os, re, subprocess, sys, tempfile, numpy as np, soundfile as sf
SR = 48000; MUSIC, OUT = sys.argv[1], sys.argv[2]; VIDEO = "out/C20_GIFTTAG_EN_kitchen_to_mirror_v1.mp4"   # the approved picture
TMP = os.path.join(tempfile.mkdtemp(), "l.wav")
def load(p, ss=None, t=None):
    a = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t is not None else []) + ["-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).astype(np.float64).reshape(-1, 2)
def lufs(y):
    sf.write(TMP, y.astype(np.float32), SR)
    e = subprocess.run(["ffmpeg", "-nostdin", "-i", TMP, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def env(n, pts):                                   # piecewise-linear envelope from [(t, value), ...]
    ts, vs = zip(*pts); return np.interp(np.arange(n) / SR, ts, vs)
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VIDEO], capture_output=True, text=True).stdout)
N = int(D * SR); K, M = 77.0833, 87.125              # the glares' white frames: into the mornings, into the mirror
F0, N0, C0 = 12.042, 27.917, 30.167                   # the memories start and end, the present again
# 1. the voice, dual mono: the finished voices (no beds) at their places in the cut
voice = np.zeros((N, 2)); kv = load("tmp/L03v6_edit.mp4"); voice[:len(kv)] = kv[:N]
V = lufs(kv); lv = load("clips/L04b.mp4"); lv *= 10 ** ((V + 1.0 - lufs(lv)) / 20)
i = int(M * SR); voice[i:i + len(lv)] += lv[:N - i]
def lay(track, y, at, target, pts=None):          # y at 'at' s, its loudness at V + target, then an envelope in cut time
    y = y * 10 ** ((V + target - lufs(y)) / 20); i = int(at * SR); j = min(N, i + len(y)); seg = y[:j - i]
    if pts: seg = seg * env(N, pts)[i:j, None]
    track[i:j] += seg
def loop(p, sec):                                  # a stereo bed looped with 1.5 s crossfades
    y = load(p); f = int(1.5 * SR); out = y.copy(); r = np.linspace(0, 1, f)[:, None]
    while len(out) < sec * SR:
        out = np.concatenate([out[:-f], out[-f:] * (1 - r) + y[:f] * r, y[f:]])
    return out[:int(sec * SR)]
def peak_t(p):
    y = load(p).mean(1); h = SR // 100; e = [np.sqrt(np.mean(y[k:k + h] ** 2)) for k in range(0, len(y) - h, h)]; return int(np.argmax(e)) * 0.01
bed = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2))
# 2. rooms (process.md 7 Levels): the kitchen's fridge hum, birds in the mornings, rain at the bedroom window
lay(bed, loop("sfx/L03_roomtone_hp80.wav", D), 0.0, -25, [(0, 1), (F0, 1), (F0 + 0.5, 0), (N0, 0), (C0, 1), (M - 0.1, 1), (M + 0.2, 0)])
lay(bed, loop("sfx/K2M_birds.mp3", 12.0), K - 0.2, -22, [(K - 0.2, 0), (K + 0.3, 0.8), (80.9, 0.8), (81.2, 1.0), (84.5, 1.0), (84.8, 1.26), (M - 0.3, 1.26), (M + 0.1, 0)])
lay(bed, loop("sfx/K2M_rain.mp3", D - M + 0.5), M - 0.1, -25, [(M - 0.1, 0), (M + 0.3, 1), (D - 0.4, 1), (D, 0)])
# 3. spot effects on the frames of seen actions: each placed by its own loud part, never by the file's start (an ElevenLabs
#    file can lead in for 0.2 to 0.9 s); the action's frame from a sheet of every frame (L368; v3a laid the paper by its
#    start and the editor saw the rip 0.4 s late: "zvočni efekt pri odpiranju darila ... zaostaja")
lay(fx, load("sfx/S05a_cupboards2.wav"), 0.0, -16)                 # the search through the cupboards
lay(fx, load("sfx/K2M_weights.mp3"), 13.0, -22)                    # the gym memory
lay(fx, load("sfx/K2M_plate.mp3"), 17.3, -20)                      # the plate pushed away: its slide (+0.33 to +0.50) on the push at 17.75
# the gift opened: the insert's OWN sound from the raw clip, in sync by construction (a library rip lagged, then sounded
# doubled; L368): raw/S05d_t1.mp4 from its cut to the insert (3.0417 s) laid at that cut in the sequence (54.8333 s)
tear = load("raw/S05d_t1.mp4", 3.0417, 1.95); fi, fo = int(0.01 * SR), int(0.25 * SR)
tear[:fi] *= np.linspace(0, 1, fi)[:, None]; tear[-fo:] *= np.linspace(1, 0, fo)[:, None]
lay(fx, tear, 54.8333, -16)
lay(fx, load("sfx/K2M_sip.mp3"), 66.3, -18)                        # the first sip (visible)
lay(fx, load("sfx/K2M_scoop.mp3"), 77.02, -14)                     # the first morning's scoop: its pour (+0.73) on the thick stream at 77.75
w, wt = load("sfx/K2M_whoosh.mp3"), peak_t("sfx/K2M_whoosh.mp3"); hit = load("sfx/impact_low_phone.wav")
for g in (K, M):                                                    # one identical whoosh and low hit on each glare
    lay(fx, w, g - wt, -14); lay(fx, hit, g, -16)
# 4. music: the base 18 dB under the voice, then the automation in dB (gaps from the voice track: runs of 50 ms frames over -40 dBFS)
mu = load(MUSIC)[:N]; base = V - 18 - lufs(mu[:int(108 * SR)])   # measured before the track's own end fade
auto = [(0, -60), (1.5, 0), (29.95, 0), (30.6, 8), (36.6, 8), (37.0, 4),          # the gift seen (+8); it stays up under single words
        (38.55, 4), (38.9, 5), (39.6, 5), (40.9, 4), (41.15, 0),
        (43.45, 0), (44.2, 3), (45.4, 3), (45.95, 0),                               # after the hurt
        (54.75, 0), (55.6, 5), (58.0, 5), (58.7, 0),                                # the decision: the paper torn
        (61.05, 0), (62.0, 3), (68.0, 3), (68.7, 0),                                # the first cup and the sip
        (73.2, 0), (76.0, 6), (K, 12), (M - 0.3, 12), (M + 0.5, 9), (89.5, 9), (91.5, 0),   # the montage carried, the mirror settles
        (110.3, 0), (110.8, 3), (111.3, 3), (112.0, 6), (D - 0.3, 6), (D, -60)]     # the last line: up and resolving to the end
mg = env(N, auto)
H = SR // 20; nf = N // H + 1                      # light ducking: at most 2.5 dB, 100 ms down, 500 ms up
vdb = np.array([20 * np.log10(np.sqrt(np.mean(voice[k * H:(k + 1) * H, 0] ** 2)) + 1e-9) for k in range(nf)])
d = np.where(vdb > -40, -2.5, 0.0); s = np.zeros(nf)
for k in range(1, nf):
    c = 0.4 if d[k] < s[k - 1] else 0.1; s[k] = s[k - 1] + c * (d[k] - s[k - 1])
duck = np.interp(np.arange(N), (np.arange(nf) + 0.5) * H, s)
mus = mu * 10 ** ((base + mg + duck) / 20)[:, None]
# 5. the floor: where the voice sounds, everything else at least 15 dB under it in every second (the start text's rule)
def per_sec(x): return np.array([20 * np.log10(np.sqrt(np.mean(x[k:k + SR] ** 2)) + 1e-9) for k in range(0, N - SR + 1, SR // 2)])
for _ in range(3):
    rest = bed + fx + mus; vs, rs = per_sec(voice[:, 0]), per_sec(rest.mean(1))
    vo = np.array([np.mean(vdb[int(k * 10):int(k * 10) + 20] > -40) for k in range(len(vs))])
    bad = [(k, 15.5 - (vs[k] - rs[k])) for k in range(len(vs)) if vo[k] >= 0.4 and vs[k] - rs[k] < 15.5]
    if not bad: break
    extra = np.zeros(N)
    for k, dd in bad: extra[int(k * SR / 2):int(k * SR / 2) + SR] = np.minimum(extra[int(k * SR / 2):int(k * SR / 2) + SR], -dd)
    extra = np.convolve(extra, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    mus *= 10 ** (extra / 20)[:, None]
mix = voice + bed + fx + mus
G = -16.0 - lufs(mix); mix *= 10 ** (G / 20)
sf.write("tmp/act_mix.wav", mix.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", VIDEO, "-i", "tmp/act_mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "alimiter=limit=0.77:level=false", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", OUT], check=True)
for name, x in (("voice", voice), ("music", mus), ("bed", bed), ("fx", fx)): sf.write(f"tmp/act_{name}.wav", (x * 10 ** (G / 20)).astype(np.float32), SR)
e = subprocess.run(["ffmpeg", "-nostdin", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"{OUT}: {D:.2f} s, voice {V:.1f} LUFS, fixed gain {G:+.1f} dB -> {re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]} LUFS, peak {re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]} dBFS")
# then: arc_sheet.py <out> --sections ... (LEVEL lines), and the rest against the voice from tmp/act_*.wav
