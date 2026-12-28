"""Only for an ad still made with ElevenLabs takes (R16, L640, L641). Lay our ElevenLabs take UNTOUCHED on a HappyWan clip and move the PICTURE to it (editor, C20: the voice is never
stretched and none of the clip's own sound is kept; L306).

    python3 picture_fit.py <clip_id> <raw.mp4> <take_id> <take_first_line> <first> <last> [--vo]

Run in the ad folder. <take_id> is takes/<take_id>.mp3 with takes/<take_id>.json (ElevenLabs voice segments, one per
line, counted from <take_first_line>). The clip's own speech is used only to find where each phrase is spoken on the
picture. Every line of the take is laid whole and unchanged (its breaths, laughs and inner pauses stay). The picture is
retimed piece by piece so each phrase's mouth sits under its words: a phrase between 0.80 and 1.25 of its speed, a pause
inside a line between 0.4 and 2.5 (plus up to 0.3 s of held frames); a phrase is cut at every pause over 0.25 s; pauses between lines stay at normal speed (longer only when a line's breath needs
room). Frames are repeated or dropped, never blended. Writes raw/<clip_id>_pf.mp4 (voice only, no room sound: room tone
and effects are added in the edit) and tmp/pf/<clip_id>.json (where every line now starts and ends, and each piece's
speed). --vo: the clip is voice-over (no mouths): the lines are laid from 0.3 s with the take's own gaps and the picture
is not retimed. With --vo, --lead=<s> and --gap=<s> move the first line and the pause between lines (0.3 and 0.25 s by
default) when the narration must end well before the picture does.
WARN lines name a phrase that stays more than 0.12 s off its mouth: look at it before showing the clip."""
import difflib, json, os, re, subprocess, sys
import numpy as np
SR = 44100
a = [x for x in sys.argv[1:] if not x.startswith("--")]; VO = "--vo" in sys.argv
OPT = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--") and "=" in x)
VO_LEAD, VO_GAP = float(OPT.get("lead", 0.3)), float(OPT.get("gap", 0.25))   # --vo only: where the first line starts, the pause between lines
if len(a) < 6: sys.exit(__doc__)
cid, src, tid, tfirst, first, last = a[0], a[1], a[2], int(a[3]), int(a[4]), int(a[5])
take = f"takes/{tid}.mp3"; segs = {tfirst + s["dialogue_input_index"]: (s["start_time_seconds"], s["end_time_seconds"]) for s in json.load(open(f"takes/{tid}.json"))["voice_segments"]}
L = json.load(open("lines.json")); norm = lambda s: re.sub(r"[^\wäöüß]", "", s.lower())
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)
rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
def words(path):
    os.makedirs("tmp/pf", exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", "tmp/pf/_w.wav"], check=True)
    seg, _ = model.transcribe("tmp/pf/_w.wav", language="de", word_timestamps=True)
    return [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
def phrases(f, l):
    out = []
    for n in range(f, l + 1):
        for k, ph in enumerate([p for p in re.split(r"(?<=[.?!…])\s+", L[str(n)]["text"].replace("’", "'")) if norm(p)]):
            out.append((f"{n}.{k}", [norm(x) for x in ph.split() if norm(x)]))
    return out
def wspans(ws, phs):
    """{phrase id: {word index in the phrase: (start, end)}} for every script word the recogniser heard"""
    script = [(pid, k, w) for pid, wl in phs for k, w in enumerate(wl)]
    sm = difflib.SequenceMatcher(None, [w for _, _, w in script], [w for w, _, _ in ws], autojunk=False); sp = {}
    for i, j, k in sm.get_matching_blocks():
        for d in range(k): sp.setdefault(script[i + d][0], {})[script[i + d][1]] = (ws[j + d][1], ws[j + d][2])
    return sp
def split(cw, tw, phs):
    """a phrase is cut where the voice or the picture pauses over 0.25 s between two words (a comma, a [pause]): each part
    gets its own place on the picture, so a pause the take makes and the clip does not is not smeared over the mouth"""
    csp, tsp, order = {}, {}, []
    for pid, wl in phs:
        c, t = cw.get(pid, {}), tw.get(pid, {}); com = sorted(set(c) & set(t)); groups = []
        for i in com:
            if groups and t[i][0] - t[groups[-1][-1]][1] <= 0.25 and c[i][0] - c[groups[-1][-1]][1] <= 0.25: groups[-1].append(i)
            else: groups.append([i])
        for g, idx in enumerate(groups):
            q = pid + "abcdefgh"[g] if len(groups) > 1 else pid; order.append(q)
            csp[q] = [c[idx[0]][0], c[idx[-1]][1]]; tsp[q] = [t[idx[0]][0], t[idx[-1]][1]]
    return csp, tsp, order
def refine(x, sp, order, lim=None):
    """recogniser word times start late and end early: move each phrase edge out to where the voice really starts and
    stops (20 ms energy, 30 dB under the phrase's own level), at most 0.25 s and never into the neighbour."""
    hop = int(0.02 * SR); e = np.array([rms(x[i:i + hop]) for i in range(0, len(x) - hop, hop)]); out = {}
    ids = [p for p in order if p in sp]
    for q, pid in enumerate(ids):
        s, t = sp[pid]; lo = sp[ids[q - 1]][1] + 0.02 if q else 0.0; hi = sp[ids[q + 1]][0] - 0.02 if q + 1 < len(ids) else len(x) / SR
        if lim and pid in lim: lo, hi = max(lo, lim[pid][0]), min(hi, lim[pid][1])
        i, j = int(s / 0.02), min(len(e) - 1, int(t / 0.02)); thr = max(1e-4, np.percentile(e[i:j + 1], 80) * 10 ** (-30 / 20)) if j > i else 1e-4
        while i > 0 and i * 0.02 > max(lo, s - 0.25) and e[i - 1] > thr: i -= 1
        while j < len(e) - 1 and j * 0.02 < min(hi, t + 0.25) and e[j + 1] > thr: j += 1
        out[pid] = [min(s, i * 0.02), max(t, (j + 1) * 0.02)]
    return out
phs = phrases(first, last); tk = load(take)
tw = wspans([w for w in words(take) if segs[first][0] - 0.3 <= w[1] <= segs[last][1] + 0.3], phs)
def piece(n):
    """the whole line as ElevenLabs spoke it: its segment, without the digital silence at both ends (40 ms guard)"""
    s, e = segs[n]; x = tk[int(s * SR):int(e * SR)]; hop = int(0.01 * SR)
    en = np.array([rms(x[i:i + hop]) for i in range(0, max(1, len(x) - hop), hop)]); on = np.where(en > max(en.max() * 10 ** (-45 / 20), 2e-4))[0]
    if not len(on): return s, e
    return max(s, s + on[0] * 0.01 - 0.04), min(e, s + (on[-1] + 1) * 0.01 + 0.06)
cap = None
import cv2
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); W, H = int(cap.get(3)), int(cap.get(4)); dur = nf / fps
log = {"clip": cid, "take": tid, "lines": {}, "pieces": []}; audio_at = []       # (out time, take a, take b, line)
anch = [(0.0, 0.0)]                                                              # (clip time, out time), monotone
if VO:
    # ElevenLabs' segment ends are not always the line's ends (C20, S08: the segment of line 36 stopped after "Wochen"
    # and the rest of the line was cut). Each line is taken from its own words in the whole take, out to the silence
    # on both sides; a line whose words are not all found gets a WARN.
    allph = phrases(tfirst, tfirst + len(segs) - 1); aw = wspans(words(take), allph)
    ln = lambda pid: int(pid.split(".")[0]); hop = int(0.01 * SR)
    en = np.array([rms(tk[i:i + hop]) for i in range(0, max(1, len(tk) - hop), hop)]); thr = max(en.max() * 10 ** (-45 / 20), 2e-4)
    span = {n: (min(s for p, d in aw.items() if ln(p) == n for s, _ in d.values()), max(e for p, d in aw.items() if ln(p) == n for _, e in d.values())) for n in {ln(p) for p in aw}}
    def vo_piece(n):
        A, B = piece(n); want = sum(len(wl) for p, wl in allph if ln(p) == n); got = sum(len(d) for p, d in aw.items() if ln(p) == n)
        if got < want: print(f"WARN {cid}: line {n}: {got} of {want} words found in the take; listen to tmp/pf/{cid}.wav against the script")
        if n not in span: return A, B
        a, b = span[n]; lo = max([span[m][1] for m in span if m < n] + [0.0]); hi = min([span[m][0] for m in span if m > n] + [len(tk) / SR])
        i = int(a / 0.01); j = int(b / 0.01)
        while i > 0 and i * 0.01 > lo + 0.05 and en[max(0, i - 8):i].max() > thr: i -= 1          # back to 80 ms of silence
        while j < len(en) - 1 and j * 0.01 < hi - 0.05 and en[j:j + 8].max() > thr: j += 1         # on to 80 ms of silence
        a2, b2 = max(lo, i * 0.01 - 0.04), min(hi, j * 0.01 + 0.06)
        if a2 < A - 0.12 or b2 > B + 0.12: print(f"NOTE {cid}: line {n}: the take's segment is {A:.2f}-{B:.2f} s, the spoken line is {a2:.2f}-{b2:.2f} s; the spoken line is laid")
        return min(A, a2) if A > lo else a2, b2 if b2 > B + 0.12 or B > hi else max(B, b2)
    t = VO_LEAD
    for n in range(first, last + 1):
        A, B = vo_piece(n); audio_at.append((t, A, B, n)); log["lines"][n] = [round(t, 2), round(t + B - A, 2)]; t += (B - A) + (VO_GAP if n < last else 0)
    if t > dur - 0.2: print(f"WARN {cid}: the voice-over is {t:.1f} s, the picture {dur:.1f} s: the edit needs more picture")
    anch.append((dur, dur))
else:
    name = os.path.splitext(os.path.basename(src))[0]; sd = f"tmp/stems/out/htdemucs/{name}"
    if not os.path.exists(f"{sd}/vocals.wav"):
        os.makedirs("tmp/stems", exist_ok=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), f"tmp/stems/{name}.wav"], check=True)
        subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems", "vocals", "-o", "tmp/stems/out", f"tmp/stems/{name}.wav"], check=True, capture_output=True)
    voc = load(f"{sd}/vocals.wav"); clip_sp, take_sp, order = split(wspans(words(f"{sd}/vocals.wav"), phs), tw, phs)
    clip_sp = refine(voc, clip_sp, order); take_sp = refine(tk, take_sp, order, {p: segs[int(p.split('.')[0])] for p in order})
    cpos, opos, aend = 0.0, 0.0, 0.0                                             # clip cursor, out cursor, end of the last laid line
    for n in range(first, last + 1):
        ids = [p for p in order if int(p.split('.')[0]) == n and p in clip_sp and p in take_sp]
        A, B = piece(n)
        if not ids:
            print(f"WARN line {n} ({L[str(n)]['text'][:40]}): not found in the clip's speech; laid right after the previous line, look at it")
            t = max(aend + 0.15, opos); audio_at.append((t, A, B, n)); aend = t + B - A; log["lines"][n] = [round(t, 2), round(aend, 2)]; continue
        c0 = clip_sp[ids[0]][0]; lead = max(0.0, take_sp[ids[0]][0] - A)        # breath or laugh before the first word
        gap = max(c0 - cpos, 0.0); need = max(0.0, aend - opos) + lead + 0.05
        gout = max(gap, need) if gap > 0.02 else need                           # the pause between lines: normal speed, longer only for the breath
        if gout > gap + 0.02: log["pieces"].append({"what": f"pause before line {n}", "clip": [round(cpos, 2), round(c0, 2)], "speed": round(gap / gout, 2) if gout else 1})
        anch.append((c0, opos + gout)); opos += gout; cpos = c0
        t0 = opos - lead; audio_at.append((t0, A, B, n)); aend = t0 + (B - A); log["lines"][n] = [round(t0, 2), round(aend, 2)]
        err = 0.0                                                               # picture minus voice, at the start of the next piece
        for q, pid in enumerate(ids):
            (cs, ce), (ts, te) = clip_sp[pid], take_sp[pid]
            if q:                                                               # the pause inside the line: the take dictates its length
                pts, pcs = take_sp[ids[q - 1]][1], clip_sp[ids[q - 1]][1]; da, dc = max(ts - pts, 0.0), max(cs - pcs, 0.0)
                if dc > 0.01:
                    wantd = max(da - err, 0.02); act = min(max(wantd, dc / 2.5), dc / 0.4 + 0.3); sp_ = dc / act   # up to 0.3 s of held frames in the pause
                    anch.append((cs, opos + act)); opos += act; err += act - da; cpos = cs
                    if abs(sp_ - 1) > 0.02: log["pieces"].append({"what": f"pause inside {pid}", "clip": [round(pcs, 2), round(cs, 2)], "speed": round(sp_, 2)})
                else: err -= da                                                 # no pause on the picture: the voice's pause has no picture of its own
            da, dc = te - ts, ce - cs; want = dc / max(da - err, 0.05); sp_ = min(1.25, max(0.80, want)); act = dc / sp_
            if abs(err) > 0.12: print(f"WARN phrase {pid}: the mouth starts {abs(err):.2f} s {'after' if err > 0 else 'before'} the voice; look at it")
            anch.append((ce, opos + act)); opos += act; cpos = ce; err += act - da
            log["pieces"].append({"what": f"phrase {pid}", "clip": [round(cs, 2), round(ce, 2)], "voice": round(da, 2), "speed": round(sp_, 2), "off_at_end": round(err, 2)})
            if abs(want - sp_) > 0.03: print(f"NOTE phrase {pid}: picture {dc:.2f} s, voice {da:.2f} s, picture speed held at {sp_:.2f}; mouth ends {abs(err):.2f} s {'after' if err > 0 else 'before'} the voice")
    tail = dur - cpos; need = max(0.0, aend - opos) + 0.3
    anch.append((dur, opos + max(tail, need)))
