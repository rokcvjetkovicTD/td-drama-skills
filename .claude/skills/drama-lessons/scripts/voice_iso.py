"""The clean voice of a generated clip: ElevenLabs voice isolation of the clip's own sound, put back in sync.

Why (editor, 2026-12-16, C20_NAN_EN rough cut v2: a constant hiss like TV static, voices of poor quality): the demucs
voice stem keeps residue of the sound HappyWan adds, and any room tone mixed in before the team's TV dialogue treatment
is pumped up between the words by its compressor. The isolated voice is the clip's own voice (same speaker, same timing)
with nothing between the words; ambience is added only after the treatment, in the edit.

    python3 voice_iso.py <clip_id> <raw.mp4> [--mute a-b ...] [--raw a-b ...]      run from the ad folder
        -> tmp/iso/<clip_id>_iso.mp3 (cached answer of the service) and raw/<clip_id>_clean.mp4 (picture + clean voice)

--mute a-b   seconds of the voice to silence (a doubled word, an extra syllable), with 20 ms fades.
--raw a-b    seconds where the clip's own raw sound is kept instead of the isolated voice, with 30 ms crossfades: a word
             the isolation blurred although the raw clip says it clearly (C20_OMA_DE S08 'benehmen', 2026-12-24: the
             quiet second half of the word came back as 'binden nehmen'). It is the same voice at the same time (R27).
The isolated track comes back a few milliseconds late: the lag against the raw sound is measured and taken out.
The key goes in the header from ELEVENLABS_API_KEY; in a cloud session the proxy replaces a dummy value.
Prints the level of the voice, the floor between loud parts and the lag, and WARN when hiss is left between the words. Costs ElevenLabs credits by the minute of sound."""
import hashlib, os, subprocess, sys
import numpy as np
from scipy.io import wavfile

cid, raw = sys.argv[1], sys.argv[2]
mutes = []; raws = []
a = sys.argv[3:]
while a:
    x = a.pop(0)
    if x in ("--mute", "--raw"):
        while a and not a[0].startswith("--"):
            s, e = a.pop(0).split("-"); (mutes if x == "--mute" else raws).append((float(s), float(e)))
SR = 48000
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
os.makedirs("tmp/iso", exist_ok=True)
iso = f"tmp/iso/{cid}_iso.mp3"; src = f"tmp/iso/{cid}_src.wav"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", src], check=True)
# the service refuses sound under 4.6 s (C20_NEIGHBOUR_EN S29pW, 4.05 s): a short clip goes out with silence behind it, and the answer is cut back to the clip below
if len(load(raw)) < 4.8 * SR:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-vn", "-af", "apad=whole_dur=5.2", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", src], check=True)
stamp = f"tmp/iso/{cid}_src.txt"
# the cache is the same sound only when its content is the same: a regenerated take of the same length has the same
# file size, and a size-only key laid the old take's cleaned voice under the new picture (C20_NEIGHBOUR_EN S01_t2)
sig = hashlib.sha1(open(src, "rb").read()).hexdigest()
if not (os.path.exists(iso) and os.path.exists(stamp) and open(stamp).read() == sig):
    key = os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"
    code = subprocess.run(["curl", "-sS", "-m", "900", "-o", iso, "-w", "%{http_code}", "-X", "POST", "https://api.elevenlabs.io/v1/audio-isolation",
                           "-H", "xi-api-key: " + key, "-F", f"audio=@{src};type=audio/wav"], capture_output=True, text=True).stdout.strip()
    if code != "200": sys.exit(f"voice isolation failed: HTTP {code} {open(iso, 'rb').read()[:300]!r}")
    open(stamp, "w").write(sig)
r, v = load(raw), load(iso)
# lag of the isolated track against the raw sound, from the loudest 6 s
n = min(len(r), len(v)); H = SR // 10
env = np.array([np.sqrt(np.mean(r[i:i + H] ** 2)) for i in range(0, n - H, H)])
k = int(np.argmax(np.convolve(env, np.ones(60), mode="valid"))) if len(env) > 60 else 0
s0, s1 = k * H, min(k * H + 6 * SR, n); M = SR // 10
seg = r[s0:s1]; ref = np.pad(v, (M, M))[s0:s1 + 2 * M]
cc = np.correlate(ref[::4], seg[::4], "valid"); lag = (int(np.argmax(cc)) * 4) - M          # samples the isolated track is late
v = v[lag:] if lag > 0 else np.pad(v, (-lag, 0))
v = np.pad(v, (0, max(0, len(r) - len(v))))[:len(r)]
for a_, b_ in raws:      # the clip's own sound for a word the isolation blurred
    i0, i1, f = max(int(a_ * SR), 0), min(int(b_ * SR), len(r)), int(0.03 * SR)
    w = np.ones(i1 - i0, np.float32); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    v[i0:i1] = v[i0:i1] * (1 - w) + r[i0:i1] * w
for a_, b_ in mutes:
    i0, i1, f = int(a_ * SR), int(b_ * SR), int(0.02 * SR)
    v[i0 - f:i0] *= np.linspace(1, 0, f); v[i0:i1] = 0; v[i1:i1 + f] *= np.linspace(0, 1, len(v[i1:i1 + f]))
v = v + np.random.default_rng(0).normal(0, 10 ** (-90 / 20), len(v)).astype(np.float32)        # never exact digital silence (the AAC encoder hangs on it)
wav = f"tmp/iso/{cid}_voice.wav"; wavfile.write(wav, SR, (np.clip(v, -1, 1) * 32767).astype(np.int16))
out = f"raw/{cid}_clean.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", out], check=True)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
fr = np.array([db(v[i:i + H]) for i in range(0, len(v) - H, H)])
print(f"{out}: voice {np.percentile(fr, 90):.0f} dB at its loud parts, {np.percentile(fr, 10):.0f} dB between them, lag taken out {lag / SR * 1000:.0f} ms" + (f", muted {mutes}" if mutes else "") + (f", raw sound kept at {raws}" if raws else ""))
# the isolation sometimes leaves the model's hiss in the pauses, and the finishing lifts it: 5 of 12 clips of C20_NEIGHBOUR_EN L04 went out like that,
# because this line printed the floor without a verdict (editor 2026-12-24: "not clean, static, as if badly recorded"; clean clips -70 and lower)
e = 10 * np.log10((v[:len(v) // 480 * 480].reshape(-1, 480) ** 2).mean(1) + 1e-12); sp = np.percentile(e[e > np.percentile(e, 97) - 20], 60); on = np.convolve(e > sp - 24, np.ones(41), "same") > 0
if (~on).sum() >= 15 and np.median(e[~on]) - sp > -50:
    print(f"WARN {cid}: the isolation left {np.median(e[~on]) - sp:.0f} dB of the model's hiss between the words (clean is under -50): the voice needs voice_restore.py (plan.json \"voice_chain\": \"restore\") or clean_voice.py (\"clean\")")
