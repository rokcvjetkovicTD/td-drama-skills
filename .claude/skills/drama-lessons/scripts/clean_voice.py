#!/usr/bin/env python3
"""The clean voice chain (plan.json "voice_chain": "clean"): the clip's own voice without the video model's hiss, with the tone of its studio
take, levelled like dialogue in a film and otherwise left alone. Free, on this machine, about 10 s for a clip of 8 s.

    python3 clean_voice.py <clip> [<clip> ...]                       (from the ad folder, after voice_iso.py; finish_wan.sh runs it)
    python3 clean_voice.py --wav <clip>                              only tmp/<clip>_close.wav (finish_wan.sh)
    python3 clean_voice.py --file <isolated.wav> <guide.wav> <out.wav>

In: tmp/iso/<clip>_voice.wav (the ElevenLabs isolation) and the clip's guide audio (scenes/<clip>.mp3, else the first "audio" of its job
file), whose tone it takes. Out: tmp/<clip>_close.wav and clips/<clip>.mp4 with that voice; the clip before it stays as clips/voice_v1/<clip>.mp4.
Steps: 1 noise model MossFormer2_SE_48K (Alibaba ClearVoice, Apache-2.0; same phase, lag 0 ms; fetched once into ~/.cache/td_speech_se,
about 250 MB) takes the hiss the isolation left between and under the words; 2 one equaliser per clip to the third octaves of its own studio
take (at most 5 dB); 3 phrases brought together by 55 percent, laughs and gasps never lifted; 4 an inhale louder than 20 dB under the speech turned
down by at most 6 dB, never cut out (a gasp or a laugh as loud as the words is acting and stays); 5 compression 1.8:1, one gain to -16 LUFS, limiter -1.5 dB. No dereverberation, no gate, no moving loudness.
Prints per clip what it did and WARN when a voice is still not clean, when its timing or pitch moved, or when there is no guide audio.
Why (C20_NEIGHBOUR_EN L04, editor 2026-12-24: "not clean, static, as if badly recorded"): the isolation had left the hiss 27 to 35 dB under the speech
in 5 of 12 clips and close_mic.py (3:1 compression) lifted it. Not Resemble Enhance: it scored as high, but took out breaths and a laugh and moved the pitch by 5 to 23 cents."""
import glob, json, os, shutil, subprocess, sys, types, warnings
import numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, firwin2, lfilter, sosfiltfilt
warnings.filterwarnings("ignore"); SR = 48000; K = os.path.expanduser("~/.cache/td_speech_se")
C = np.array([80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500])

def pcm(f, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)

# 1 the noise model
def model():
    import torch
    torch.set_num_threads(int(os.environ.get("T", "2"))); os.makedirs(K, exist_ok=True); pip = [sys.executable, "-m", "pip", "-q", "--disable-pip-version-check"]
    if not os.path.isdir(f"{K}/src/clearvoice"):
        subprocess.run(pip + ["download", "--no-deps", "-d", K, "clearvoice==0.1.2"], check=True); subprocess.run([sys.executable, "-m", "zipfile", "-e", glob.glob(f"{K}/clearvoice-*.whl")[0], f"{K}/src"], check=True)
    if not os.path.isdir(f"{K}/py/rotary_embedding_torch"): subprocess.run(pip + ["install", "--no-deps", "--target", f"{K}/py", "einops==0.8.0", "rotary_embedding_torch==0.8.3"], check=True)
    if not os.path.exists(f"{K}/last_best_checkpoint.pt"):
        from huggingface_hub import hf_hub_download; hf_hub_download("alibabasglab/MossFormer2_SE_48K", "last_best_checkpoint.pt", local_dir=K, revision="eff8c97925c8bec812af707814b3e5d777fd4503")  # fixed commit, never main
    sys.path.insert(0, f"{K}/py"); ti, cv = types.ModuleType("torchinfo"), types.ModuleType("clearvoice"); ti.summary = None; cv.__path__ = [f"{K}/src/clearvoice"]; sys.modules.update({"torchinfo": ti, "clearvoice": cv})
    try: import torchaudio  # noqa: F401
    except ImportError:                                                                          # only its kaldi fbank is used (plain Python): the version of this torch, else the newest there is
        for v in ("torchaudio==" + torch.__version__.split("+")[0], "torchaudio"):
            if subprocess.run(pip + ["install", "--no-deps", "--target", f"{K}/py", v], capture_output=True).returncode == 0: break
        import importlib; importlib.invalidate_caches(); import torchaudio  # noqa: F401
    from clearvoice.models.mossformer2_se.mossformer2_se_wrapper import MossFormer2_SE_48K
    m = MossFormer2_SE_48K(types.SimpleNamespace()); m = getattr(m, "model", m); s = torch.load(f"{K}/last_best_checkpoint.pt", map_location="cpu", weights_only=True); s = s.get("model", s); have, fit = m.state_dict(), {}
    for k in have:
        for c in (k, "module." + k, "mossformer." + k, "model." + k, k.replace("module.", "")):
            if c in s and s[c].shape == have[k].shape: fit[k] = s[c]; break
    if len(fit) != len(have): raise SystemExit(f"FAIL: {len(have) - len(fit)} of {len(have)} weights of the noise model do not fit: fetch it again (delete {K})")
    m.load_state_dict(fit); return m.eval()

