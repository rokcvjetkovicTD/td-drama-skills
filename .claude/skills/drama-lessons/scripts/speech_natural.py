#!/usr/bin/env python3
"""Is the speech in a finished clip natural, or robotic? Measures every line against the cast take, not pitch alone.

usage (from the ad folder):
    python3 speech_natural.py <clip_id> <raw.mp4> [<final.mp4>]
    e.g. speech_natural.py S02 raw/S02_t1.mp4 clips/S02_close.mp4

The video model speaks the line again in its own voice; a cleaned or treated copy of that voice can sound robotic even when
pitch and words are right (C20_NEIGHBOUR_EN S01-S05: pitch and speech checks passed, the editor heard robots). Per line it
compares the take (takes/lines/<nnn>_<Name>.wav) with the same words in the raw clip and in the final copy:
  tempo   spoken length clip / take (Whisper word spans, no initial_prompt): < 0.85 RUSHED, > 1.20 DRAGGED
  melody  pitch range p5-p95 in semitones, clip / take: < 0.75 FLAT (monotone, read-out)
  rough   shimmer (Praat, local) clip / take > 1.35 together with HNR more than 2 dB lower: ROUGH (vocoder buzz)
and over the whole final copy:
  dead air  share of 10 ms frames below -60 dBFS: > 15 % DEAD AIR (no room tone, no breath, no ambience: reads as a dub)
Line spans come from plan.json (locations[].clips[] first/last) and lines.json. Prints one row per line and a verdict:
NATURAL OK, or LISTEN with the flagged lines, which the editor hears side by side with the take before anything is paid.
Needs praat-parselmouth (scripts/setup.sh) and faster-whisper.
"""
import difflib, json, subprocess, sys
import numpy as np

if len(sys.argv) < 3:
    print(__doc__); sys.exit(1)
cid, raw = sys.argv[1], sys.argv[2]
final = sys.argv[3] if len(sys.argv) > 3 else None
try:
    import parselmouth
    from parselmouth.praat import call
except ImportError:
    print("FAIL: pip install praat-parselmouth (scripts/setup.sh)"); sys.exit(1)
from faster_whisper import WhisperModel

SR = 16000
plan = json.load(open("plan.json")); lines = json.load(open("lines.json"))
clip = next((c for loc in plan.get("locations", []) for c in loc.get("clips", []) if c.get("id") == cid), None)
if not clip:
    print(f"FAIL: {cid} not in plan.json locations[].clips"); sys.exit(1)

def pcm(path, a=None, b=None):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR),
                                      "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)
    return y if a is None else y[int(a * SR):int(b * SR)]

def norm(t):
    return " ".join(w.strip(".,!?;:\"'").lower() for w in t.replace("-", " ").split())

model = WhisperModel("small.en", device="cpu", compute_type="int8")
def words(path):
    segs, _ = model.transcribe(path, word_timestamps=True, language="en")
    return [(w.start, w.end, norm(w.word)) for s in segs for w in s.words if norm(w.word)]

def find(ws, text):
    target, n, best = norm(text), len(text.split()), (0.0, None)
    for i in range(len(ws)):
        for j in range(i + 1, min(len(ws), i + n + 4) + 1):
            r = difflib.SequenceMatcher(None, " ".join(w[2] for w in ws[i:j]), target).ratio()
            if r > best[0]:
                best = (r, (ws[i][0], ws[j - 1][1]))
    return best

def tight(path, a, b):
    """Whisper stretches the last word of a segment into the pause after it: keep only the span between the first and
    the last 10 ms frame within 30 dB of the loudest one."""
    y = pcm(path, max(a - 0.1, 0), b + 0.1)
    if len(y) < 320:
        return a, b
    fr = y[: len(y) // 160 * 160].reshape(-1, 160); db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    on = np.where(db > db.max() - 30)[0]
    return max(a - 0.1, 0) + on[0] * 0.01, max(a - 0.1, 0) + (on[-1] + 1) * 0.01

def voice(y, male):
    lo, hi = (60, 300) if male else (100, 500)
    s = parselmouth.Sound(y, SR)
    f = s.to_pitch(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi).selected_array["frequency"]; f = f[f > 0]
    if len(f) < 10:
        return None
    st = 12 * np.log2(f / np.median(f))
    h = s.to_harmonicity_cc(0.01, lo, 0.1, 1.0).values; h = h[h > -200]
    pp = call(s, "To PointProcess (periodic, cc)", lo, hi)
    shim = call([s, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    return dict(range=np.percentile(st, 95) - np.percentile(st, 5), hnr=float(np.mean(h)) if len(h) else np.nan, shim=shim)

raw_words = words(raw)
flags, rows = [], []
for n in range(clip["first"], clip["last"] + 1):
    ln = lines[str(n)]; name = ln["name"]; male = ln.get("label", "").upper().startswith("MAN")
    take = f"takes/lines/{n:03d}_{name}.wav"
    try:
        tw = words(take)
    except Exception:
        rows.append(f"{n:>3} {name:7s} no take file {take}"); continue
    r, span = find(raw_words, ln["text"])
    if not span or r < 0.6 or not tw:
        rows.append(f"{n:>3} {name:7s} line not found in the clip (match {r:.2f})"); flags.append(f"line {n} not found"); continue
    t0, t1 = tight(final or raw, *span); k0, k1 = tight(take, tw[0][0], tw[-1][1])
    tlen = k1 - k0; tempo = (t1 - t0) / max(tlen, 0.05)
    vt = voice(pcm(take, k0, k1), male)
    vc = voice(pcm(final or raw, t0, t1), male)
    f = []
    if tlen > 0.6 and tempo < 0.85: f.append(f"RUSHED x{tempo:.2f}")
    if tlen > 0.6 and tempo > 1.20: f.append(f"DRAGGED x{tempo:.2f}")
    if vt and vc:
        mel = vc["range"] / max(vt["range"], 0.1)
        if mel < 0.75: f.append(f"FLAT x{mel:.2f}")
        if vc["shim"] > 1.35 * vt["shim"] and vc["hnr"] < vt["hnr"] - 2: f.append("ROUGH")
        m = f"melody {vt['range']:4.1f}->{vc['range']:4.1f} st  shimmer {vt['shim']:4.1f}->{vc['shim']:4.1f}  HNR {vt['hnr']:4.1f}->{vc['hnr']:4.1f}"
    else:
        m = "voice too short to measure"
    rows.append(f"{n:>3} {name:7s} {t0:5.2f}-{t1:5.2f}s  tempo {tlen:4.2f}->{t1 - t0:4.2f}s (x{tempo:.2f})  {m}  {' '.join(f) or 'ok'}")
    flags += [f"line {n} ({name}, {t0:.1f}s): {x}" for x in f]

print(f"{cid}: take vs {'final ' + final if final else 'raw ' + raw}")
print("\n".join(rows))
if final:
    y = pcm(final); fr = y[: len(y) // 160 * 160].reshape(-1, 160)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9); dead = (db < -60).mean() * 100
    print(f"dead air (below -60 dBFS): {dead:.0f} % of the clip")
    if dead > 15: flags.append(f"DEAD AIR {dead:.0f} %: no room tone or ambience under the voice; review only with the scene's bed and foley")
print(f"{cid}: NATURAL OK" if not flags else f"{cid}: LISTEN\n  " + "\n  ".join(flags))
