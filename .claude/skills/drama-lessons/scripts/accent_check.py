#!/usr/bin/env python3
"""Does a voice sound British where it must? Run it on every guide take before HappyWan is paid for (HappyWan copies the take's accent, the
voice sample does not correct it) and on the first clip of every speaker.

    python3 accent_check.py <sound or film>[@<from>-<to>[,<from>-<to>...]] ...        a stretch or the whole file, one line each
    python3 accent_check.py --want us <file> ...                                        a US ad (default gb: UK, Ireland)
    python3 accent_check.py --speaker <their long approved lines, file@from-to,...> <file> ...     how often this speaker's own long lines read wrong when cut as short

It prints the share of the American and of the British voices the model hears. WARN accent = the wrong side holds more than half of a stretch
long enough to judge. How long is enough (C20_GIFTTAG_EN, 2026-12-29, pieces cut out of British lines that read American): 6 of 22 at 0.8 s,
2 of 22 at 1.2 s, none of 22 at 2 s, none of 17 at 3 s; one man 14 of 20 at 0.8 s and 8 of 24 at 1.8 s (his short lines say nothing).
So a stretch under 1.2 s is only a hint: read the take, the raw clip and the finished voice of the same line; the same answer in all three is a finding
('And?', 'How many?': 0.97 to 1.00 American in all three, the reviewer heard it).
The new, British takes of these two words read American as well: for a line under 1.2 s use accent_vowel.py, not this meter.
Measure a voice with nothing under it: the raw clip, the finished voice, the voices layer of the cut, never the mix. Music 20 dB under the words turned a line from
British 1.00 to American 0.66, and a line beside it that the reviewer had heard as British to 0.98 (C20_GIFTTAG_EN, 2026-12-30); rooms and birds at 35 dB under did nothing.
Model: CommonAccent XLSR (MIT), English only, 1.26 GB from huggingface.co on the first run into ~/.cache/td_voice/accent, one fixed commit, weights only
(no code of that repository is run). 1 to 8 s a stretch by its length: a film of 9 minutes (92 stretches) takes 6 minutes in two
background processes. A meter does not replace an ear: name the stretches to the editor."""
import os, subprocess, sys, warnings
import numpy as np
warnings.filterwarnings("ignore"); HOME = os.path.expanduser("~/.cache/td_voice/accent"); SR = 16000
URL = "https://huggingface.co/Jzuluaga/accent-id-commonaccent_xlsr-en-english/resolve/cc5dc6a56db647149d9e52856d6e55114c1045a8"     # a fixed commit, never main
FILES = {"wav2vec2.ckpt": 1261923125, "model.ckpt": 66411}; US, GB = (0, 4), (1, 6, 8, 10)          # us, canada | england, scotland, ireland, wales


def fetch():
    os.makedirs(HOME, exist_ok=True)
    for n, size in FILES.items():
        p = f"{HOME}/{n}"
        if os.path.exists(p) and os.path.getsize(p) == size: continue
        subprocess.run(["curl", "-sSL", "-f", "--retry", "5", "--retry-delay", "15", "--retry-all-errors", "-m", "900", "-o", p + ".part", f"{URL}/{n}"], check=False)
        if not os.path.exists(p + ".part") or os.path.getsize(p + ".part") != size: sys.exit(f"{n} did not arrive whole (huggingface.co limits the rate: wait a minute and run again)")
        os.replace(p + ".part", p)


