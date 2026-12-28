#!/usr/bin/env python3
"""The local voice chain of an ad made without ElevenLabs (L610, L626): the clip's own voice, cleaned on this machine, free.

    python3 local_voice.py <clip_id> <raw.mp4> <voice sample.wav> [<second speaker's sample.wav>]     (from the ad folder)
        -> tmp/local/<clip_id>_voice.wav   the cleaned voice alone, 48 kHz mono
           tmp/local/<clip_id>_mix.wav     the voice at -16 LUFS with the clip's own room sound under it, 48 kHz mono
           tmp/local/<clip_id>_room.wav    that room sound alone (the model's sound without the voice, low-passed)

Steps: 1 the voice stem of the clip's sound (Demucs htdemucs, two stems); 2 clean_voice.py --file on the stem, with the
speaker's voice sample as the tone reference (two samples are joined for a clip with two speakers); 3 the rest of the
clip's sound (Demucs "no_vocals") low-passed at 700 Hz and 6 dB down, so the pauses are a quiet room and not digital
silence; 4 one gain to -16 LUFS, peaks held at -1.5 dB. Nothing is cut or moved: the voice stays in sync with the lips
(the lag against the clip's own sound is measured and printed; it was 0.0 ms on C20_DANCE_EN).
A silent clip (an insert) has no voice: pass no sample and only the room sound is written.
Why: the model's own sound sits about 27 dB under the speech (C20_DANCE_EN, 2026-12-28) and reads as hiss beside a
studio voice; the editor chose the cleaned version by ear for the whole ad ('Zvok B'). The meters here find a clip to
listen to; they do not approve a voice (R45)."""
import json, os, re, subprocess, sys

if len(sys.argv) < 3: sys.exit(__doc__)
cid, raw, samples = sys.argv[1], sys.argv[2], sys.argv[3:]
HERE = os.path.dirname(os.path.abspath(__file__)); D = "tmp/local"; os.makedirs(D, exist_ok=True)
def run(*a, **k): return subprocess.run(a, check=True, capture_output=True, text=True, **k)
def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = [l for l in r.splitlines() if l.strip().startswith("I:")]; p = [l for l in r.splitlines() if l.strip().startswith("Peak:")]
    return float(i[-1].split()[1]), float(p[-1].split()[1])

st = f"{D}/{cid}_src.wav"
if not subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", raw], capture_output=True, text=True).stdout.strip():
    print(f"{cid}: {raw} has no sound (a clip made with audio off): nothing to clean, the edit gives it the scene's room sound"); sys.exit(0)
run("ffmpeg", "-v", "error", "-y", "-i", raw, "-vn", "-ac", "2", "-ar", "44100", st)
subprocess.run([sys.executable, "-I", "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", f"{D}/demucs", st], check=True, capture_output=True)
stem = f"{D}/demucs/htdemucs/{cid}_src"
room = f"{D}/{cid}_room.wav"
run("ffmpeg", "-v", "error", "-y", "-i", f"{stem}/no_vocals.wav", "-af", "pan=mono|c0=0.5*c0+0.5*c1,lowpass=f=700,highpass=f=40,volume=-6dB", "-ar", "48000", "-ac", "1", room)
if not samples:
    print(f"{cid}: no voice sample given: only the room sound {room} is written"); sys.exit(0)
guide = samples[0]
if len(samples) > 1:
    guide = f"{D}/{cid}_guide.wav"
    run("ffmpeg", "-v", "error", "-y", *sum((["-i", s] for s in samples), []), "-filter_complex", "".join(f"[{i}:a]" for i in range(len(samples))) + f"concat=n={len(samples)}:v=0:a=1[a]", "-map", "[a]", "-ar", "44100", "-ac", "1", guide)
s48 = f"{D}/{cid}_stem48.wav"; voice = f"{D}/{cid}_voice.wav"; mix = f"{D}/{cid}_mix.wav"
run("ffmpeg", "-v", "error", "-y", "-i", f"{stem}/vocals.wav", "-ac", "1", "-ar", "48000", s48)
r = subprocess.run([sys.executable, os.path.join(HERE, "clean_voice.py"), "--file", s48, guide, voice], capture_output=True, text=True)
note = [l for l in (r.stdout + r.stderr).splitlines() if os.path.basename(voice) in l]
if r.returncode or not os.path.exists(voice): sys.exit(f"{cid}: clean_voice.py failed: {(r.stdout + r.stderr)[-400:]}")
tmpmix = f"{D}/{cid}_premix.wav"
run("ffmpeg", "-v", "error", "-y", "-i", voice, "-i", room, "-filter_complex", "[0:a]aresample=48000[v];[v][1:a]amix=inputs=2:normalize=0[m]", "-map", "[m]", "-ac", "1", "-ar", "48000", tmpmix)
i, p = lufs(tmpmix); gain = min(-16.0 - i, -1.5 - p + 3.0)          # up to 3 dB of the peaks may be held by the limiter
run("ffmpeg", "-v", "error", "-y", "-i", tmpmix, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.841:level=disabled:attack=2:release=60", "-ac", "1", "-ar", "48000", mix)
os.remove(tmpmix)
# the lag of the cleaned voice against the clip's own sound, by cross-correlation over the loudest five seconds
try:
    import numpy as np, librosa
    a, _ = librosa.load(st, sr=16000, mono=True); b, _ = librosa.load(voice, sr=16000, mono=True); n = min(len(a), len(b)); a, b = a[:n], b[:n]
    w = min(n - 1700, 5 * 16000); s0 = max(800, int(np.argmax(np.convolve(np.abs(b), np.ones(16000), "same"))) - w // 2); s0 = min(s0, n - w - 800)
    c = np.correlate(a[s0:s0 + w], b[s0 - 800:s0 + w + 800], "valid"); lag = (int(np.argmax(c)) - 800) / 16
except Exception as e:
    lag = None
i2, p2 = lufs(mix)
print(f"{cid}: {mix} at {i2:.1f} LUFS, peak {p2:.1f} dB" + (f", lag {lag:.1f} ms" if lag is not None else ""))
for l in note: print("  " + re.sub(r"^.*?: ", "", l)[:230])
if lag is not None and abs(lag) > 20: print(f"WARN {cid}: the cleaned voice sits {lag:.0f} ms off the clip's own sound: do not use it before this is found")
json.dump({"clip": cid, "raw": raw, "samples": samples, "lufs": i2, "peak": p2, "lag_ms": lag, "clean_voice": note}, open(f"{D}/{cid}.json", "w"), indent=1)