def denoise(m, x):
    """x mono 48 kHz; a mask on its own spectrum, so phase and timing stay"""
    import torch, torchaudio
    g = np.abs(x).max() + 1e-9; n0 = len(x); x = torch.from_numpy(np.pad(x / g * .5, (0, 4800)) * 32768.0).float(); W, H = 1920, 384; w = torch.hamming_window(W, periodic=False)
    with torch.no_grad():
        f = torchaudio.compliance.kaldi.fbank(x[None], dither=0.0, frame_length=40.0, frame_shift=8.0, num_mel_bins=60, sample_frequency=SR, window_type="hamming")
        d = torchaudio.functional.compute_deltas(f.T); M = m(torch.cat([f, d.T, torchaudio.functional.compute_deltas(d).T], 1)[None])[-1].permute(2, 1, 0)
        S = torch.view_as_real(torch.stft(x, W, H, W, window=w, center=False, return_complex=True)); n = min(S.shape[1], M.shape[1])
        F = torch.fft.irfft(torch.view_as_complex((S[:, :n] * M[:, :n]).contiguous()), W, dim=0) * w[:, None]; o = torch.zeros((n - 1) * H + W); q = torch.zeros((n - 1) * H + W)
        for i in range(n): o[i * H:i * H + W] += F[:, i]; q[i * H:i * H + W] += w ** 2
        y = (o / q.clamp(min=1e-3)).numpy().astype(np.float64) / 32768.0
    return np.pad(y, (0, max(0, n0 - len(y))))[:n0] * g / .5

