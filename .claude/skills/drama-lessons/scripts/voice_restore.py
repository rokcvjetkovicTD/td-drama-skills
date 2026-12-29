#!/usr/bin/env python3
"""The generated voice of a clip brought back to studio quality, free: the voice chain "restore", the default since 2026-12-28
(editor: 'Potrdi glas B' for C20_GIFTTAG_EN and as the start of every ad; 'Glasovi B' over clean_voice.py on C20_NEIGHBOUR_EN).

Why (editor 2026-12-24, C20_GIFTTAG_EN: 'glasovi so slabe kvalitete ... s tem imam tezave v veliko dramah'; 2026-12-28 after an A/B
in the cut: 'Potrdi glas B'): measured on 25 clips with voice_score.py, HappyWan re-performs a clean guide (7.4) with a coded, dull
voice (6.7), voice isolation brings back a part (7.0) and close_mic.py lost it again (6.8): its 3:1 compressor lifts the codec noise
between the harmonics. This chain (7.8) has no compressor and needs no ElevenLabs isolation:
  1 restoration with Sidon v0.1 (sarulab-speech, MIT licence) from the clip's RAW sound: the same performance, words and timing
    (within 10 ms of the raw sound), 48 kHz, without room, noise and codec dirt;
  2 the tone matched to the guide take of the same words (Audio 1), at most 5 dB a band: the cast voice's own colour. The highs of a
    dark take are not copied (Olivia, C20_GIFTTAG_EN L05f: matched to her take she was muffled beside Sarah, the fault the editor
    had already heard once), and no voice ends darker than the darkest one the editor approved, measured apart on the vowels and
    on the s and sh sounds (a line with few of them reads dark in any average and must not be lifted into hiss);
  3 the gaps between the words at most 10 dB quieter; 4 every phrase three quarters of the way to the same level, at most
    3.5 dB, the gain changes only in the pauses, a laugh or a sob keeps its own level; 5 -16 LUFS, peaks held at -1.7 dB.
The model keeps only the person. A sound that the story needs and that lived in the voice track (a phone's buzz before "Hello?", the
steps of someone walking off) goes with the noise: LOST and voice_swap.py name it, and it comes back from the raw sound without its hiss
(dehiss.py) with plan.json "voice_keep": {"<clip>": ["<from>-<to>@<dB>", ...]} or --keep (dB against its level in the raw clip).

    python3 voice_restore.py <clip_id> [<raw.mp4>] [--guide <audio 1>] [--out <out.wav>] [--mute a-b ...] [--raw a-b ...] [--finish]
    python3 voice_restore.py <clip_id> <clip_id> ... [--finish]    many clips, the model loaded once: 4 to 7 s a clip (from the ad folder)
        without a raw clip: tmp/iso/<clip>_src.wav, the raw sound that was finished last, else the take of plan.json or progress.json
        -> tmp/voice_new/<clip_id>.wav; a finished clip gets it with voice_swap.py --lay, a cut with intercut.py "voice_files", a
        finished mix with voice_swap_mix.py
--finish     what finish_wan.sh needs: also tmp/iso/<clip>_src.wav (the raw sound), tmp/iso/<clip>_voice.wav (this voice, for the
             lip and speech checks) and raw/<clip>_clean.mp4 (the picture with this voice)
--mute a-b [a-b ...]  seconds to silence: a doubled word, a syllable or a sound the model invented (20 ms fades; the line INVENTED names the
             stretches where the restored voice is loud and the raw sound is not; all stretches after ONE --mute); kept in
             tmp/iso/<clip>_mutes.json for the next run on the same raw sound. What voice_iso.py muted stays muted too
--bright 3   this voice at least 3 dB clearer than that limit (its partner in the scene is clearer); kept for the next run
--keep a-b@dB  a sound of the story that is no voice, laid back in without its hiss (as plan.json "voice_keep")
--raw a-b    seconds where the clip's own raw sound stays (30 ms crossfades, at this voice's level): a laugh, a sob or a word
             that the restoration changed
--fetch      only fetch the model
The first run fetches the model (1 GB) from huggingface.co into ~/.cache/td_voice; then about 1 s of work per second of sound,
2 s when only tone, mutes or levels change (the restored sound stays in tmp/iso/<clip>_restored.wav)
(TD_THREADS=2 when several run side by side). Prints LOST for a sound of the person (laugh, sob, last consonant) that did not
come through and LAG when the timing moved: listen there, and keep the raw sound for that place (--raw). How it sounds is the
editor's to judge."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, warnings
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, firwin2
# Fetched from one fixed commit, never from main: the repo is public (2026-12-29) and a changed upstream model (these two files are TorchScript programs) must not reach a session unseen.
warnings.filterwarnings("ignore"); HOME = os.path.expanduser("~/.cache/td_voice/sidon"); URL = "https://huggingface.co/sarulab-speech/sidon-v0.1/resolve/b3b02d8bbd55fdbc410e6e46e76ef95ace4fbf52"; SR = 48000
BANDS = np.array([80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000])

def load(f, sr=SR, af=None):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn"] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    if not r.stdout: sys.exit(f"no sound in {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)

def fetch():
    os.makedirs(HOME, exist_ok=True)
    for f, size in (("feature_extractor_cpu.pt", 795498929), ("decoder_cpu.pt", 209824877)):
        p = f"{HOME}/{f}"
        if not os.path.exists(p) or os.path.getsize(p) != size:
            print(f"fetching {f} ({size // 10**6} MB) ...", flush=True)
            subprocess.run(["curl", "-sSL", "--retry", "5", "--retry-delay", "15", "--retry-all-errors", "-f", "-m", "900", "-o", p + ".part", f"{URL}/{f}"], check=False)
            if not os.path.exists(p + ".part") or os.path.getsize(p + ".part") != size: sys.exit(f"{f} did not arrive whole (huggingface.co limits the rate: wait a minute and run again)")
            os.replace(p + ".part", p)

def model():
    fetch(); import torch; pkg = os.path.expanduser("~/.cache/td_voice/pkg"); sys.path.append(pkg)
    try: import transformers
    except ImportError:                       # a machine without setup.sh's packages: into the tool's own folder, nothing of the system changes
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", pkg, "transformers==5.27.1", "tokenizers>=0.23.1,<0.24.0", "regex"], check=True, capture_output=True); import importlib; importlib.invalidate_caches(); import transformers
    torch.set_num_threads(int(os.environ.get("TD_THREADS", 0)) or max(1, min(4, os.cpu_count() or 1)))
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

def match(y, g, lim=5.0, dark=False):
    d = tone(g) - tone(y); d -= d[(BANDS >= 400) & (BANDS <= 2000)].mean(); d = np.clip(np.convolve(np.pad(d, 1, "edge"), [.25, .5, .25], "valid"), -lim, lim); d[BANDS > 10000] = d[BANDS == 10000][0] * .5   # the guide goes in at 24 kHz: nothing to match over 10 kHz
    if dark: d[BANDS >= 2000] = np.maximum(d[BANDS >= 2000], 0)
    return fftconvolve(y, firwin2(4097, np.r_[0, 60, BANDS, SR / 2] / (SR / 2), 10 ** (np.r_[-40, d[0] - 6, d, d[-1]] / 20)), "same"), d

CLEAR, SIB = np.array([-19.5, -26.6]), -13.8      # vowels at 2-3.5 and 3.5-6 kHz against 250 Hz to 1 kHz; s and sh at 4.5-11 kHz against the vowels: the darkest of the voices approved with 'Potrdi glas B'
def clarity(y):
    """(vowels at 2-3.5 and 3.5-6 kHz, s and sh sounds, the 5 ms frames that hold them); None where there is too little to measure"""
    from scipy.signal import resample_poly
    n, h = 1024, 240; F = np.lib.stride_tricks.sliding_window_view(np.pad(y, (n // 2, n)), n)[::h] * np.hanning(n); P = np.abs(np.fft.rfft(F, axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); bp = lambda a, b: P[:, (f >= a) & (f < b)].sum(1) + 1e-20
    lo, hi = bp(200, 3000), bp(4500, 11000); v = np.repeat(voiced(resample_poly(y, 1, 3)), 2); m = min(len(v), len(lo)); lo, hi, v = lo[:m], hi[:m], v[:m]; e, r = 10 * np.log10(lo + hi), 10 * np.log10(hi / lo); vow = v & (e > np.percentile(e, 97) - 20) & (r < -10)
    if vow.sum() < 120: return None, None, np.zeros(m, bool)
    ref = 10 * np.log10(bp(250, 1000)[:m][vow].mean()); H = 10 * np.log10(hi) - ref; s = (r > 0) & (H > -34); q = H[(r > 0) & (H > -30)]; return np.array([10 * np.log10(bp(a, b)[:m][vow].mean()) - ref for a, b in ((2000, 3500), (3500, 6000))]), float(np.percentile(q, 75)) if len(q) > 12 else None, s
def clear(y, more=0.0):
    """a voice darker than the limit is lifted to it: the vowels by an equaliser (at most 6 dB), the s and sh sounds on their own frames (at most 7 dB)"""
    v, q, on = clarity(y); up = [0.0, 0.0, 0.0]
    if v is None: return y, up
    n = np.clip(CLEAR + more - v, 0, 6)
    if n.max() >= .5: y = fftconvolve(y, firwin2(4097, np.r_[0, 1500, 2650, 4600, 7000, SR / 2] / (SR / 2), 10 ** (np.r_[0, 0, n, n[1] / 3, 0] / 20)), "same"); up[:2] = n; _, q, on = clarity(y)
    if q is not None and SIB + more - q >= .5:
        g = min(SIB + more - q, 7); k = np.convolve(np.convolve(on, np.ones(3), "same") > 0, np.ones(4) / 4, "same"); k = np.interp(np.arange(len(y)) / 240, np.arange(len(k)), k); y = y + fftconvolve(y, firwin2(1025, [0, 3200 / (SR / 2), 4600 / (SR / 2), 1], [0, 0, 1, 1]), "same") * k * (10 ** (g / 20) - 1); up[2] = g
    return y, up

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
def voiced(x, n=640, h=160):
    """10 ms frames of a 16 kHz sound that carry a voice's tone (90 to 450 Hz): a step, a door or paper does not"""
    x = np.pad(x, (n // 2, n)); F = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n); A = np.fft.irfft(np.abs(np.fft.rfft(F, 2 * n, axis=1)) ** 2, axis=1); return A[:, 35:178].max(1) > .55 * A[:, 0]
def spans(on, least):
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if j - i >= least: yield i, j
            i = j
        i += 1

def sure(y, a, b, k):
    """1 inside a-b seconds, faded over k samples outside it"""
    w = np.zeros(len(y)); i, j = max(0, int(a * SR)), min(len(y), int(b * SR)); w[i:j] = 1; n = min(k, i); w[i - n:i] = np.linspace(0, 1, n); n = min(k, len(y) - j); w[j:j + n] = np.linspace(1, 0, n); return w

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
        for q in [q for j in json.load(open(f)) for q in j.get("audio", [])][:1]:
            p = next((p for p in (q, os.path.join(os.path.dirname(f), q)) if os.path.exists(p)), None)
            if p: return p

def the_take(c, P):
    """the take in use: plan.json (a plan with "clips" and "locations" holds the id twice, the take only once), else the team's record (progress.py clip <id> best t<k>)"""
    take = next((q["take"] for q in (P.get("clips") or []) + [q for l in P.get("locations", []) for q in l.get("clips", [])] if q.get("id") == c and q.get("take")), None)
    try: k = None if take else json.load(open("progress.json")).get("clips", {}).get(c, {}).get("best")
    except Exception: k = None
    return take or next((f for f in (f"raw/{c}_{k}_smooth.mp4", f"raw/{c}_{k}.mp4") if k and os.path.exists(f)), None)

def one(c, M, raw=None, guide=None, out=None, mute=(), rawat=(), finish=False, bright=None, kept=()):
    P = json.load(open("plan.json")) if os.path.exists("plan.json") else {}
    raw = raw or next((f for f in (f"tmp/iso/{c}_src.wav", the_take(c, P)) if f and os.path.exists(f)), None) or sys.exit(f"no raw sound for {c}: name the raw clip")      # the sound that was finished last, else the take
    if not os.path.exists(raw): sys.exit(f"{raw} is not there")
    guide = guide or next((f for f in (f"tmp/dlg/{c}_audio1.wav", f"scenes/{c}.mp3", f"tmp/dlg/{c}_audio.wav") if os.path.exists(f)), None) or job_guide(c); out = out or f"tmp/voice_new/{c}.wav"; os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    os.makedirs("tmp/iso", exist_ok=True); src, tmp = f"tmp/iso/{c}_src.wav", f"tmp/iso/{c}_src.new.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", tmp], check=True); sig = hashlib.sha1(open(tmp, "rb").read()).hexdigest()
    mf = f"tmp/iso/{c}_mutes.json"; had = json.load(open(mf)) if os.path.exists(mf) else {}; same = had.get("sig") == sig; rf = f"tmp/iso/{c}_restored.wav"; x = load(raw); d = np.zeros(len(BANDS))
    if same and had.get("restored") and os.path.exists(rf): y = sf.read(rf)[0].astype(np.float64)
    else: y = restore(load(raw, 16000, "highpass=f=50"), M() if callable(M) else M); sf.write(rf, y.astype(np.float32), SR, subtype="FLOAT")
    if guide: G = load(guide); v, q, _ = clarity(G); y, d = match(y, G, dark=v is not None and (v[1] < CLEAR[1] - 2 or q is not None and q < SIB - 2)); print(f"{c}: tone to the guide, dB:", " ".join(f"{b}:{e:+.0f}" for b, e in zip(BANDS, d) if abs(e) >= 1.5) or "within 1.5 dB")
    else: print(f"WARN {c}: no guide found, the tone is not matched to the cast voice")
    bright = had.get("bright", 0.0) if bright is None and same else bright or 0.0; y, up = clear(y, bright)
    if max(up) >= .5: print(f"{c}: darker than the limit, lifted: vowels {up[0]:.0f} dB at 2-3.5 kHz and {up[1]:.0f} dB at 3.5-6, s and sh {up[2]:.0f} dB")
    # what was muted on this very sound stays muted: by an earlier run (its list) and by the isolation step (its two files)
    mute = [list(q) for q in mute] or (had.get("mute", []) if same else [])
    iso, vo, st = next(iter(glob.glob(f"tmp/iso/{c}_iso.*")), None), f"tmp/iso/{c}_voice.wav", f"tmp/iso/{c}_src.txt"
    if iso and os.path.exists(vo) and os.path.exists(st) and open(st).read() == sig and not same:      # dBFS: voice_iso.py leaves -90 dBFS of noise where it mutes
        ei, q = env(load(iso, 16000)), load(vo, 16000); ev = 10 * np.log10(np.convolve(q ** 2, np.ones(160) / 160, "same")[80::160] + 1e-12); n = min(len(ei), len(ev)); mute += [[i / 100, j / 100] for i, j in spans((ev[:n] < -84) & (ei[:n] > -45), 6)]
    for a, b in mute: y = y * (1 - sure(y, a, b, 960)); print(f"muted: {a:.2f}-{b:.2f} s")
    wf = f"tmp/words/{c}.json"; w = json.load(open(wf)) if os.path.exists(wf) and not finish else said(y); y, rd = ride(gaps(y), w)
    for a, b in rawat:
        k = sure(y, a, b, 1440); z = np.pad(x, (0, max(0, len(y) - len(x))))[:len(y)]; i, j = int(max(0, a - .6) * SR), int((b + .6) * SR); r = lambda q: np.sqrt((q[i:j] ** 2).mean()) + 1e-9; y = y * (1 - k) + z * (r(y) / r(z)) * k; print(f"the raw sound kept: {a:.2f}-{b:.2f} s")
    sp = list(P.get("voice_keep", {}).get(c, [])) + list(kept); y = keep(y, raw, sp) if sp else y; pk = level(y, out)
    A, B = env(load(raw, 16000)), env(load(out, 16000)); n = min(len(A), len(B)); sv = f"tmp/stems/htdemucs/{c}_src/vocals.wav"; V = env(load(sv, 16000))[:n] if os.path.exists(sv) else np.where(voiced(load(raw, 16000, "highpass=f=90"))[:n], A[:n], -99); gone = np.zeros(n + 1, bool)
    for a, b in mute: gone[int(a * 100):int(b * 100) + 1] = True
    for i, j in spans((V > -24) & (B[:len(V)] < V - 12) & ~gone[:len(V)], 8): print(f"LOST {c} {i / 100:.2f}-{j / 100:.2f} s: a sound of the person at {V[i:j].max():.0f} dB is {B[i:j].max():.0f} dB in the restored voice: listen there" + ("" if os.path.exists(sv) else " (against the raw sound with its room: a squeak or a ringing object is no loss)"))
    # the other way round: the model can turn the room of a silent stretch into a loud hiss or whisper (C20_DUBAI_DE I1WN, 2026-12-28: 2.4 s at speech level after a 1.2 s line)
    inv = []
    for i, j in spans((B[:n] > -18) & (A[:n] < B[:n] - 14) & ~gone[:n], 15):          # pulses of one stretch are named together (gaps under 0.8 s)
        if inv and i - inv[-1][1] < 80: inv[-1][1] = j
        else: inv.append([i, j])
    for i, j in inv: print(f"INVENTED {c} {i / 100:.2f}-{j / 100:.2f} s: the restored voice is at {B[i:j].max():.0f} dB (0 = its loudest words) where the raw sound is at {A[i:j].max():.0f} dB: a hiss or a whisper that is not in the clip; listen there, then --mute {max(0, i / 100 - .1):.2f}-{j / 100 + .1:.2f} (clear of the words beside it)")
    k = [float(np.dot(np.clip(A[20:n - 20], -40, 0) + 40, np.clip(np.roll(B[:n], -q)[20:n - 20], -40, 0) + 40)) for q in range(-8, 9)]; q = int(np.argmax(k)) - 8
    if abs(q) > 1: print(f"LAG {c} {q * 10:+d} ms against the raw sound: check the lips")
    json.dump({"sig": sig, "mute": mute, "bright": bright, "restored": True}, open(mf, "w"))
    if finish:
        os.replace(tmp, src); shutil.copy(out, vo + ".new.wav"); subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-c:a", "pcm_s16le", vo], check=True); os.remove(vo + ".new.wav")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", f"raw/{c}_clean.mp4"], check=True)
    else: os.remove(tmp)
    print(f"{out}: {len(y) / SR:.1f} s, phrases moved by {min([q[2] for q in rd], default=0):+.1f} to {max([q[2] for q in rd], default=0):+.1f} dB, loudest peak {pk:+.1f} dB before the limiter", flush=True)

