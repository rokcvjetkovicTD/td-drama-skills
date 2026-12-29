#!/usr/bin/env python3
"""How good the voice of a clip sounds, stage by stage, so a bad voice is found before the editor hears it.

    python3 voice_score.py <clip_id> [<clip_id> ...] [--stages guide,raw,finished]        guide > Wan raw > isolated > finished > restored
        (what exists), from the ad folder; finish_wan.sh runs it on every clip
    python3 voice_score.py --files [<name>=]<file>[@<from>-<to>] ...      any files (a cut's voice track, a reference drama)

PQ    production quality 1 to 10, facebook/audiobox-aesthetics (CC-BY 4.0): recording quality as listeners rate it
P808  overall speech quality 1 to 5, DNSMOS (Microsoft, MIT)
CPPS  how clear the voice's own tone stands over its noise, dB: a rough, coded or squeezed voice is lower
All of them hear up to 8 kHz, on the spoken stretches only and at one loudness (PQ moves by 0.5 for 14 dB of level: never compare
files of different loudness without this step). Reference points, C20_GIFTTAG_EN 2026-12-24: ElevenLabs takes 7.4, HappyWan raw 6.4
(quiet kitchen talk) to 6.9, the voices the editor called bad 5.8 to 6.4, the restored voices the editor approved 7.3 to 8.1. WARN under 7.0, and when a step of ours lowered the voice.
A meter cannot approve a voice (R45): it finds the clip to listen to. First run: 416 MB from huggingface.co into ~/.cache/td_voice."""
import glob, json, os, subprocess, sys, types, warnings
import numpy as np
warnings.filterwarnings("ignore"); HOME = os.path.expanduser("~/.cache/td_voice"); HF = "https://huggingface.co"; LOW = 7.0

def fetch(url, p, least):
    if os.path.exists(p) and os.path.getsize(p) >= least: return p
    os.makedirs(os.path.dirname(p), exist_ok=True); subprocess.run(["curl", "-sSL", "-f", "--retry", "5", "--retry-delay", "15", "--retry-all-errors", "-m", "600", "-o", p + ".part", url], check=False)
    if not os.path.exists(p + ".part") or os.path.getsize(p + ".part") < least: sys.exit(f"{url} did not arrive (huggingface.co limits the rate: wait a minute and run again)")
    os.replace(p + ".part", p); return p

# Fetched from one fixed commit, never from main: the repo is public (2026-12-29) and a changed upstream model must not reach a session unseen.
def models():
    import torch, onnxruntime as ort
    from safetensors.torch import load_file
    if not os.path.isdir(f"{HOME}/pkg/audiobox_aesthetics"): subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", f"{HOME}/pkg", "audiobox_aesthetics==0.0.4"], check=True, capture_output=True)
    m = types.ModuleType("audiobox_aesthetics"); m.__path__ = [f"{HOME}/pkg/audiobox_aesthetics"]; sys.modules["audiobox_aesthetics"] = m   # its own __init__ wants torchaudio; the model alone does not
    from audiobox_aesthetics.model.aes import AesMultiOutput
    A = f"{HF}/facebook/audiobox-aesthetics/resolve/9b1dd8e5df9af7216e836a98974fe3b82c56ded6"; cfg = fetch(f"{A}/config.json", f"{HOME}/aes/config.json", 300); w = fetch(f"{A}/model.safetensors", f"{HOME}/aes/model.safetensors", 415000000)
    a = AesMultiOutput(**json.load(open(cfg))); a.load_state_dict(load_file(w), strict=False); a.eval(); torch.set_num_threads(max(1, min(4, os.cpu_count() or 1)))
    return torch, a, ort.InferenceSession(fetch(f"{HF}/OpenVoiceOS-Model-Exports/dnsmos-onnx/resolve/27691a53aa069b27be6ac957013d43b3c442da9d/model_v8.onnx", f"{HOME}/dnsmos/model_v8.onnx", 200000))