# 2 the tone of the studio take
def tone(x):
    """third-octave level of the speech frames against 250 to 1000 Hz"""
    n = 4096; E = np.array([(x[i:i + n] ** 2).mean() for i in range(0, len(x) - n, n // 2)]); k = np.where(10 * np.log10(E + 1e-12) > 10 * np.log10(np.percentile(E, 95) + 1e-12) - 22)[0] * (n // 2)
    F = np.mean([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 for i in k], 0); f = np.fft.rfftfreq(n, 1 / SR)
    b = np.array([10 * np.log10(np.interp(np.geomspace(c / 2 ** (1 / 6), c * 2 ** (1 / 6), 9), f, F).mean() * c + 1e-15) for c in C]); return b - b[(C >= 250) & (C <= 1000)].mean()
def match(x, g, top=5.0, low=3.0):
    d = gaussian_filter1d(tone(g) - tone(x), 1.2, mode="nearest"); d = np.clip(d, np.where(C < 250, -low, -top), np.where(C < 250, low, np.where(C > 9000, 3.0, top))); q = np.geomspace(40, SR / 2, 300); G = np.interp(np.log2(q), np.log2(C), d); n = 4095
    return fftconvolve(x, firwin2(n, np.r_[0, q[:-1], SR / 2], 10 ** (np.r_[G[0], G[:-1], G[-1]] / 20), fs=SR))[(n - 1) // 2:][:len(x)], d

# 3 and 4 the levels
def kw(x):
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x))
def islands(on, gap):
    I = []
    for i in np.where(on)[0]:
        if I and i - I[-1][1] <= gap: I[-1][1] = i
        else: I.append([i, i])
    return I
def level(x, keep=.45, cap=5):
    k = kw(x); H = 480; e = 10 * np.log10(uniform_filter1d(k ** 2, 1200)[::H] + 1e-12); P = [(a * H, (b + 1) * H) for a, b in islands(e > np.percentile(e, 97) - 26, 27) if b - a >= 8]
    L = np.array([10 * np.log10(np.sort(k[a:b] ** 2)[int((b - a) * .3):].mean() + 1e-12) for a, b in P]); d = np.array([(b - a) / SR for a, b in P]); T = np.average(L, weights=d); g = np.clip((T - L) * (1 - keep), -cap, cap)
    g = np.where((d < .7) & (g > 0), np.minimum(g, 1.0), g); X, Y = [0], [g[0]]                      # a laugh, a gasp or a single breath is never lifted to the level of a line
    for (a, b), v in zip(P, g): X += [max(a - 2400, X[-1] + 1), b + 2400]; Y += [v, v]
    return x * 10 ** (np.interp(np.arange(len(x)), X, Y) / 20), [(round(float(a / SR), 2), round(float(v), 1)) for (a, _), v in zip(P, g)]
def breaths(x, under=20):
    import parselmouth
    H = 480; e = 10 * np.log10(uniform_filter1d(kw(x) ** 2, 960)[::H] + 1e-12); sp = np.percentile(e[e > np.percentile(e, 97) - 20], 60); I = islands(e > sp - 36, 3); g = np.zeros(len(e)); out = []
    p = parselmouth.Sound(x[::3], SR / 3).to_pitch_ac(time_step=.01, pitch_floor=65, pitch_ceiling=450, voicing_threshold=.5); v = np.interp(np.arange(len(e)) / 100, p.xs(), (p.selected_array["frequency"] > 0).astype(float)) > .5
    for j, (a, b) in enumerate(I[:-1]):                                                           # 0.08 to 0.6 s without a voice, after 0.25 s of quiet, its line within 0.6 s
        if 8 <= b - a + 1 <= 60 and a - (I[j - 1][1] if j else -99) >= 25 and I[j + 1][0] - b <= 60 and v[a:b + 1].mean() < .2:
            l = np.percentile(e[a:b + 1], 80) - sp; c = max(-6.0, min(0, -under - l))
            if l < -8 and c < -.5: g[max(0, a - 3):b + 4] = c; out.append((round(float(a / 100), 2), round(float(c), 1)))    # within 8 dB of the speech it is a gasp, a laugh or an effort: acting, it stays
    return x * 10 ** (np.interp(np.arange(len(x)), np.arange(len(e)) * H, uniform_filter1d(g, 5)) / 20), out
def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr; return float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])

