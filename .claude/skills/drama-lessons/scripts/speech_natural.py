#!/usr/bin/env python3
"""Is the speech in a finished clip natural, or robotic? Measures every line against the cast take, not pitch alone.

usage (from the ad folder):
    python3 speech_natural.py <clip_id> <raw.mp4> [<final.mp4>]
    e.g. speech_natural.py S02 raw/S02_t1.mp4 clips/S02_close.mp4

The video model speaks the line again in its own voice; a cleaned or treated copy of that voice can sound robotic even when
pitch and words are right (C20_NEIGHBOUR_EN S01-S05: pitch and speech checks passed, the editor heard robots). Per line it
compares the take (takes/lines/<nnn>_<Name>.wav; for a line cut into cues over several clips, the parts this clip got,
from scenes/<clip>/dialogue_plan.json) with the same words in the raw clip and in the final copy:
  tempo   spoken seconds clip / take, pauses left out on both sides (Whisper spans read by energy, no
          initial_prompt): < 0.85 RUSHED, > 1.20 DRAGGED; a line under 1.5 s: < 0.75 and > 1.35
  melody  pitch range p5-p95 in semitones, clip / take: < 0.75 FLAT (monotone, read-out)
  rough   shimmer (Praat, local) clip / take > 1.35 together with HNR more than 2 dB lower: ROUGH (vocoder buzz)
and over the whole final copy:
  dead air  share of 10 ms frames below -60 dBFS: > 15 % DEAD AIR (no room tone, no breath, no ambience: reads as a dub)
Line spans come from plan.json (locations[].clips[] first/last) and lines.json. Prints one row per line and a verdict:
NATURAL OK, or LISTEN with the flagged lines, which the editor hears side by side with the take before anything is paid.
Needs praat-parselmouth (scripts/setup.sh) and faster-whisper.
"""
import difflib, json, os, re, subprocess, sys, wave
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

# the ad's language (project.json "lang", as the team's tools read it): with the English model a German clip was
# transcribed as noise and every line came back "not found" (C20_OMA_DE S03, S04, 2026-12-24)
try:
    LANG = (os.environ.get("DRAMA_LANG") or json.load(open("project.json")).get("lang") or "en").lower()
except Exception:
    LANG = "en"

def _num(m):
    try:
        from num2words import num2words
        return num2words(int(m.group()), lang=LANG)
    except Exception:
        return m.group()

def norm(t):
    t = re.sub(r"\d+", _num, t)            # "30 Jahre" and "Dreißig Jahre" are the same words
    return " ".join(w.strip(".,!?;:\"'„“”…").lower() for w in t.replace("-", " ").split())

model = WhisperModel("small.en" if LANG == "en" else "small", device="cpu", compute_type="int8")
def words(path):
    segs, _ = model.transcribe(path, word_timestamps=True, language=LANG)
    return [(w.start, w.end, norm(w.word)) for s in segs for w in s.words if norm(w.word)]

def find(ws, text):
    """best window of Whisper words for the line: (ratio, (start, end), previous word's end, next word's start)"""
    target, n, best = norm(text), len(text.split()), (0.0, None, None, None)
    for i in range(len(ws)):
        for j in range(i + 1, min(len(ws), i + n + 4) + 1):
            r = difflib.SequenceMatcher(None, " ".join(w[2] for w in ws[i:j]), target).ratio()
            if r > best[0]:
                best = (r, (ws[i][0], ws[j - 1][1]), ws[i - 1][1] if i > 0 else None, ws[j][0] if j < len(ws) else None)
    return best

