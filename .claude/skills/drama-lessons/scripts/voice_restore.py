#!/usr/bin/env python3
"""The generated voice of a clip brought back to studio quality, free and without a take laid over it (chain "restore", chosen by
the editor's ear over clean_voice.py for the whole of C20_NEIGHBOUR_EN, 2026-12-28: 'Glasovi B').

Why (editor 2026-12-24, C20_GIFTTAG_EN: 'glasovi so slabe kvalitete ... s tem imam tezave v veliko dramah'): measured on 25
clips with voice_score.py, HappyWan re-performs a clean guide (7.4) with a coded, dull voice (6.4 to 6.9), voice isolation
brings back a part (+0.3) and close_mic.py lost it again (12 of 12 kitchen clips): its 3:1 compressor lifts the codec noise
between the harmonics. This chain has no compressor and needs no ElevenLabs isolation:
  1 restoration with Sidon v0.1 (sarulab-speech, MIT licence) from the clip's RAW sound: the same performance, words and timing
    (within 10 ms of the raw sound), 48 kHz, without room, noise and codec dirt;
  2 the tone matched to the guide take of the same words (Audio 1), at most 5 dB a band: the cast voice's own colour;
  3 the gaps between the words at most 10 dB quieter; 4 every phrase three quarters of the way to the same level, at most
    3.5 dB, the gain changes only in the pauses; 5 -16 LUFS, peaks held at -1.7 dB.
Sounds the isolation step muted (words the model invented) stay muted when tmp/iso/<clip>_voice.wav is there.
The model keeps only the person. A sound that the story needs and that lived in the voice track (a phone's buzz before "Hello?", the
steps of someone walking off) goes with the noise: LOST names it, and it comes back from the raw sound without its hiss (dehiss.py) with
plan.json "voice_keep": {"<clip>": ["<from>-<to>@<dB>", ...]} or --keep <from>-<to>@<dB>[,...] (dB against its level in the raw clip).

    python3 voice_restore.py <clip_id> [<raw.mp4>] [--guide <audio 1>] [--out <out.wav>]     from the ad folder
    python3 voice_restore.py <clip_id> <clip_id> ...                                         the model is loaded once: 4 to 7 s a clip
        -> tmp/voice_new/<clip_id>.wav. Hear it in the cut: intercut.py EDL "voice_files": {"<clip>": "tmp/voice_new/<clip>.wav"}
The first run fetches the model (1 GB) from huggingface.co into ~/.cache/td_voice; then about 1 s of work per second of sound.
Prints LOST for a sound of the person (laugh, sob, last consonant) that did not come through and LAG when the timing moved:
listen there, and keep the isolated voice for that place. How it sounds is the editor's to judge."""
import glob, json, os, re, subprocess, sys, warnings
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, firwin2
warnings.filterwarnings("ignore"); HOME = os.path.expanduser("~/.cache/td_voice/sidon"); URL = "https://huggingface.co/sarulab-speech/sidon-v0.1/resolve/main"; SR = 48000
BANDS = np.array([80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000])

def load(f, sr=SR, af=None):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn"] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    if not r.stdout: sys.exit(f"no sound in {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)

