#!/usr/bin/env python3
"""Replace the voices of a generated clip with the cast's ElevenLabs voices, keeping the clip's own performance.

Why (editor, 2026-12-15, C20_TRAKTOR_DE): HappyWan re-performs the reference audio and in quiet rooms its voices sound
robotic. ElevenLabs speech-to-speech (voice changer) keeps the timing, emotion and breaths of the clip's speech, so
the lips stay in sync, and gives each character the natural voice of the cast (voices.json). The picture, the cuts and
the room sound (demucs no_vocals stem) stay exactly as they are.

    python3 voice_swap.py <clip_id> <src.mp4> [--model eleven_voice_changer_v2] [--rows logs/<clip>_subs.log]
        -> raw/<clip_id>_vs.mp4   (then finish_clip.sh on it as usual)

Speaker spans come from the subtitle log of the clip's last finish_clip run (start, end, name per row); each span is
widened to the midpoint towards the neighbouring speaker (at most 0.6 s) so breaths and laughs go with their speaker.
Run from the ad folder. Needs demucs, ffmpeg and the ElevenLabs key (cloud: the network secret adds it)."""
import json, os, re, subprocess, sys
import numpy as np
SR = 44100
a = [x for x in sys.argv[1:] if not x.startswith("--")]
opt = {sys.argv[i]: sys.argv[i + 1] for i in range(1, len(sys.argv) - 1) if sys.argv[i].startswith("--")}
a = [x for x in a if x not in opt.values()]
if len(a) != 2: sys.exit(__doc__)
cid, src = a; model = opt.get("--model", "eleven_voice_changer_v2"); rows_f = opt.get("--rows", f"logs/{cid}_subs.log")
V = json.load(open("voices.json")); key = os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).astype(np.float64)
rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
# 1 stems
name = os.path.splitext(os.path.basename(src))[0]; sd = f"tmp/stems/out/htdemucs/{name}"
if not os.path.exists(f"{sd}/vocals.wav"):
    os.makedirs("tmp/stems", exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), f"tmp/stems/{name}.wav"], check=True)
    subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems", "vocals", "-o", "tmp/stems/out", f"tmp/stems/{name}.wav"],
                   check=True, capture_output=True)
voc, bed = load(f"{sd}/vocals.wav"), load(f"{sd}/no_vocals.wav"); n = min(len(voc), len(bed)); voc, bed = voc[:n], bed[:n]
# 2 speaker spans
rows = [(float(s), float(e), nm) for s, e, nm in re.findall(r"^\s*([0-9.]+)-\s*([0-9.]+)\s+(\S+)\s", open(rows_f).read(), re.M)]
if not rows: sys.exit(f"no subtitle rows in {rows_f}: run finish_clip.sh on the clip first")
spans = []
for i, (s, e, nm) in enumerate(rows):
    lo = max(0.0, s - 0.6) if i == 0 else max(s - 0.6, (rows[i - 1][1] + s) / 2)
    hi = min(n / SR, e + 0.6) if i == len(rows) - 1 else min(e + 0.6, (e + rows[i + 1][0]) / 2)
    if spans and spans[-1][2] == nm and lo - spans[-1][1] < 0.05: spans[-1][1] = hi
    else: spans.append([lo, hi, nm])
out = bed.copy(); fade = int(0.03 * SR); os.makedirs("tmp/vs", exist_ok=True)
for nm in sorted({x[2] for x in spans}):
    if nm not in V: sys.exit(f"voices.json has no voice for {nm}")
    mask = np.zeros(n)
    for lo, hi, who in spans:
        if who != nm: continue
        i0, i1 = int(lo * SR), min(n, int(hi * SR)); w = np.ones(i1 - i0); k = min(fade, (i1 - i0) // 2)
        w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k); mask[i0:i1] = np.maximum(mask[i0:i1], w)
    part = voc * mask; inp = f"tmp/vs/{cid}_{nm}_in.wav"; outp = f"tmp/vs/{cid}_{nm}_out.mp3"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", inp], input=part.tobytes(), check=True)
    code = subprocess.run(["curl", "-sS", "-m", "600", "-o", outp, "-w", "%{http_code}", "-X", "POST",
                           f"https://api.elevenlabs.io/v1/speech-to-speech/{V[nm]}?output_format=mp3_44100_192",
                           "-H", "xi-api-key: " + key, "-F", f"audio=@{inp}", "--form-string", f"model_id={model}",
                           "--form-string", "remove_background_noise=false"], capture_output=True, text=True).stdout
    if code != "200": sys.exit(f"ElevenLabs speech-to-speech answered {code} for {nm}: " + open(outp, errors="replace").read()[:300])
    conv = load(outp)
    # the converted track keeps the timing; correct a small constant lag by the energy envelopes
    def env(x): return np.sqrt(np.convolve(x[::10] ** 2, np.ones(441) / 441, "same"))
    ea, eb = env(part), env(conv); m_ = min(len(ea), len(eb)); best, lag = -1.0, 0
    for l in range(-1323, 1324, 21):                      # +-0.3 s in 4.8 ms steps (decimated by 10)
        x, y = (ea[l:m_], eb[:m_ - l]) if l >= 0 else (ea[:m_ + l], eb[-l:m_])
        c = float(np.dot(x - x.mean(), y - y.mean()) / (np.linalg.norm(x - x.mean()) * np.linalg.norm(y - y.mean()) + 1e-9))
        if c > best: best, lag = c, l
    shift = lag * 10; conv2 = np.zeros(n)
    if shift >= 0: L = min(n - shift, len(conv)); conv2[shift:shift + L] = conv[:L]
    else: L = min(n, len(conv) + shift); conv2[:L] = conv[-shift:-shift + L]
    conv2 *= mask
    for lo, hi, who in spans:                               # level of every span back to the clip's own level
        if who != nm: continue
        i0, i1 = int(lo * SR), min(n, int(hi * SR)); g = rms(part[i0:i1]) / rms(conv2[i0:i1])
        conv2[i0:i1] *= min(4.0, max(0.25, g))
    out += conv2
    print(f"  {nm}: {sum(hi - lo for lo, hi, w in spans if w == nm):.1f} s converted with {model}, envelope match {best:.2f}, lag {shift / SR * 1000:+.0f} ms")
dst = f"raw/{cid}_vs.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-i", src, "-map", "1:v", "-map", "0:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", dst], input=out.tobytes(), check=True)
print(f"{dst}: voices of {', '.join(sorted({x[2] for x in spans}))} replaced; picture, cuts and room sound unchanged")