def load(f, a=None, b=None):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + ["-i", f] + (["-t", str(b - a)] if a is not None else []) + ["-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def speech(x):
    e = 10 * np.log10(np.convolve(x ** 2, np.ones(400) / 400, "same")[::160] + 1e-12); on = np.convolve(e > np.percentile(e, 97) - 34, np.ones(25), "same") > 0; x = x[np.repeat(on, 160)[:len(x)]]
    return np.clip(x / (np.sqrt((x ** 2).mean()) + 1e-9) * 10 ** (-24 / 20), -1, 1).astype(np.float32)

def pq(x, M):
    torch, a, _ = M; w, k, g = [], [], []
    for i in range(0, len(x), 160000):
        s = x[i:i + 160000]
        if len(s) < 16000 and i: continue
        p = np.zeros(160000, np.float32); p[:len(s)] = s; q = np.zeros(160000, bool); q[:len(s)] = True; w.append(p); k.append(q); g.append(len(s))
    with torch.inference_mode(): o = a({"wav": torch.tensor(np.stack(w))[:, None], "mask": torch.tensor(np.stack(k))[:, None]})["PQ"]
    t = a.target_transform["PQ"]; return float((np.array(o.float()).reshape(-1) * t["std"] + t["mean"]) @ (np.array(g) / sum(g)))

def p808(x, M):
    import librosa
    n = 144160; x = x / (np.abs(x).max() + 1e-9) * .5; r = []
    while len(x) < n: x = np.concatenate([x, x])
    for i in range(0, len(x) - n + 1, 16000):
        m = librosa.feature.melspectrogram(y=x[i:i + n - 160], sr=16000, n_fft=321, hop_length=160, n_mels=120); m = ((librosa.power_to_db(m, ref=np.max) + 40) / 40).T.astype(np.float32)[None, :900]; r.append(M[2].run(None, {M[2].get_inputs()[0].name: m})[0][0][0])
    return float(np.mean(r))

def cpps(x, sr=16000):
    F = np.lib.stride_tricks.sliding_window_view(x.astype(float), 640)[::160] * np.hanning(640); e = 10 * np.log10((F ** 2).mean(1) + 1e-12); F = F[e > np.percentile(e, 95) - 22]; L = 20 * np.log10(np.abs(np.fft.rfft(F, 2048, axis=1)) + 1e-9)
    C = 20 * np.log10(np.abs(np.fft.irfft(L - L.mean(1, keepdims=True), axis=1)) + 1e-9); C = np.apply_along_axis(lambda v: np.convolve(v, np.ones(7) / 7, "same"), 0, C); C = np.apply_along_axis(lambda v: np.convolve(v, np.ones(5) / 5, "same"), 1, C)
    q = np.arange(int(sr / 330), int(sr / 75)); X = np.stack([q, np.ones(len(q))], 1); P = C[:, q]; return float((P.T - X @ np.linalg.lstsq(X, P.T, rcond=None)[0]).max(0).mean())

def score(f, M, a=None, b=None):
    x = speech(load(f, a, b)); return (round(pq(x, M), 2), round(p808(x, M), 2), round(cpps(x), 1), round(len(x) / 16000, 1)) if len(x) > 8000 else None

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if "--fetch" in sys.argv: models(); print(f"models in {HOME}"); sys.exit()
    only = None
    if "--stages" in sys.argv: i = sys.argv.index("--stages"); only = {{"raw": "Wan raw"}.get(q, q) for q in sys.argv[i + 1].split(",")}; del sys.argv[i:i + 2]
    M = models(); first = lambda *f: next((q for p in f for q in sorted(glob.glob(p))), None)
    if sys.argv[1] == "--files":
        for q in sys.argv[2:]:
            n, f = q.split("=", 1) if "=" in q else (os.path.basename(q), q); f, _, w = f.partition("@"); r = score(f, M, *(map(float, w.split("-")) if w else ())); print(n.ljust(28), "PQ %.2f  P808 %.2f  CPPS %.1f  (%.1f s of speech)" % r if r else "no speech")
        sys.exit()
    for c in sys.argv[1:]:
        S = {"guide": first(f"tmp/dlg/{c}_audio1.wav", f"scenes/{c}.mp3"), "Wan raw": first(f"tmp/iso/{c}_src.wav"), "isolated": first(f"tmp/iso/{c}_iso.*"), "finished": first(f"clips/{c}.mp4"), "restored": first(f"tmp/voice_new/{c}.wav")}
        R = {k: r for k, f in S.items() if f and (not only or k in only) and (r := score(f, M))}; print(c.ljust(6), " > ".join(f"{k} {r[0]:.1f}" for k, r in R.items()), "| P808", " > ".join(f"{r[1]:.1f}" for r in R.values()), "| CPPS", " > ".join(f"{r[2]:.1f}" for r in R.values()))
        f = R.get("finished"); b = max((R[k] for k in ("Wan raw", "isolated") if k in R), default=None)
        if f and f[0] < LOW: print(f"WARN voice {c}: PQ {f[0]:.1f} is under {LOW}: listen before the editor does" + (f"; the restored voice (voice_restore.py) reads {R['restored'][0]:.1f}" if "restored" in R else "; the restored voice reads 7.3 to 8.1 (plan.json \"voice_chain\": \"restore\", voice_restore.py, free)" if json.load(open("plan.json")).get("voice_chain", "restore") != "restore" else "; compare it with its guide and its raw sound (a quiet guide, a shout, an effect over the voice)"))
        if f and b and f[0] < b[0] - .15: print(f"WARN voice {c}: our own treatment lowered it from {b[0]:.1f} to {f[0]:.1f}")