def model():
    import torch
    pkg = os.path.expanduser("~/.cache/td_voice/pkg"); sys.path.append(pkg)
    try: import transformers
    except ImportError:                       # a cloud session without it: into the tools' own folder, as voice_restore.py does, nothing of the system changes
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--target", pkg, "transformers==5.27.1", "tokenizers>=0.23.1,<0.24.0", "safetensors", "regex"], check=True, capture_output=True); import importlib; importlib.invalidate_caches()
    from transformers import Wav2Vec2Config, Wav2Vec2Model
    fetch(); torch.set_num_threads(int(os.environ.get("TD_THREADS", 0)) or 4)
    m = Wav2Vec2Model(Wav2Vec2Config(hidden_size=1024, num_hidden_layers=24, num_attention_heads=16, intermediate_size=4096, feat_extract_norm="layer", do_stable_layer_norm=True, conv_bias=True,
                                     feat_extract_activation="gelu", num_conv_pos_embeddings=128, num_conv_pos_embedding_groups=16))
    sd = {k.split("model.", 1)[-1]: v for k, v in torch.load(f"{HOME}/wav2vec2.ckpt", map_location="cpu", weights_only=True).items()}
    sd = {k.replace("weight_g", "parametrizations.weight.original0").replace("weight_v", "parametrizations.weight.original1") if "pos_conv" in k else k: v for k, v in sd.items()}
    lost = [k for k in m.load_state_dict(sd, strict=False).missing_keys if "masked_spec" not in k]
    if lost: sys.exit(f"the model did not load whole: {lost[:3]}")
    W = [v for v in torch.load(f"{HOME}/model.ckpt", map_location="cpu", weights_only=True).values() if v.ndim == 2][0]; return torch, m.eval(), W


def pcm(f, a=None, b=None):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *(["-ss", str(a), "-t", str(b - a)] if a is not None else []), "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    if len(x) < SR // 5: sys.exit(f"{f}: no sound there")
    return x


def speech(x):                                                                                       # without the silence at both ends; a silent track must not be judged
    e = np.sqrt(np.convolve(x ** 2, np.ones(800) / 800, "same")); on = np.nonzero(e > e.max() * .06)[0]
    return x[max(0, on[0] - 800):on[-1] + 800] if e.max() > 10 ** (-50 / 20) else x[:0]


def share(M, x):
    torch, m, W = M; n = len(x) / SR
    if n < 1: x = np.concatenate([x, np.zeros(SR // 2, np.float32), x])                              # a word alone is too little for the model: heard twice
    with torch.inference_mode():
        t = torch.tensor(np.array(x)); h = m(torch.nn.functional.layer_norm(t, t.shape)[None]).last_hidden_state; z = torch.nn.functional.layer_norm(h, h.shape).mean(1); p = torch.softmax((z @ W.T)[0], 0).numpy()
    return float(p[list(US)].sum()), float(p[list(GB)].sum())


def spans(a):
    f, _, s = a.rpartition("@") if "@" in a and not os.path.exists(a) else (a, "", "")
    return [(f, *map(float, q.split("-"))) for q in s.split(",")] if s else [(f, None, None)]


def main():
    A = sys.argv[1:]; want, own = "gb", None
    if "--want" in A: i = A.index("--want"); want = A[i + 1]; del A[i:i + 2]
    if "--speaker" in A: i = A.index("--speaker"); own = A[i + 1]; del A[i:i + 2]
    if not A and not own: sys.exit(__doc__)
    M = model(); wrong = lambda u, g: u if want == "gb" else g; bad = 0
    if own:
        rng = np.random.default_rng(3); L = [speech(pcm(*s)) for s in spans(own)]
        for d in (.8, 1.2, 1.8):
            P = [x[int(o):int(o + d * SR)] for x in L if len(x) > (d + .3) * SR for o in rng.uniform(0, len(x) - d * SR, 6)]; r = [wrong(*share(M, x)) > .5 for x in P]
            print(f"pieces of {d} s from this speaker's approved lines: {sum(r)} of {len(r)} read as the wrong accent")
    for a in A:
        for f, s, e in spans(a):
            x = speech(pcm(f, s, e)); n = len(x) / SR; name = os.path.basename(f) + (f" {s:g}-{e:g} s" if s is not None else "")
            if not n: print(f"{name}: silent, nothing to judge (is this the right track?)"); bad += 1; continue
            u, g = share(M, x); w = wrong(u, g); note = ""
            if w > .5: note = f"  WARN accent: sounds {'American' if want == 'gb' else 'British'}" if n >= 1.2 else "  HINT accent: too short to judge alone, read the take, the raw clip and the finished voice of this line"; bad += n >= 1.2
            print(f"{name:44s} {n:4.1f} s speech  American {u:.2f}  British {g:.2f}{note}")
    if bad: print("A take with a WARN is recorded again before the clip is paid for: the short line in one request with a longer line of the same speaker, not alone.")


if __name__ == "__main__": main()