def hiss(x):
    """dB of the pauses (median over 10 ms) against the speech"""
    e = 10 * np.log10((x[:len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(1) + 1e-12); sp = np.percentile(e[e > np.percentile(e, 97) - 20], 60); on = uniform_filter1d((e > sp - 24).astype(float), 41) > 0; q = ~on
    return float(np.median(e[q]) - sp) if q.sum() >= 15 else None
def same(x, y):
    """(lag in ms, pitch moved in cents) of the clean voice against the isolated one"""
    import parselmouth
    env = lambda z: np.maximum(l := 20 * np.log10(uniform_filter1d(np.abs(z), 720)[::48] + 1e-6), l.max() - 35); a, b = env(x), env(y); k = max(range(-60, 61), key=lambda i: np.corrcoef(a[60:-60], np.roll(b, -i)[60:-60])[0, 1])
    f = lambda z: parselmouth.Sound(z[::3], SR / 3).to_pitch_ac(time_step=.01, pitch_floor=65, pitch_ceiling=450).selected_array["frequency"]; p, q = f(x), f(y); n = min(len(p), len(q)); m = (p[:n] > 0) & (q[:n] > 0)
    return k, float(np.median(np.abs(1200 * np.log2(q[:n][m] / p[:n][m])))) if m.any() else 0.0

def clean(m, src, guide, out, target=-16.0):
    x = pcm(src); y = denoise(m, x); y = sosfiltfilt(butter(2, 65, "high", fs=SR, output="sos"), y); d = None
    if guide: y, d = match(y, pcm(guide))
    y, ph = level(y); y, br = breaths(y); t = out + ".t.wav"; sf.write(t, (y / np.abs(y).max() * .6).astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t, "-af", "acompressor=threshold=-20dB:ratio=1.8:attack=12:release=220:knee=6:makeup=1", "-c:a", "pcm_f32le", "-f", "wav", out], check=True)
    sf.write(t, (pcm(out) * 10 ** ((target - lufs(out)) / 20)).astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", t, "-af", "alimiter=limit=0.84:attack=3:release=60:level=false:latency=true", "-ar", str(SR), "-c:a", "pcm_s24le", out], check=True); os.remove(t)
    z = pcm(out); h0, h1 = hiss(x), hiss(z); lag, cents = same(x, z); name = os.path.basename(out); s = lambda h: "no pause to read" if h is None else f"{h:.0f} dB"
    print(f"{name}: hiss in the pauses against the speech {s(h0)} -> {s(h1)}; tone to the take " + (" ".join(f"{c}:{v:+.0f}" for c, v in zip(C[::3], d[::3])) if d is not None else "not matched") + f"; phrases {ph}" + (f"; inhales turned down {br}" if br else ""))
    if h1 is not None and h1 > -50: print(f"WARN {name}: {h1:.0f} dB of hiss or room between the words (clean is under -50): look at the pauses before anyone hears it")
    if abs(lag) > 5 or cents > 15: print(f"WARN {name}: the voice moved by {lag} ms and {cents:.0f} cents against the isolated one: do not use it")
    if d is None: print(f"WARN {name}: no guide audio found: the tone stays the video model's own")

def guide_of(c):
    for f in (f"scenes/{c}.mp3", f"scenes/{c}.wav"):
        if os.path.exists(f): return f
    for f in sorted(glob.glob(f"comfy-*/jobs_{c}.json")) + sorted(glob.glob(f"jobs_{c}.json")):
        a = [q for j in json.load(open(f)) for q in j.get("audio", [])]
        if a and os.path.exists(a[0]): return a[0]
    return None

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); raise SystemExit(1)
    m = model()
    if a[0] == "--file": clean(m, a[1], a[2], a[3]); return
    if a[0] == "--wav":                       # finish_wan.sh: only the voice file, the picture is joined there
        for c in a[1:]: clean(m, f"tmp/iso/{c}_voice.wav", guide_of(c), f"tmp/{c}_close.wav")
        return
    os.makedirs("clips/voice_v1", exist_ok=True)
    for c in a:
        clean(m, f"tmp/iso/{c}_voice.wav", guide_of(c), f"tmp/{c}_close.wav"); k = f"clips/voice_v1/{c}.mp4"
        if not os.path.exists(k): shutil.copy(f"clips/{c}.mp4", k)
        L = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", k], capture_output=True, text=True).stdout.strip().strip(","))
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", k, "-i", f"tmp/{c}_close.wav", "-filter_complex", f"[1:a]apad,atrim=0:{L},afade=t=out:st={L - .3:.3f}:d=0.3,aformat=channel_layouts=stereo[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"clips/{c}.mp4"], check=True)
if __name__ == "__main__":
    main()