def model():
    import torch
    pkg = os.path.expanduser("~/.cache/td_voice/pkg"); sys.path.append(pkg)
    try: import transformers
    except ImportError:                       # a fresh cloud machine has no transformers: into the tool's own folder, nothing of the system changes
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", pkg, "transformers==5.27.1", "tokenizers>=0.23.1,<0.24.0", "regex"], check=True, capture_output=True); import importlib; importlib.invalidate_caches(); import transformers
    os.makedirs(HOME, exist_ok=True)
    for f, size in (("feature_extractor_cpu.pt", 795498929), ("decoder_cpu.pt", 209824877)):
        p = f"{HOME}/{f}"
        if not os.path.exists(p) or os.path.getsize(p) != size:
            print(f"fetching {f} ({size // 10**6} MB) ...", flush=True)
            subprocess.run(["curl", "-sSL", "--retry", "5", "--retry-delay", "15", "--retry-all-errors", "-f", "-m", "900", "-o", p + ".part", f"{URL}/{f}"], check=False)
            if not os.path.exists(p + ".part") or os.path.getsize(p + ".part") != size: sys.exit(f"{f} did not arrive whole (huggingface.co limits the rate: wait a minute and run again)")
            os.replace(p + ".part", p)
    torch.set_num_threads(max(1, min(4, os.cpu_count() or 1)))
    pre = transformers.SeamlessM4TFeatureExtractor(feature_size=80, num_mel_bins=80, padding_side="right", padding_value=1.0, sampling_rate=16000, stride=2)
    # torch 2.16 no longer shows torch.jit.load by that name (AttributeError in a cloud session, 2026-12-25): the loader itself is still there
    jl = getattr(torch.jit, "load", None) or __import__("torch.jit._serialization", fromlist=["load"]).load
    fe, de = (jl(f"{HOME}/{f}", map_location="cpu") for f in ("feature_extractor_cpu.pt", "decoder_cpu.pt")); return torch, pre, fe, de

def restore(x, m, step=20.0, pad=1.0):
    """x at 16 kHz -> 48 kHz, in pieces of <step> s with <pad> s of context on both sides, faded over each other"""
    torch, pre, fe, de = m; n = len(x); peak = np.abs(x).max() + 1e-9; x = (x / peak * .9).astype(np.float32); out = np.zeros(n * 3 + SR); w = np.zeros_like(out); S, P = int(step * 16000), int(pad * 16000)
    for a in range(0, n, S):
        i, j = max(0, a - P), min(n, a + S + P); c = np.pad(x[i:j], (160, 4800 if j == n else 160))
        with torch.inference_mode(): y = de(fe(pre(c, sampling_rate=16000, return_tensors="pt")["input_features"])["last_hidden_state"].transpose(1, 2)).reshape(-1).numpy()[:-960]   # its last 10 ms are a click as loud as the voice: silence behind the clip, and the end cut off
        o = i * 3 - 480; k = np.arange(len(y)); r = np.minimum(1, np.minimum((k + 1) / 24000, (len(y) - k) / 24000)) if n > S else np.ones(len(y)); lo = max(0, -o); e = min(len(y), len(out) - o)
        out[o + lo:o + e] += (y * r)[lo:e]; w[o + lo:o + e] += r[lo:e]
    return (out / np.maximum(w, 1e-6))[:n * 3] / .9 * peak

def tone(x, n=4096, h=1024):
    F = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n); P = np.abs(np.fft.rfft(F, axis=1)) ** 2; e = 10 * np.log10(P.sum(1) + 1e-12); P = P[e > np.percentile(e, 95) - 20]; P = P / P.sum(1, keepdims=True); f = np.fft.rfftfreq(n, 1 / SR)
    return np.array([10 * np.log10(P[:, (f >= c / 2 ** .25) & (f < c * 2 ** .25)].sum(1).mean() + 1e-12) for c in BANDS])

def match(y, g, lim=5.0):
    d = tone(g) - tone(y); d -= d[(BANDS >= 400) & (BANDS <= 2000)].mean(); d = np.clip(np.convolve(np.pad(d, 1, "edge"), [.25, .5, .25], "valid"), -lim, lim); d[BANDS > 10000] = d[BANDS == 10000][0] * .5   # the guide goes in at 24 kHz: nothing to match over 10 kHz
    return fftconvolve(y, firwin2(4097, np.r_[0, 60, BANDS, SR / 2] / (SR / 2), 10 ** (np.r_[-40, d[0] - 6, d, d[-1]] / 20)), "same"), d

def gaps(y, floor=-10.0):
    r = 20 * np.log10(np.sqrt(np.convolve(y ** 2, np.ones(960) / 960, "same")) + 1e-9); g = np.clip(r - (np.percentile(r, 95) - 38), floor, 0)
    g = np.maximum.reduceat(g, np.arange(0, len(g), 480)).repeat(480)[:len(g)]; return y * 10 ** (np.convolve(g, np.ones(1920) / 1920, "same") / 20)

