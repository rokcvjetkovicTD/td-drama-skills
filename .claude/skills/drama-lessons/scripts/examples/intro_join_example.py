#!/usr/bin/env python3
"""EXAMPLE (C20_DANCE_EN, 2026-12-28; copy it into the ad folder and set the measured values): finish a new intro of an
intros-only iteration and join it to the unchanged body (run from the ad folder, after intercut.py with "captions": false):
    python3 edit/finish_intro.py <cut name, e.g. uvod2_v2_brez_podnapisov> <chunks.json> <out intro.mp4> <out final.mp4>

1 captions in the body's own style (measured on ref/reference.mp4: Arial Bold look = Liberation Sans Bold, size 24 at 480x854,
  white, black outline 2, soft shadow, bottom line at y 584 to 602, a second line above it), timed on the words heard in the
  cut's voice track (faster-whisper word times, each onset moved to where the voice really starts);
2 the white glare of the finished ad's join on the intro's last five frames (white at 8, 28, 48, 66 and 85 percent; the body's
  first six frames carry the fading half);
3 the body, unchanged: ref/reference.mp4 from frame 1270 (sample 2,540,000) to its end, picture and sound as they are;
  the intro's sound stops on the cut, the body's own sound starts on it, as in the finished ad.
chunks.json: the caption rows in order, "\\N" for the line break; every word must be heard in that order, or the script stops."""
import json, re, subprocess, sys, os
import numpy as np, soundfile as sf