# picture: every output frame takes the nearest source frame of the piecewise map
cx = np.array([p[0] for p in anch]); ox = np.array([p[1] for p in anch]); total = float(ox[-1]); n_out = int(round(total * fps))
srcf = np.clip(np.round(np.interp((np.arange(n_out) + 0.5) / fps, ox, cx) * fps - 0.5).astype(int), 0, nf - 1); srcf = np.maximum.accumulate(srcf)
out_a = np.zeros(int(total * SR) + SR)
for t0, A, B, n in audio_at:
    x = tk[int(A * SR):int(B * SR)].copy(); k = min(int(0.008 * SR), len(x) // 4); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    i0 = max(0, int(t0 * SR)); out_a[i0:i0 + len(x)] += x[:len(out_a) - i0]
out_a = out_a[:int(total * SR)]; os.makedirs("tmp/pf", exist_ok=True)
import soundfile as sf
sf.write(f"tmp/pf/{cid}.wav", out_a, SR, subtype="PCM_24")
dst = f"raw/{cid}_pf.mp4"
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", f"tmp/pf/{cid}.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-shortest", dst], stdin=subprocess.PIPE)
cur, frame = -1, None
for k in srcf:
    while cur < k:
        ok, fr = cap.read(); cur += 1
        if ok: frame = fr
    enc.stdin.write(frame.tobytes())
enc.stdin.close(); enc.wait()
log["anchors"] = [[round(c, 3), round(o, 3)] for c, o in anch]; log["duration"] = round(total, 2)
json.dump(log, open(f"tmp/pf/{cid}.json", "w"), indent=1)
sp_all = [p["speed"] for p in log["pieces"] if p["what"].startswith("phrase")]
print(f"{dst}: {total:.2f} s (picture was {dur:.2f} s), {len(audio_at)} line(s) laid untouched" + (f", picture speed in phrases {min(sp_all):.2f} to {max(sp_all):.2f}" if sp_all else ", voice-over, picture not retimed"))
