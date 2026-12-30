#!/usr/bin/env python3
"""The layers of a film made by roughcut.py, and its sound again with another voices layer. Run from the ad folder, after roughcut.py
(tmp/asm_starts.json and edl.json are that film's; its stems are tmp/<cut name>_dia.wav and _fx.wav).

    python3 cut_layers.py <stems prefix> <out prefix>
        <out>_voices.wav   the voices alone: every entry's voice file (tmp/voice_polish/<clip>.wav, tmp/voice_new/<clip>.wav or
                           clips/<clip>.mp4, the one that fits) fitted into the dialogue stem, with the assembler's 40 ms fades
        <out>_effects.wav  the rest of that stem (the clips' own sounds) plus the fx stem (the rooms)
        <out>_phrases.json [[from, to, speaker], ...] from the clips' caption rows (tmp/<clip>_tv.ass) and tmp/words, lines.json and
                           plan.json for the speaker; a narrator block (a clip that is in no plan) reads "Narrator". A row that holds
                           no voice is dropped (a caption that waits through a silent reaction shot)
        prints --places "<place> <second>,..." for room_gaps.py
    python3 cut_layers.py --remix <cut.mp4> <stems prefix> <old voices.wav> <new voices.wav> <out.mp4> [<out stems prefix>]
        the same film with the new voices layer (voice_even.py's): new voices + the old effects, the assembler's last step (one gain to
        -16 LUFS, its limiter), the picture copied; with <out stems prefix> the new stems for cut_hiss.py and breaths.py

Made for C20_OMA_DE (2026-12-30): R45 wants voice_even.py and room_gaps.py on the whole cut before a final, and both need layers that
roughcut.py does not write. The voices layer is exact where an entry holds words; an entry without words (an exit, a door) has no voice."""
import json, math, os, re, subprocess, sys
import numpy as np

SR = 48000

def pcm(f, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.5f}"] if ss else []) + (["-t", f"{t:.5f}"] if t else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)

