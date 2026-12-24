"""Word and frame check of ElevenLabs takes before any video (editor 2026-12-16: studio grade, no squealing voices).
The speech check only proves the words. This also measures HOW the line is voiced:
    python3 take_squeak.py takes/line01.mp3:1 takes/line02.mp3:2 ... [--ref <clean sample of the same voice>]
Run in the ad folder; ":<n>" is the line number in lines.json. Per take it prints the heard words against the script
words, the share of voiced speech frames, the median pitch, every squeak (0.25 s or more of clearly periodic sound
above 300 Hz for a man or 400 Hz for a woman), every breathy stretch (0.4 s or more of sound with no pitch: a breath,
a sigh, a whisper) and the longest pause, then OK or the reasons; it writes takes/<name>.squeak.json.
How a frame is judged: the peak of the normalised autocorrelation between 70 and 650 Hz. 0.5 or more is voiced, under
0.35 is noise. A pitch tracker alone is NOT enough: on breaths and whispers it reports a 'pitch' at its own upper limit
(590 Hz with fmax 600, 485 Hz with fmax 500), which reads like a squeal and is not one (C20_GIFTTAG_EN, 2026-12-17).
Since 2026-12-24 it also names the places where the voice breaks for a moment (take_breaks.py): SKIP = two breaks within 0.35 s, which
the model copies and the ear hears as a skip: take another recording of the line; LISTEN = one place, the editor's ear decides.
Limits: under 45 percent voiced is a whispered line; compare with --ref (a calm sample of the same voice) when unsure.
A measurement cannot approve a voice: the editor listens before the clip is generated."""
import json, os, re, sys, warnings
import numpy as np, librosa
warnings.filterwarnings("ignore")

SR, HOP, FRAME = 22050, 256, 1536

def frames(path):
    y, _ = librosa.load(path, sr=SR, mono=True)
    fr = librosa.util.frame(np.pad(y, (0, FRAME)), frame_length=FRAME, hop_length=HOP)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(0)) + 1e-9); act = db > db.max() - 30
    lo, hi = int(SR / 650), int(SR / 70); per = np.zeros(fr.shape[1]); f0 = np.zeros(fr.shape[1])
    for k in np.where(act)[0]:
        x = fr[:, k] - fr[:, k].mean(); ac = np.correlate(x, x, "full")[FRAME - 1:]
        if ac[0] <= 0: continue
        nac = ac[lo:hi] / (ac[0] * (1 - np.arange(lo, hi) / FRAME))      # unbiased
        j = int(np.argmax(nac)); per[k] = float(nac[j]); f0[k] = SR / (lo + j)
    t = np.arange(fr.shape[1]) * HOP / SR
    return y, t, db, act, per, f0

def runs(mask, t, minlen):
    idx = np.where(mask)[0]; out = []
    for r in (np.split(idx, np.where(np.diff(idx) > 3)[0] + 1) if len(idx) else []):
        if len(r) and t[r[-1]] - t[r[0]] >= minlen: out.append((round(float(t[r[0]]), 2), round(float(t[r[-1]]), 2), r))
    return out

def measure(path):
    y, t, db, act, per, f0 = frames(path)
    voiced = act & (per >= 0.5); med = float(np.median(f0[voiced])) if voiced.any() else 0.0
    limit = 300 if med < 150 else 400
    sq = [(a, b, round(float(np.median(f0[r])))) for a, b, r in runs(voiced & (per >= 0.6) & (f0 > limit) & (f0 < 640), t, 0.25)]
    br = [(a, b) for a, b, r in runs(act & (per < 0.35), t, 0.4)]
    return {"dur": round(len(y) / SR, 2), "voiced": round(float(voiced.sum() / max(1, act.sum())), 2), "median_hz": round(med), "limit_hz": limit,
            "p90_hz": round(float(np.percentile(f0[voiced], 90))) if voiced.any() else 0, "squeaks": sq, "breathy": br,
            "breathy_s": round(float(sum(b - a for a, b in br)), 2)}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args: sys.exit(__doc__)
    ref = measure(sys.argv[sys.argv.index("--ref") + 1]) if "--ref" in sys.argv else None
    if ref: args = [a for a in args if a != sys.argv[sys.argv.index("--ref") + 1]]; print(f"reference: voiced {100 * ref['voiced']:.0f}%  median {ref['median_hz']} Hz  p90 {ref['p90_hz']} Hz  breathy {ref['breathy_s']} s of {ref['dur']} s")
    L = json.load(open("lines.json")) if os.path.exists("lines.json") else {}
    lang = (json.load(open("project.json")).get("lang") if os.path.exists("project.json") else None) or "en"
    from faster_whisper import WhisperModel
    M = WhisperModel("medium", device="cpu", compute_type="int8")
    norm = lambda s: re.sub(r"[^a-z0-9' ]", "", s.lower().replace("\u2019", "'").replace("-", " ").replace("favourite", "favorite").replace("colour", "color")).split()
    for a in args:
        path, _, n = a.partition(":")
        r = measure(path)
        segs, _ = M.transcribe(path, language=lang, beam_size=5, word_timestamps=True, vad_filter=False)
        words = [(round(float(w.start), 2), round(float(w.end), 2), w.word.strip()) for s in segs for w in (s.words or [])]
        r["heard"] = " ".join(w[2] for w in words); r["words"] = words
        gaps = [(round(words[i + 1][0] - words[i][1], 2), words[i][2]) for i in range(len(words) - 1)]; r["longest_pause"] = max(gaps) if gaps else None
        bad = []
        script = L.get(n, {}).get("text") if n else None
        if script is not None and norm(script) != norm(r["heard"]): bad.append("words differ")
        if r["squeaks"]: bad.append("squeak " + ", ".join(f"{x}-{y_} s at {h} Hz" for x, y_, h in r["squeaks"]))
        if r["voiced"] < 0.45: bad.append(f"whispered or breathy line ({100 * r['voiced']:.0f}% voiced)")
        if ref and ref["median_hz"] and abs(r["median_hz"] - ref["median_hz"]) / ref["median_hz"] > 0.20: bad.append(f"pitch {r['median_hz']} Hz is over 20 percent from the reference {ref['median_hz']} Hz")
        import take_breaks as tb
        b = tb.breaks(tb.load(path)); r["breaks"] = [list(x) for x in b]
        if tb.skip(b): bad.append("the voice breaks: " + tb.show(b, words))
        r["verdict"] = ("OK" if not bad else "FAIL: " + "; ".join(bad)) + (" | " + tb.show(b, words) if b and not tb.skip(b) else "")
        json.dump(r, open(os.path.splitext(path)[0] + ".squeak.json", "w"), indent=1)
        print(f"{os.path.basename(path)}  {r['dur']} s  voiced {100 * r['voiced']:.0f}%  median {r['median_hz']} Hz  p90 {r['p90_hz']} Hz  breathy {r['breathy']}  longest pause {r['longest_pause']}  {r['verdict']}")
        print("   heard:", r["heard"])