def tight(path, a, b, prev_end=None, next_start=None):
    """The spoken part of one line inside a Whisper span, as (start, end, spoken seconds). Whisper hangs the silence
    before a word on its start and stretches a segment's last word into the silence after it, so the span is read by
    energy (10 ms frames within 30 dB of the loudest, gaps under 0.25 s closed); a stretch of sound that belongs to the
    neighbouring word (it lies before the previous word's end or after the next word's start) is dropped. Spoken
    seconds = the sum of the sounding stretches, so pauses count on neither side."""
    o = max(a - 0.1, 0); y = pcm(path, o, b + 0.1)
    if len(y) < 320:
        return a, b, b - a
    fr = y[: len(y) // 160 * 160].reshape(-1, 160); db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    on = db > db.max() - 30
    runs, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if runs and i - runs[-1][1] < 25: runs[-1][1] = j
            else: runs.append([i, j])
            i = j
        else:
            i += 1
    keep = [r for r in runs if not (prev_end is not None and o + r[1] * 0.01 <= prev_end + 0.05)
            and not (next_start is not None and o + r[0] * 0.01 >= next_start - 0.05)]
    if not keep:
        return a, b, b - a
    return o + keep[0][0] * 0.01, o + keep[-1][1] * 0.01, sum(r[1] - r[0] for r in keep) * 0.01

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

def clip_parts():
    """A long line cut into cues and spread over several clips: this clip holds only some of its sentences, so the whole
    line of lines.json is "not found", and takes/lines/<nnn> may hold another clip's part (C20_OMA_DE S21, S23). The
    clip's dialogue plan (scenes/<clip>/dialogue_plan.json, the house tool's input) names the parts it got, each with
    its own file: {line number: [entries]}, in order."""
    try:
        out, n = {}, clip["first"]
        for e in json.load(open(f"scenes/{cid}/dialogue_plan.json")).get("lines", []):
            t = norm(e.get("text", ""))
            for k in range(n, clip["last"] + 1):
                if t and lines[str(k)]["name"] == e.get("speaker") and t in norm(lines[str(k)]["text"]) and os.path.exists(e.get("file", "")):
                    out.setdefault(k, []).append(e); n = k; break
        return out
    except Exception:
        return {}

PARTS = clip_parts()
raw_words = words(raw)
flags, rows = [], []
for n in range(clip["first"], clip["last"] + 1):
    ln = lines[str(n)]; name = ln["name"]; male = ln.get("label", "").upper().startswith("MAN")
    take = f"takes/lines/{n:03d}_{name}.wav"; text = ln["text"]; part = ""
    if n in PARTS:
        # the clip's own cue files, joined 0.3 s apart, are the take: takes/lines/<nnn> holds the cues of whichever clip was built
        # last, so for a line spread over several clips it is another clip's part, also when lines.json was set to this clip's
        # sentences for the finish (tools.md, finish_wan.sh notes)
        if norm(" ".join(e["text"] for e in PARTS[n])) != norm(text):
            text = " ".join(e["text"] for e in PARTS[n]); part = "  (the part of the line in this clip)"
        take = f"tmp/natural_{cid}_{n:03d}.wav"
        seq = []
        for k, e in enumerate(PARTS[n]):
            seq += ([np.zeros(int(0.3 * SR))] if k else []) + [pcm(e["file"])]
        os.makedirs("tmp", exist_ok=True)
        with wave.open(take, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(np.concatenate(seq), -1, 1) * 32767).astype("<i2").tobytes())
    try:
        tw = words(take)
    except Exception:
        rows.append(f"{n:>3} {name:7s} no take file {take}"); continue
    r, span, pe, ns = find(raw_words, text)
    if not span or r < 0.6 or not tw:
        rows.append(f"{n:>3} {name:7s} line not found in the clip (match {r:.2f})"); flags.append(f"line {n} not found"); continue
    t0, t1, clen = tight(final or raw, span[0], span[1], pe, ns); k0, k1, tlen = tight(take, tw[0][0], tw[-1][1])
    tempo = clen / max(tlen, 0.05)
    lo_t, hi_t = (0.75, 1.35) if tlen < 1.5 else (0.85, 1.20)
    vt = voice(pcm(take, k0, k1), male)
    vc = voice(pcm(final or raw, t0, t1), male)
    f = []
    if tlen > 0.6 and tempo < lo_t: f.append(f"RUSHED x{tempo:.2f}")
    if tlen > 0.6 and tempo > hi_t: f.append(f"DRAGGED x{tempo:.2f}")
    if vt and vc:
        mel = vc["range"] / max(vt["range"], 0.1)
        if mel < 0.75: f.append(f"FLAT x{mel:.2f}")
        if vc["shim"] > 1.35 * vt["shim"] and vc["hnr"] < vt["hnr"] - 2: f.append("ROUGH")
        m = f"melody {vt['range']:4.1f}->{vc['range']:4.1f} st  shimmer {vt['shim']:4.1f}->{vc['shim']:4.1f}  HNR {vt['hnr']:4.1f}->{vc['hnr']:4.1f}"
    else:
        m = "voice too short to measure"
    rows.append(f"{n:>3} {name:7s} {t0:5.2f}-{t1:5.2f}s  spoken {tlen:4.2f}->{clen:4.2f}s (x{tempo:.2f})  {m}  {' '.join(f) or 'ok'}{part}")
    flags += [f"line {n} ({name}, {t0:.1f}s): {x}" for x in f]

print(f"{cid}: take vs {'final ' + final if final else 'raw ' + raw}")
print("\n".join(rows))
if final:
    y = pcm(final); fr = y[: len(y) // 160 * 160].reshape(-1, 160)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9); dead = (db < -60).mean() * 100
    print(f"dead air (below -60 dBFS): {dead:.0f} % of the clip")
    if dead > 15: flags.append(f"DEAD AIR {dead:.0f} %: no room tone or ambience under the voice; review only with the scene's bed and foley")
print(f"{cid}: NATURAL OK" if not flags else f"{cid}: LISTEN\n  " + "\n  ".join(flags))