NAME, CHUNKS, OUT_INTRO, OUT_FINAL = sys.argv[1:5]
FPS, SR, BODY_FRAME = 24, 48000, 1270
PIC, MIX, VOICE = f"tmp/{NAME}_pic.mp4", f"tmp/{NAME}_mix.wav", f"tmp/{NAME}_voice.wav"
def run(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
norm = lambda s: re.sub(r"[^a-z' ]", "", s.lower().replace("’", "'").replace("\\n", " ")).split()

# ---- 1 captions --------------------------------------------------------------------------------
from faster_whisper import WhisperModel
# a word right at the start of the track is easily missed ('Who' at 0.46 s): one second of silence is put before it for the transcript only
_v, _sr = sf.read(VOICE); PADW = f"tmp/{NAME}_voice_padded.wav"; sf.write(PADW, np.concatenate([np.zeros((_sr,) + _v.shape[1:], _v.dtype), _v]), _sr)
segs, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(PADW, word_timestamps=True, beam_size=5, language="en", condition_on_previous_text=False)
words = [(norm(w.word), max(0.0, w.start - 1.0), max(0.0, w.end - 1.0)) for s in segs for w in s.words]
words = [(t[0], a, b) for t, a, b in words if t and b > a]
v, sr = sf.read(VOICE); v = v.mean(axis=1) if v.ndim > 1 else v
env = np.sqrt(np.convolve(v ** 2, np.ones(480) / 480, "same")); lev = 20 * np.log10(env + 1e-9); top = np.percentile(lev, 95)
def onset(t0, t1):
    """where the voice really starts between t0 - 0.6 s and t1 (whisper stretches a first word back over the silence before it)"""
    a, b = int(max(0, t0 - 0.6) * sr), int(t1 * sr); on = np.flatnonzero(lev[a:b] > top - 28)
    if not len(on): return t0
    # the last run of sound that reaches t1: walk back from the word's end while the level stays up (gaps under 80 ms allowed)
    idx = on[-1]
    for i in on[::-1]:
        if idx - i > 0.08 * sr: break
        idx = i
    return max(t0 - 0.6, (a + idx) / sr)
chunks = json.load(open(CHUNKS)); rows = []; k = 0
for c in chunks:
    fixed = c.get("start") if isinstance(c, dict) else None; c = c["text"] if isinstance(c, dict) else c   # {"text", "start"}: a start set by hand, where a drawn-out first word misleads the onset search
    need = norm(c)
    got = [w[0] for w in words[k:k + len(need)]]
    if got != need: sys.exit(f"caption '{c}' does not match the words heard at word {k}: {' '.join(got)}")
    a, b = words[k][1], words[k + len(need) - 1][2]; a = (fixed + 0.04) if fixed is not None else onset(a, words[k][2]); rows.append([a, b, c]); k += len(need)
if k != len(words): sys.exit(f"{len(words) - k} word(s) heard after the last caption: {' '.join(w[0] for w in words[k:])}")
TOT = round(float(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", PIC], capture_output=True, text=True).stdout))
cuts = [s["t0"] for s in json.load(open(f"out/{NAME}_list.json"))][1:]
for i, r in enumerate(rows):
    r[0] = max(0.0, r[0] - 0.04); r[1] = r[1] + 0.30
    if r[1] - r[0] < 0.80: r[1] = r[0] + 0.80
    if i + 1 < len(rows): r[1] = min(r[1], rows[i + 1][0] - 0.06) if rows[i + 1][0] - 0.06 > r[0] + 0.4 else r[1]
    r[1] = min(r[1], TOT / FPS - 0.25)                      # the last caption is gone before the glare
    r[0], r[1] = round(r[0] * FPS) / FPS, round(r[1] * FPS) / FPS
for a, b in zip(rows, rows[1:]): a[1] = min(a[1], b[0] - 1 / FPS)
st = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 480
PlayResY: 854
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Body,Liberation Sans,24,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,2,1,2,20,20,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{st(a)},{st(b)},Body,,0,0,0,,{c}\n" for a, b, c in rows)
ASS = f"tmp/{NAME}_body_style.ass"; open(ASS, "w", encoding="utf-8").write(ass)
json.dump([{"t0": round(a, 3), "t1": round(b, 3), "text": c.replace("\\N", " / ")} for a, b, c in rows], open(f"out/{NAME}_captions.json", "w"), indent=1, ensure_ascii=False)
for a, b, c in rows: print(f"{a:6.2f}-{b:6.2f}  {c.replace(chr(92) + 'N', ' / ')}")

# ---- 2 the glare on the last five frames, captions burned --------------------------------------------
alphas = [0.08, 0.28, 0.48, 0.66, 0.85]; n0 = TOT - len(alphas)
expr = "+".join(f"eq(N\\,{n0 + i})*{a}" for i, a in enumerate(alphas))
LOSS = f"tmp/{NAME}_intro_lossless.mp4"
run("-i", PIC, "-f", "lavfi", "-i", f"color=white:s=480x854:r={FPS}", "-filter_complex",
    f"[0:v]ass={ASS}[c];[1:v]format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*({expr})'[w];[c][w]overlay=shortest=1,format=yuv420p[v]",
    "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", LOSS)
# the intro's sound: the mix as intercut made it (already at its loudness), a 20 ms fade at the very end
m, _ = sf.read(MIX); m = m[:TOT * SR // FPS]; k_ = int(0.02 * SR); m[-k_:] *= np.linspace(1, 0, k_)[:, None]
sf.write(f"tmp/{NAME}_intro.wav", m.astype(np.float32), SR)
run("-i", LOSS, "-i", f"tmp/{NAME}_intro.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", OUT_INTRO)

# ---- 3 the body, unchanged, after it ------------------------------------------------------------
BW = "tmp/body_audio.wav"
if not os.path.exists(BW): run("-i", "ref/reference.mp4", "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_f32le", BW)
b, _ = sf.read(BW); b = b[BODY_FRAME * SR // FPS:]
full = np.concatenate([m, b]); sf.write(f"tmp/{NAME}_final.wav", full.astype(np.float32), SR)
run("-i", LOSS, "-i", "ref/reference.mp4", "-i", f"tmp/{NAME}_final.wav", "-filter_complex",
    f"[1:v]trim=start_frame={BODY_FRAME},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,setsar=1[b];[0:v]fps={FPS},format=yuv420p,setsar=1[a];[a][b]concat=n=2:v=1:a=0[v]",
    "-map", "[v]", "-map", "2:a", "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", OUT_FINAL)
n = round(float(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", OUT_FINAL], capture_output=True, text=True).stdout))
print(f"{OUT_INTRO}: {TOT} frames ({TOT / FPS:.2f} s), {len(rows)} captions")
print(f"{OUT_FINAL}: {n} frames ({n / FPS:.2f} s) = {TOT} of the intro + {n - TOT} of the body (the body from frame {BODY_FRAME} has {8235 - BODY_FRAME}); {os.path.getsize(OUT_FINAL) / 1e6:.1f} MB")