def layers(pre, out):
    import soundfile as sf
    dia, _ = sf.read(pre + "_dia.wav"); fx, _ = sf.read(pre + "_fx.wav"); starts = json.load(open("tmp/asm_starts.json")); edl = json.load(open("edl.json"))["clips"]
    plan = json.load(open("plan.json", encoding="utf-8")) if os.path.exists("plan.json") else {}; silent = {x["id"] for x in plan.get("clips", []) if x.get("silent")}
    voices = np.zeros(len(dia)); places = []; none = []
    for (f, a, b), e in zip(starts, edl):
        c = os.path.splitext(os.path.basename(f))[0]
        if not places or places[-1][0] != e.get("loc"): places.append((e.get("loc"), a))
        if c in silent: continue
        k1 = round(e["in"] * 24); d = dia[int(a * SR):int(b * SR)]; best = None
        for vf in (f"tmp/voice_polish/{c}.wav", f"tmp/voice_new/{c}.wav", f"clips/{c}.mp4"):
            if not os.path.exists(vf): continue
            v = pcm(vf, k1 / 24 if k1 else None, b - a); n = min(len(v), len(d))
            if n < 2400 or np.dot(v[:n], v[:n]) < 1e-9: continue
            r = np.dot(v[:n], d[:n]) / np.sqrt(np.dot(v[:n], v[:n]) * np.dot(d[:n], d[:n]) + 1e-20)
            if best is None or r > best[0] + .02: best = (r, v[:n])        # the first file that fits wins: a clip's own AAC copy of the same voice reads 0.0001 better by chance
        if best is None or best[0] < .3: none.append(f"{c} {a:.1f}"); continue
        v = best[1]; n = len(v); w = np.dot(v, d[:n]) / np.dot(v, v) * v; k = int(.04 * SR)
        if n > 2 * k: w[:k] *= np.linspace(0, 1, k); w[-k:] *= np.linspace(1, 0, k)
        voices[int(a * SR):int(a * SR) + n] += w
    sf.write(out + "_voices.wav", voices.astype(np.float32), SR); sf.write(out + "_effects.wav", (dia - voices + fx[:len(dia)]).astype(np.float32), SR)
    # the phrases: caption rows with their speakers
    norm = lambda t: re.sub(r"[^a-zäöüß0-9 ]", " ", re.sub(r"\[[^\]]*\]", " ", t).lower()).split(); L = json.load(open("lines.json", encoding="utf-8")) if os.path.exists("lines.json") else {}
    import difflib
    def spans(c, ln):
        wf = f"tmp/words/{c}.json"
        if not ln or not os.path.exists(wf): return []
        W = json.load(open(wf)); got = [(norm(w[2]) or [""])[0] for w in W]; want = []
        for n_ in ln:
            q = L.get(str(int(re.match(r"\d+", str(n_)).group())), {}); want += [(w, q.get("name", "?")) for w in norm(q.get("text", ""))]
        sp = {}
        for i, j, k in difflib.SequenceMatcher(None, [w for w, _ in want], got, autojunk=False).get_matching_blocks():
            for q in range(k): s = sp.setdefault((want[i + q][1], i), [W[j + q][0], W[j + q][1]]); s[0] = min(s[0], W[j + q][0]); s[1] = max(s[1], W[j + q][1])
        return [(a_, b_, who) for (who, _), (a_, b_) in sp.items()]
    rows = lambda f: [(int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), int(m[4]) * 3600 + int(m[5]) * 60 + float(m[6])) for m in re.finditer(r"Dialogue: 0,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+),", open(f, encoding="utf-8").read())] if os.path.exists(f) else []
    by = {x["id"]: spans(x["id"], x.get("lines") or []) for x in plan.get("clips", [])}; P = []
    for (f, a, b), e in zip(starts, edl):
        c = os.path.splitext(os.path.basename(f))[0]; i0, o0 = e["in"], e["out"] + 1 / 24
        cap = rows(f"tmp/{c}_tv.ass") or rows(f"tmp/vo/{c}_tv.ass")
        for x, y in cap:
            ov = sorted(((min(b_, y) - max(a_, x), w) for a_, b_, w in by.get(c, [])), reverse=True)          # the speaker whose words lie in the row
            who = ov[0][1] if ov and ov[0][0] > 0 else (None if c in by else "Narrator"); x2, y2 = max(x, i0), min(y, o0)
            if who and y2 - x2 >= .6:
                s = voices[int((a + x2 - i0) * SR):int((a + y2 - i0) * SR)]; h = 480
                if len(s) >= h and (10 * np.log10((s[:len(s) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12) > -45).mean() >= .25: P.append([round(a + x2 - i0, 2), round(a + y2 - i0, 2), who])
    P.sort(); json.dump(P, open(out + "_phrases.json", "w"))
    print(f"{out}_voices.wav, {out}_effects.wav, {out}_phrases.json ({len(P)} phrases); entries without words: {', '.join(none) or 'none'}")
    print('--places "' + ",".join(f"{l} {a:.1f}" for l, a in places) + '"')

def remix(cut, pre, old, new, out, stems=None):
    import soundfile as sf
    dia, _ = sf.read(pre + "_dia.wav"); fx, _ = sf.read(pre + "_fx.wav"); vo, _ = sf.read(old); vn, _ = sf.read(new); vn = vn.mean(1) if vn.ndim > 1 else vn; vo = vo.mean(1) if vo.ndim > 1 else vo
    n = min(len(dia), len(fx), len(vo), len(vn)); d2 = dia[:n] - vo[:n] + vn[:n]; mix = d2 + fx[:n]; mix = mix / np.max(np.abs(mix)) * 0.8
    if stems: sf.write(stems + "_dia.wav", d2.astype(np.float32), SR); sf.write(stems + "_fx.wav", fx[:n].astype(np.float32), SR)
    m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "aformat=channel_layouts=stereo,ebur128=framelog=quiet", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode()
    g = -16 - float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)[-1])
    print(f"last step: one gain of {g:+.1f} dB to -16 LUFS, loudest peak {20 * math.log10(0.8) + g:+.1f} dB before the limiter (-1.7)")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-i", cut, "-filter_complex", f"[0:a]volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false,aformat=channel_layouts=stereo[a]",
                    "-map", "1:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], input=mix.tobytes(), check=True)
    print(out, "written")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--remix" and len(a) in (6, 7): remix(*a[1:])
    elif len(a) == 2: layers(*a)
    else: sys.exit(__doc__)