def ride(y, words=None, most=3.5, share=.75):
    """phrases to one level; with word times only phrases that hold words (a laugh or a sob keeps its own level)"""
    h = 480; r = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); on = r > np.percentile(r, 97) - 26; P = []; i = 0
    while i < len(on):
        if on[i]:
            j = k = i
            while k < len(on) and k - j < 30: j = k if on[k] else j; k += 1
            P.append((i, j + 1)); i = j + 1
        i += 1
    if not P: return y, []
    lv = [10 * np.log10((10 ** (r[a:b][r[a:b] > r[a:b].max() - 20] / 10)).mean()) for a, b in P]; said = [words is None or any(q[0] * 100 < b and q[1] * 100 > a for q in words) for a, b in P]
    aim = np.median([l for l, (a, b), s in zip(lv, P, said) if b - a > 40 and s] or lv); x, g = [0.0], [0.0]
    for (a, b), l, s in zip(P, lv, said): d = float(np.clip((aim - l) * share, -most, most)) if s and b - a > 20 else 0.0; x += [a - 8, b + 8]; g += [d, d]
    g[0] = g[1]; x = np.maximum.accumulate(np.array(x, float)); return y * 10 ** (np.interp(np.arange(len(y)) / h, x, g) / 20), [(a / 100, b / 100, round(v, 1)) for (a, b), v in zip(P, g[1::2])]

