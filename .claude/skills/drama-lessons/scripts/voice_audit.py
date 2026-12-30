#!/usr/bin/env python3
"""Whose fault is a voice the editor names: the processing or the performance? Per speaker and line of a cut: the pitch of the voice in
the film's voices layer, in the clip's raw voice stem (what the model made) and in the recorded guide takes, clip by clip, with the
lowest lines by film time.

    python3 voice_audit.py <voices.wav> <phrases.json> <speaker> [<speaker> ...]
        from the ad folder, after roughcut.py and cut_layers.py (tmp/asm_starts.json and edl.json are the cut's; the raw stems are
        tmp/stems/htdemucs/<clip>_src/vocals.wav, the takes takes/N<line>.mp3 where the ad has them)

Made for C20_OMA_DE (2026-12-30): after the polish the editor named four voices in one review (the husband 'ni dovolj jasen in čist', a
shout 'nerealističen, robotski', the trainer 'zelo slab, nekvaliteten', the friend 'zveni moško'). In every one the film stood within
a few Hz of the model's raw voice and of the take: the friend's cast voice lies at 148 Hz in her takes with lines at 124 to 129 Hz in
the film, in a man's range. Beside it read voice_score.py line by line for the same speaker at each stage of the chain (the layers of
cut_layers.py with file@from-to): there no chain moved a speaker by more than 0.2, so more processing was not the answer. Needs
praat-parselmouth (pip)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, parselmouth
SR = 48000
def pcm(f, ss=None, t=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss else []) + (["-t", f"{t:.4f}"] if t else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)
def f0(x):
    if len(x) < SR * .3: return np.nan, 0
    p = parselmouth.Sound(x, SR).to_pitch(time_step=.01, pitch_floor=65, pitch_ceiling=500); v = p.selected_array["frequency"]; v = v[v > 0]
    return (float(np.median(v)), len(v)) if len(v) >= 8 else (np.nan, 0)
voices, phr = sys.argv[1], sys.argv[2]; who = sys.argv[3:]; X, _ = sf.read(voices, dtype="float32", always_2d=True); m = X.mean(1).astype(np.float64); P = json.load(open(phr))
starts = json.load(open("tmp/asm_starts.json")); edl = json.load(open("edl.json"))["clips"]; L = json.load(open("lines.json", encoding="utf-8")); plan = json.load(open("plan.json", encoding="utf-8"))
for w in who:
    rows = []
    for a, b, sp in P:
        if sp != w: continue
        for (f, s0, s1), e in zip(starts, edl):
            if not (s0 <= (a + b) / 2 < s1): continue
            c = os.path.splitext(os.path.basename(f))[0]; k1 = round(e["in"] * 24) / 24; rf = f"tmp/stems/htdemucs/{c}_src/vocals.wav"
            ff, _ = f0(m[int(a * SR):int(b * SR)]); fr = f0(pcm(rf, k1 + a - s0, b - a))[0] if os.path.exists(rf) else np.nan; rows.append((a, c, ff, fr))
    takes = [f0(pcm(f"takes/N{int(n):03d}.mp3"))[0] for n, q in L.items() if q["name"] == w and os.path.exists(f"takes/N{int(n):03d}.mp3")]
    r = np.array([(x[2], x[3]) for x in rows], float)
    print(f"{w}: {len(rows)} lines | pitch in the film {np.nanmedian(r[:, 0]):.0f} Hz ({np.nanpercentile(r[:, 0], 10):.0f} to {np.nanpercentile(r[:, 0], 90):.0f}) | the model's raw voice {np.nanmedian(r[:, 1]):.0f} Hz ({np.nanpercentile(r[:, 1], 10):.0f} to {np.nanpercentile(r[:, 1], 90):.0f}) | recorded takes {np.nanmedian(takes):.0f} Hz ({np.nanmin(takes):.0f} to {np.nanmax(takes):.0f})")
    by = {}
    for a, c, ff, fr in rows: by.setdefault(c, []).append((ff, fr))
    print("   per clip (film / raw Hz): " + ", ".join(f"{c} {np.nanmedian([x[0] for x in v]):.0f}/{np.nanmedian([x[1] for x in v]):.0f}" for c, v in by.items()))
    low = sorted(rows, key=lambda x: (x[2] if x[2] == x[2] else 999))[:5]; print("   lowest lines: " + ", ".join(f"{int(a // 60)}:{a % 60:04.1f} {c} {ff:.0f} Hz" for a, c, ff, fr in low))
