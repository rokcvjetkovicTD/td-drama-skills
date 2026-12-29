#!/usr/bin/env python3
"""clear_voice.py: a voice HappyWan made muffled, as clear as its partner's, from the clip's own sound (no new take, free).
    python3 clear_voice.py <clip> [<spec.json>]                       (from the ad folder, after finish_wan.sh; about 40 s for 20 s of sound)
Use it only when the editor asks for the fix (R45) or a guide take was dark (voice_tone.py). In: tmp/iso/<clip>_voice.wav, the clip's own isolated voice.
Out: tmp/<clip>_clear.wav and clips/<clip>.mp4 with that voice; the clip before it is kept as tmp/<clip>_before_clear.mp4. A second finish_wan.sh of the clip
brings the muffled voice back: run this after it. Then cut the scene again and check it with voice_tone.py, lone_sounds.py and Whisper.
What it does: 1 an equaliser: the box at 300 to 420 Hz and the honk at 1.6 to 2 kHz down, 3 to 8 kHz up; 2 a shelf per phrase from 2.5 kHz up (dB, moving only in
the pauses), because the model darkens some phrases more than others; 3 the band over 5.6 kHz written new by the open model MossFormer2_SR_48K (speech
super-resolution, fetched once from PyPI and Hugging Face into ~/.cache/td_speech_sr, 440 MB) from the voice under 8 kHz: an equaliser alone lifts only the
codec hiss there; 4 her own voice under the crossover, the new band above it; 5 the hiss of the pauses down; 6 close_mic.py like every other voice.
spec.json (all optional, tmp/<clip>_clear.json is read by itself): {"eq": {"Hz": dB}, "phrases": [[from, to, dB], ...], "top": {"Hz": dB on the new band},
"cross": 5600}. Without phrases: 0 dB everywhere. Breaths and laughs get -4 to -6, or they turn airy.
Made on C20_GIFTTAG_EN L05f (2026-12-24, editor: Olivia muffled against Sarah): consonants 9 to 13 dB louder above 6 kHz, pitch and timing unchanged."""
import sys, os, json, glob, shutil, subprocess, types, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, firwin2, fftconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.expanduser("~/.cache/td_speech_sr")
EQ = {"100": 0, "200": 0, "315": -3, "420": -2.5, "600": 0, "1200": 0, "1600": -5.5, "2000": -3.5, "2500": 0.5, "3150": 5, "4000": 5.5, "5000": 7.5, "6300": 12, "8000": 11, "10000": 8, "24000": 0}
TOP = {"100": 0, "7000": 0, "8000": -1.5, "10000": -4, "12500": -8, "16000": -10, "24000": -12}
def model():
    """the two nets of MossFormer2_SR_48K from the clearvoice package, without its other needs"""
    import torch, librosa
    os.makedirs(K, exist_ok=True); pip = [sys.executable, "-m", "pip", "-q", "--disable-pip-version-check"]
    if not os.path.isdir(f"{K}/src/clearvoice"):
        subprocess.run(pip + ["download", "--no-deps", "-d", K, "clearvoice==0.1.2"], check=True); subprocess.run([sys.executable, "-m", "zipfile", "-e", glob.glob(f"{K}/clearvoice-*.whl")[0], f"{K}/src"], check=True)
    if not os.path.isdir(f"{K}/py/rotary_embedding_torch"): subprocess.run(pip + ["install", "--no-deps", "--target", f"{K}/py", "einops==0.8.0", "rotary_embedding_torch==0.8.3"], check=True)
    for f in ("last_best_checkpoint_m.pt", "last_best_checkpoint_g.pt"):
        if not os.path.exists(f"{K}/{f}"):
            from huggingface_hub import hf_hub_download; hf_hub_download("alibabasglab/MossFormer2_SR_48K", f, local_dir=K, revision="39eb1f25ea84f5e0315ade9ac0070fff216fc690")  # fixed commit, never main
    sys.path.insert(0, f"{K}/py"); ta, tt, ti, cv = (types.ModuleType(n) for n in ("torchaudio", "torchaudio.transforms", "torchinfo", "clearvoice"))
    tt.Spectrogram = tt.Resample = object; ti.summary = None; ta.transforms = tt; cv.__path__ = [f"{K}/src/clearvoice"]; sys.modules.update({"torchaudio": ta, "torchaudio.transforms": tt, "torchinfo": ti, "clearvoice": cv})
    import warnings; warnings.filterwarnings("ignore")
    from clearvoice.models.mossformer2_sr.generator import Mossformer, Generator
    from clearvoice.models.mossformer2_sr.env import AttrDict
    def fit(m, f, key): m.load_state_dict({(a[7:] if a.startswith("module.") else a): v for a, v in torch.load(f"{K}/{f}", map_location="cpu", weights_only=True)[key].items()}); return m.eval()
    M = fit(Mossformer(), "last_best_checkpoint_m.pt", "mossformer"); G = fit(Generator(AttrDict(json.load(open(f"{K}/src/clearvoice/config/inference/MossFormer2_SR_48K.json")))), "last_best_checkpoint_g.pt", "generator")
    B = torch.from_numpy(librosa.filters.mel(sr=SR, n_fft=1024, n_mels=80, fmin=0, fmax=8000)).float(); win = torch.hann_window(1024)
    def run(x, n=8 * SR, o=SR // 2):
        out, w, i = np.zeros(len(x) + n), np.zeros(len(x) + n), 0
        while True:
            s = x[i:i + n]; k = len(s); y = torch.from_numpy(np.pad(s, (0, (-k) % 256 + 2048)).astype(np.float32)); y = torch.nn.functional.pad(y[None, None], (384, 384), mode="reflect")[0]
            with torch.no_grad(): p = torch.sqrt(torch.stft(y, 1024, 256, 1024, window=win, center=False, return_complex=True).abs() ** 2 + 1e-9); y = G(M(torch.log(torch.clamp(B @ p, min=1e-5)))).squeeze().numpy()[:k]
            f = np.ones(k); a = min(o, k)
            if i: f[:a] = np.linspace(0, 1, a)
            if i + n < len(x): f[-a:] = np.linspace(1, 0, a)
            out[i:i + k] += y * f; w[i:i + k] += f; i += n - o
            if i + o >= len(x): return (out / np.maximum(w, 1e-6))[:len(x)]
    return run
def fir(x, pts, n=4095):
    pts = {float(a): b for a, b in pts.items()}; f = np.array(sorted(pts)); q = np.geomspace(40, SR / 2, 400); G = np.interp(np.log2(q), np.log2(f), [pts[a] for a in f])
    return fftconvolve(x, firwin2(n, np.r_[0, q[:-1], SR / 2], 10 ** (np.r_[G[0], G[:-1], G[-1]] / 20), fs=SR))[(n - 1) // 2:][:len(x)]
bp = lambda x, lo, hi: sosfiltfilt(butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
env = lambda q, h=48: np.sqrt((q[:len(q) // h * h].reshape(-1, h) ** 2).mean(1))
def clear(x, spec):
    N = len(x); e = fir(x, spec.get("eq") or EQ); P = sorted(spec.get("phrases") or [[0, N / SR, 0]]); t, g = [0], [P[0][2]]
    for a, b, v in P: t += [a, b]; g += [v, v]
    hi = fir(e, {40: -90, 1500: -90, 1900: -9, 2500: -3, 3300: 0, 24000: 0}); e = (e - hi) + hi * 10 ** (np.interp(np.arange(N) / SR, t + [N / SR], g + [P[-1][2]]) / 20); e = e / np.abs(e).max() * .7
    m = model()(e); X = spec.get("cross", 5600); A, B = env(bp(e, 2500, 5000)), env(bp(m, 2500, 5000)); A, B = A - A.mean(), B - B.mean(); k = max(range(-40, 41), key=lambda i: (A[40:-40] * np.roll(B, i)[40:-40]).sum()); m = np.roll(m, k * 48)
    if abs(k) > 5: print(f"WARN the model's band sits {-k} ms off the voice: look before using it")
    sp = env(e) > env(e).max() * 10 ** (-30 / 20); G = 10 * np.log10((env(bp(e, X * .65, X))[sp] ** 2).mean() / (env(bp(m, X * .65, X))[sp] ** 2).mean()); m = fir(m * 10 ** (G / 20), spec.get("top") or TOP)
    y = sosfiltfilt(butter(4, X, "low", fs=SR, output="sos"), e) + sosfiltfilt(butter(4, X, "high", fs=SR, output="sos"), m); up = sosfiltfilt(butter(4, 3000, "high", fs=SR, output="sos"), y); H = 240; n = N // H
    d = lambda q: 10 * np.log10((q[:n * H].reshape(n, H) ** 2).mean(1) + 1e-12); vl, hl = d(bp(y, 200, 3000)), d(up); V = np.percentile(vl, 95); q = vl < V - 45; F = np.percentile(hl[q], 60) if q.sum() > 20 else -90
    on = maximum_filter1d(((vl > V - 38) | (hl > F + 9)).astype(float), 9); return (y - up) + up * 10 ** (np.interp(np.arange(N), np.arange(n) * H + H / 2, uniform_filter1d(np.where(on > 0, 0., -14.), 5)) / 20)
if __name__ == "__main__":
    c = sys.argv[1]; f = sys.argv[2] if len(sys.argv) > 2 else f"tmp/{c}_clear.json"; spec = json.load(open(f)) if os.path.exists(f) else {}
    x = sf.read(f"tmp/iso/{c}_voice.wav")[0]; x = x if x.ndim == 1 else x.mean(1); y = clear(x, spec); sf.write(f"tmp/{c}_clear_pre.wav", (y / np.abs(y).max() * .7).astype(np.float32), SR, subtype="FLOAT")
    subprocess.run([sys.executable, f"{HERE}/close_mic.py", f"tmp/{c}_clear_pre.wav", f"tmp/{c}_clear.wav"], check=True, capture_output=True)
    if not os.path.exists(f"tmp/{c}_before_clear.mp4"): shutil.copy(f"clips/{c}.mp4", f"tmp/{c}_before_clear.mp4")
    L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"clips/{c}.mp4"], capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"tmp/{c}_before_clear.mp4", "-i", f"tmp/{c}_clear.wav", "-filter_complex", f"[1:a]atrim=0:{L},afade=t=out:st={L - .3:.2f}:d=0.3[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(L), f"tmp/_{c}_clear.mp4"], check=True)
    os.replace(f"tmp/_{c}_clear.mp4", f"clips/{c}.mp4"); print(f"clips/{c}.mp4: clear voice (spec {f if spec else 'defaults'}); before it: tmp/{c}_before_clear.mp4")