def level(y, out, lufs=-16.0):
    y = y / (np.abs(y).max() + 1e-9) * .5; t = out + ".t.wav"; sf.write(t, y, SR, subtype="FLOAT")
    i = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", t, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t, "-af", f"volume={lufs - i:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false", "-c:a", "pcm_s24le", "-ar", str(SR), out], check=True); os.remove(t); return 20 * np.log10(np.abs(y).max()) + lufs - i

def env(x, sr=16000): r = 10 * np.log10(np.convolve(x ** 2, np.ones(800) / 800, "same")[::160] + 1e-12); return r - np.percentile(r, 95)
def spans(on, least):
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i >= least: yield i, j
            i = j
        i += 1

def keep(y, raw, spec):
    """sounds of the clip that are no voice, back from the raw sound without its hiss, at the level they had against the speech there"""
    from dehiss import dehiss
    x = dehiss(load(raw)[:, None], voiced=True)[:, 0]; p95 = lambda z: np.percentile(10 * np.log10(np.convolve(z ** 2, np.ones(2400) / 2400, "same")[::480] + 1e-12), 95); g = p95(y) - p95(load(raw)); y = y.copy()
    for q in spec:
        t, _, d = q.partition("@"); a, b = (int(float(v) * SR) for v in t.split("-")); b = min(b, len(x), len(y)); f = min(int(.04 * SR), (b - a) // 3); w = np.ones(b - a); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
        y[a:b] += x[a:b] * w * 10 ** ((g + float(d or 0)) / 20); print(f"kept from the raw sound: {t} s, {float(d or 0):+.0f} dB")
    return y

def job_guide(c):
    """Audio 1 of the clip's own job file"""
    for f in sorted(glob.glob(f"comfy-*/jobs_{c}.json")) + sorted(glob.glob(f"jobs_{c}.json")):
        a = [q for j in json.load(open(f)) for q in j.get("audio", [])]
        if a and os.path.exists(a[0]): return a[0]

def one(c, M, raw=None, opt={}):
    P = json.load(open("plan.json")) if os.path.exists("plan.json") else {}
    take = next((q.get("take") for q in (P.get("clips") or []) + [q for l in P.get("locations", []) for q in l.get("clips", [])] if q.get("id") == c and q.get("take")), None)   # a plan with "clips" and "locations" holds the id twice, the take only once
    if not (raw or take):      # no "take" in plan.json: the take in use by the team's record (progress.py clip <id> best t<k>), raw/<id>_t<k>.mp4
        try: k = json.load(open("progress.json")).get("clips", {}).get(c, {}).get("best")
        except Exception: k = None
        take = next((f for f in (f"raw/{c}_{k}_smooth.mp4", f"raw/{c}_{k}.mp4") if k and os.path.exists(f)), None)
    raw = raw or take or sys.exit(f"no take for {c} in plan.json or progress.json: name the raw clip")
    guide = opt.get("--guide") or next((f for f in (f"tmp/dlg/{c}_audio1.wav", f"scenes/{c}.mp3", f"tmp/dlg/{c}_audio.wav") if os.path.exists(f)), None) or job_guide(c); out = opt.get("--out", f"tmp/voice_new/{c}.wav"); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    y = restore(load(raw, 16000, "highpass=f=50"), M)
    if guide: y, d = match(y, load(guide)); print("tone to the guide, dB:", " ".join(f"{b}:{v:+.0f}" for b, v in zip(BANDS, d) if abs(v) >= 1.5) or "within 1.5 dB")
    else: print("WARN no guide found: the tone is not matched to the cast voice")
    iso, vo = next(iter(glob.glob(f"tmp/iso/{c}_iso.*")), None), f"tmp/iso/{c}_voice.wav"
    if iso and os.path.exists(vo):   # what the isolation step muted stays muted (dBFS: voice_iso.py leaves -90 dBFS of noise there)
        ei, q = env(load(iso, 16000)), load(vo, 16000); ev = 10 * np.log10(np.convolve(q ** 2, np.ones(160) / 160, "same")[80::160] + 1e-12); n = min(len(ei), len(ev)); m = np.ones(len(y))
        for i, j in spans((ev[:n] < -84) & (ei[:n] > -45), 6): m[i * 480:j * 480] = 0; print(f"muted as before: {i / 100:.2f}-{j / 100:.2f} s")
        y = y * np.convolve(m, np.ones(960) / 960, "same")
    wf = f"tmp/words/{c}.json"; y, rd = ride(gaps(y), json.load(open(wf)) if os.path.exists(wf) else None)
    sp = list(P.get("voice_keep", {}).get(c, [])) + [q for q in opt.get("--keep", "").split(",") if q]; y = keep(y, raw, sp) if sp else y; pk = level(y, out)
    A, B = env(load(raw, 16000)), env(load(out, 16000)); n = min(len(A), len(B)); st = f"tmp/stems/htdemucs/{c}_src/vocals.wav"; V = env(load(st, 16000))[:n] if os.path.exists(st) else A[:n]
    for i, j in spans((V > -24) & (B[:len(V)] < V - 12), 8): print(f"LOST {i / 100:.2f}-{j / 100:.2f} s: a sound of the person at {V[i:j].max():.0f} dB is {B[i:j].max():.0f} dB in the restored voice: listen there")
    k = [float(np.dot(np.clip(A[20:n - 20], -40, 0) + 40, np.clip(np.roll(B[:n], -s)[20:n - 20], -40, 0) + 40)) for s in range(-8, 9)]; s = int(np.argmax(k)) - 8
    if abs(s) > 1: print(f"LAG {s * 10:+d} ms against the raw sound: check the lips")
    print(f"{out}: {len(y) / SR:.1f} s, phrases moved by {min([q[2] for q in rd], default=0):+.1f} to {max([q[2] for q in rd], default=0):+.1f} dB, loudest peak {pk:+.1f} dB before the limiter")

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; opt = {sys.argv[i]: sys.argv[i + 1] for i in range(1, len(sys.argv) - 1) if sys.argv[i].startswith("--")}; a = [x for x in a if x not in opt.values()]
    if not a: sys.exit(__doc__)
    M = model()
    if len(a) == 2 and os.path.splitext(a[1])[1]: one(a[0], M, a[1], opt)      # <clip> <raw.mp4>
    else:
        for c in a: print(c); one(c, M, None, opt)