def said(y):
    """the word times in the restored voice, so a laugh or a sob keeps its level (None when no recogniser is there: every phrase is levelled)"""
    try: from faster_whisper import WhisperModel; from scipy.signal import resample_poly
    except ImportError: return None
    s, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(resample_poly(y, 1, 3).astype(np.float32), word_timestamps=True, condition_on_previous_text=False); return [[w.start, w.end, w.word] for q in s for w in (q.words or [])] or None

if __name__ == "__main__":
    a, opt, k = [], {}, None
    for q in sys.argv[1:]:
        if q.startswith("--"): k = q; opt[k] = []
        elif k in ("--guide", "--out", "--clips", "--bright") and not opt[k] or k in ("--mute", "--raw") and re.fullmatch(r"[0-9.]+-[0-9.]+", q) or k == "--keep" and re.match(r"[0-9.]+-[0-9.]+(@|,|$)", q): opt[k].append(q)
        else: a.append(q); k = None
    if "--fetch" in opt: fetch(); print(f"model in {HOME}"); sys.exit()
    sec = lambda n: [tuple(map(float, q.split("-"))) for q in opt.get(n, [])]; file = a[1] if len(a) == 2 and os.path.splitext(a[1])[1] else None; ids = opt["--clips"][0].split(",") if opt.get("--clips") else a[:1] if file else a
    if not ids: sys.exit(__doc__)
    got = []; M = lambda: got[0] if got else got.append(model()) or got[0]                          # loaded only when a clip needs it
    for c in ids: one(c, M, file, (opt.get("--guide") or [None])[0], (opt.get("--out") or [None])[0], sec("--mute"), sec("--raw"), "--finish" in opt, float(opt["--bright"][0]) if opt.get("--bright") else None, [v for q in opt.get("--keep", []) for v in q.split(",") if v])
