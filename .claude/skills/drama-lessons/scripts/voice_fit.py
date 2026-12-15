#!/usr/bin/env python3
"""Give a generated clip the natural voices of our ElevenLabs take, fitted phrase by phrase to the clip's own speech.

Why (editor, 2026-12-15, C20_TRAKTOR_DE): HappyWan re-performs the reference audio and in quiet rooms its voices sound
robotic. The take is the natural performance; the clip keeps its picture, cuts and room sound (demucs no_vocals stem).
Every phrase of the take (a sentence of a line) is time-stretched to the span in which the clip speaks that phrase and
laid there, so the lips keep their sync at every phrase start and end. The pitch of the take is never changed.

    python3 voice_fit.py <clip_id> <src.mp4> <take.mp3> <first_line> <last_line> [--take2 <file> <first> <last>]
        -> raw/<clip_id>_vf.mp4 and tmp/vf/<clip_id>_fit.json   (then finish_clip.sh on it as usual)

The stretch is held between 0.88 and 1.15 (a harder squeeze loses syllables); a phrase that then does not match its mouth span is printed as NOTE.
Run from the ad folder. Needs demucs, ffmpeg and faster_whisper."""
import difflib, json, os, re, subprocess, sys
import numpy as np
SR = 44100
a = sys.argv[1:]
if len(a) < 5: sys.exit(__doc__)
cid, src, take, first, last = a[0], a[1], a[2], int(a[3]), int(a[4])
extra = (a[6], int(a[7]), int(a[8])) if len(a) >= 9 and a[5] == "--take2" else None
L = json.load(open("lines.json")); norm = lambda s: re.sub(r"[^\wäöüß]", "", s.lower())
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
def load(f, a_=None, b_=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{a_:.3f}", "-to", f"{b_:.3f}"] if a_ is not None else []) + ["-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)
rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
def words(path):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", "tmp/_vf.wav"], check=True)
    seg, _ = model.transcribe("tmp/_vf.wav", language="de", word_timestamps=True)
    return [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
def phrases(f, l):
    out = []                                   # (phrase id, [words]) : a line is split at . ? ! and at "…"
    for n in range(f, l + 1):
        for k, ph in enumerate([p for p in re.split(r"(?<=[.?!…])\s+", L[str(n)]["text"].replace("’", "'")) if norm(p)]):
            out.append((f"{n}.{k}", [norm(x) for x in ph.split() if norm(x)]))
    return out
def spans(ws, phs):
    script = [(pid, w) for pid, wl in phs for w in wl]
    sm = difflib.SequenceMatcher(None, [w for _, w in script], [w for w, _, _ in ws], autojunk=False); sp = {}
    for i, j, k in sm.get_matching_blocks():
        for d in range(k):
            pid = script[i + d][0]; s, e = ws[j + d][1], ws[j + d][2]
            sp[pid] = [min(sp[pid][0], s), max(sp[pid][1], e)] if pid in sp else [s, e]
    return sp
name = os.path.splitext(os.path.basename(src))[0]; sd = f"tmp/stems/out/htdemucs/{name}"
if not os.path.exists(f"{sd}/vocals.wav"):
    os.makedirs("tmp/stems", exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), f"tmp/stems/{name}.wav"], check=True)
    subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems", "vocals", "-o", "tmp/stems/out", f"tmp/stems/{name}.wav"], check=True, capture_output=True)
voc, bed = load(f"{sd}/vocals.wav"), load(f"{sd}/no_vocals.wav"); n = min(len(voc), len(bed)); voc, bed = voc[:n], bed[:n]
phs = phrases(first, last); clip_sp = spans(words(f"{sd}/vocals.wav"), phs)
take_of = {pid: take for pid, _ in phs}; take_sp = spans(words(take), [p for p in phs if not extra or not (extra[1] <= int(p[0].split('.')[0]) <= extra[2])])
if extra:
    ep = [p for p in phs if extra[1] <= int(p[0].split('.')[0]) <= extra[2]]; take_sp.update(spans(words(extra[0]), ep))
    for pid, _ in ep: take_of[pid] = extra[0]
def refine(x, sp, order):
    """word times from the recogniser start late and end early: move each phrase edge out to where the voice really
    starts and stops (20 ms energy, 30 dB under the phrase's own level), at most 0.25 s and never into the neighbour."""
    hop = int(0.02 * SR); e = np.array([rms(x[i:i + hop]) for i in range(0, len(x) - hop, hop)]); out = {}
    ids = [p for p in order if p in sp]
    for q, pid in enumerate(ids):
        s, t = sp[pid]; lo = sp[ids[q - 1]][1] + 0.02 if q else 0.0; hi = sp[ids[q + 1]][0] - 0.02 if q + 1 < len(ids) else len(x) / SR
        i, j = int(s / 0.02), min(len(e) - 1, int(t / 0.02)); thr = max(1e-4, np.percentile(e[i:j + 1], 80) * 10 ** (-30 / 20)) if j > i else 1e-4
        while i > 0 and i * 0.02 > max(lo, s - 0.25) and e[i - 1] > thr: i -= 1
        while j < len(e) - 1 and j * 0.02 < min(hi, t + 0.25) and e[j + 1] > thr: j += 1
        out[pid] = [min(s, i * 0.02), max(t, (j + 1) * 0.02)]
    return out
order = [p for p, _ in phs]
clip_sp = refine(voc, clip_sp, order)
for tf in sorted(set(take_of.values())):
    sub = {p: take_sp[p] for p in order if p in take_sp and take_of[p] == tf}
    take_sp.update(refine(load(tf), sub, order))
# two phrases of one line that the clip speaks without a breath (gap under 0.2 s) are laid as one piece: squeezing the
# first into its own short span while the second has room made "Thomas, bitte." a 0.72 squeeze
merged = []
for pid, wl in phs:
    if merged and pid in clip_sp and pid in take_sp:
        q, qw = merged[-1]
        if q in clip_sp and q in take_sp and q.split('.')[0] == pid.split('.')[0] and take_of[q] == take_of[pid] and clip_sp[pid][0] - clip_sp[q][1] < 0.2 and take_sp[pid][0] - take_sp[q][1] < 0.4:
            clip_sp[q] = [clip_sp[q][0], clip_sp[pid][1]]; take_sp[q] = [take_sp[q][0], take_sp[pid][1]]; merged[-1] = (q, qw + wl); del clip_sp[pid], take_sp[pid]; continue
    merged.append((pid, wl))
phs = merged; order = [p for p, _ in phs]
new = np.zeros(n); keep = np.ones(n); os.makedirs("tmp/vf", exist_ok=True); log = []; PRE, POST = 0.02, 0.04; FMIN, FMAX = 0.88, 1.15
for pid, wl in phs:
    c, t = clip_sp.get(pid), take_sp.get(pid)
    if not c or not t: print(f"WARN phrase {pid} ({' '.join(wl)[:40]}): not found in the {'clip' if not c else 'take'}; the clip's own voice stays there"); continue
    want = (c[1] - c[0]) / (t[1] - t[0]); f = min(FMAX, max(FMIN, want))
    # a voice squeezed harder than FMIN loses syllables ("Kueche" became "Kirche" at 0.74): the phrase starts on the mouth
    # and may run past it, but only up to the next phrase; only then is it squeezed further
    nxt = [clip_sp[q][0] for q in order[order.index(pid) + 1:] if q in clip_sp and q in take_sp][:1]
    room = (nxt[0] - 0.06 if nxt else n / SR - 0.05) - c[0]
    if (t[1] - t[0]) * f > room: f = max(want, room / (t[1] - t[0]))
    if abs(f - want) > 0.02: print(f"NOTE phrase {pid}: mouth span {c[1]-c[0]:.2f} s, voice laid {(t[1]-t[0])*f:.2f} s (stretch {f:.2f} instead of {want:.2f}); look at the mouth")
    if not FMIN - 0.01 <= f <= FMAX + 0.01: print(f"WARN phrase {pid}: stretch {f:.2f}; listen to it")
    seg = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t[0]-PRE):.3f}", "-to", f"{t[1]+POST:.3f}", "-i", take_of[pid], "-vn", "-ac", "1", "-ar", str(SR),
                          "-af", f"rubberband=tempo={1/f:.4f}:formant=preserved", "-f", "f32le", "-"], capture_output=True).stdout
    seg = np.frombuffer(seg, np.float32).astype(np.float64); i0 = max(0, int((c[0] - PRE * f) * SR)); Ls = min(len(seg), n - i0); seg = seg[:Ls].copy()
    k = int(0.015 * SR); seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
    ref = voc[int(c[0] * SR):int(c[1] * SR)]; body = seg[int(PRE * f * SR):int(PRE * f * SR) + len(ref)]
    seg *= min(4.0, max(0.25, rms(ref) / rms(body)))
    new[i0:i0 + Ls] += seg; log.append({"phrase": pid, "clip": [round(c[0], 2), round(c[1], 2)], "take": [round(t[0], 2), round(t[1], 2)], "stretch": round(f, 3)})
    j0, j1 = max(0, int((c[0] - 0.35) * SR)), min(n, int((max(c[1], c[0] + (t[1] - t[0]) * f) + 0.35) * SR)); keep[j0:j1] = 0     # the clip's own voice goes wherever a phrase is laid
k = int(0.05 * SR); keep = np.convolve(keep, np.ones(k) / k, "same")
out = bed + new + voc * keep
json.dump(log, open(f"tmp/vf/{cid}_fit.json", "w"), indent=1)
dst = f"raw/{cid}_vf.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-i", src, "-map", "1:v", "-map", "0:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", dst], input=out.tobytes(), check=True)
fs = [x["stretch"] for x in log]
print(f"{dst}: {len(log)} of {len(phs)} phrases laid from the take, stretch {min(fs):.2f} to {max(fs):.2f}; picture, cuts and room sound unchanged")
