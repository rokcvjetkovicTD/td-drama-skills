"""Builds a narrator block (voice-over over silent pictures) as clips/VO.mp4. Run from the ad folder: python3 vo_block.py tmp/vo_edl.json
tmp/vo_edl.json: {"take": "takes/VO.mp3", "first": 57, "last": 73, "length": 78.0,
                  "shots": [[file, in_s, out_s], ...]}   picture only, played in this order, cut to whole frames at 24 fps
Picture: each shot is cut frame-exact from its un-subtitled file (480x854, 24 fps); the last shot is cut or its last
frame held so the block lasts exactly "length". Sound: the narrator's voice, since 2026-12-28 the cleaned sound of its HappyWan voice clip (L641; before, the dry
ElevenLabs take, L275, L290): high-pass 70 Hz, +1.5 dB at
3 kHz, light compression, -16 LUFS like the dialogue clips; nothing else (music and effects come in the edit).
Subtitles: TV style like the dialogue clips, one or two lines of at most 840 px, timed on the take's own character
times (takes/VO.json), ending two frames before the next caption. Writes tmp/VO_pic.mp4, tmp/VO_tv.ass, clips/VO.mp4
and prints the shot list with its times in the block."""
import json, os, re, subprocess, sys
from PIL import ImageFont

edl = json.load(open(sys.argv[1]))
SK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = f"{SK}/drama-ad/assets/fonts"
font = ImageFont.truetype(next(os.path.join(FONTS, f) for f in os.listdir(FONTS) if "Inter" in f and "Medium" in f), 54)
W = lambda t: font.getlength(t)
FPS = 24
run = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)

# ---- picture
os.makedirs("tmp/vo", exist_ok=True)
parts, pos, total = [], 0, round(edl["length"] * FPS)
for i, (f, a, b) in enumerate(edl["shots"]):
    fa, fb = round(a * FPS), round(b * FPS)
    n = fb - fa
    if i == len(edl["shots"]) - 1: n = total - pos
    out = f"tmp/vo/p{i:02d}.mp4"
    run("-i", f, "-vf", f"fps={FPS},scale=480:854,trim=start_frame={fa}:end_frame={fa + min(n, fb - fa)},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={max(0, n - (fb - fa)) / FPS}",
        "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "12", "-bf", "0", "-pix_fmt", "yuv420p", out)
    print(f"  {pos / FPS:6.2f}-{(pos + n) / FPS:6.2f}  {os.path.basename(f):22s} {a:5.2f}-{a + n / FPS:5.2f}")
    parts.append(out); pos += n
open("tmp/vo/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
run("-f", "concat", "-safe", "0", "-i", "tmp/vo/list.txt", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), "tmp/VO_pic.mp4")

# ---- sound
run("-i", edl["take"], "-af", "highpass=f=70,equalizer=f=3000:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1,loudnorm=I=-16:TP=-1.5:LRA=7,apad",
    "-t", f"{edl['length']}", "-ar", "48000", "-ac", "2", "tmp/VO_dry.wav")

# ---- subtitles from the take's character times
al = json.load(open(edl["take"].replace(".mp3", ".json")))["alignment"]
ch, cs, ce = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
words, cur, depth = [], None, 0          # words outside the [direction] tags, each with start and end
for c, s, e in zip(ch, cs, ce):
    if c == "[": depth += 1; cur = None; continue
    if c == "]": depth -= 1; cur = None; continue
    if depth: continue
    if c.isspace(): cur = None; continue
    if cur is None: cur = [c, s, e]; words.append(cur)
    else: cur[0] += c; cur[2] = e
lines = json.load(open("lines.json")); spoken = json.load(open("spoken.json"))
caps, wi = [], 0
for n in range(edl["first"], edl["last"] + 1):
    # the take speaks the 'spoken' wording (numbers written out); the caption shows the script text.
    # A caption's times are read off the take at the same fraction of the line's letters.
    sp = re.sub(r"\[[^\]]*\]", "", spoken[str(n)]).split()
    lw = words[wi:wi + len(sp)]; wi += len(sp)
    if re.sub(r"\W", "", lw[0][0]).lower() != re.sub(r"\W", "", sp[0]).lower() or re.sub(r"\W", "", lw[-1][0]).lower() != re.sub(r"\W", "", sp[-1]).lower():
        sys.exit(f"line {n}: the take's words do not match the spoken text: {[w[0] for w in lw]}")
    cum, tot = [], sum(len(w[0]) for w in lw); acc = 0
    for w in lw: cum.append((acc / tot, (acc + len(w[0])) / tot, w[1], w[2])); acc += len(w[0])
    def t_at(f, end=False):
        for f0, f1, t0, t1 in cum:
            if f <= f1 + 1e-9:
                if end and abs(f - f0) < 1e-6 and cum.index((f0, f1, t0, t1)): return cum[cum.index((f0, f1, t0, t1)) - 1][3]
                return t0 if f <= f0 + 1e-6 else (t1 if f >= f1 - 1e-6 else t0 + (t1 - t0) * (f - f0) / (f1 - f0))
        return cum[-1][3]
    toks = lines[str(n)]["text"].split(); C = sum(len(t) for t in toks)
    # Sentence by sentence (2026-12-29): the script's letters and the spoken letters differ where a number or a name is written out
    # ("500.000" against "fünfhunderttausend", "2.0" against "Two Point Oh"), so a fraction of the whole line put the next sentence's caption
    # into the sentence before it, and further off the longer the pause between them (C20_OMA_DE line 79: 1.6 s early). When both
    # wordings have the same number of sentences, each caption is timed inside its own sentence.
    def _sents(seq, key):
        out, cur_ = [], []
        for q in seq:
            cur_.append(q)
            if key(q)[-1:] in ".?!": out.append(cur_); cur_ = []
        if cur_: out.append(cur_)
        return out
    ss, sw = _sents(toks, lambda t: t), _sents(lw, lambda w: w[0])
    if len(ss) == len(sw) and len(ss) > 1:
        edges, acc = [], 0
        for g in ss: edges.append((acc, acc + sum(len(t) for t in g))); acc = edges[-1][1]
        cums = []
        for g in sw:
            tot_, acc_, c_ = sum(len(w[0]) for w in g), 0, []
            for w in g: c_.append((acc_ / tot_, (acc_ + len(w[0])) / tot_, w[1], w[2])); acc_ += len(w[0])
            cums.append(c_)
        def t_at(f, end=False):
            pos_ = f * C
            k = next((i for i, (e0, e1) in enumerate(edges) if pos_ < e1 - 1e-6 or (end and pos_ <= e1 + 1e-6)), len(edges) - 1)
            if end and abs(pos_ - edges[k][0]) < 1e-6 and k: k -= 1
            e0, e1 = edges[k]; q = min(1.0, max(0.0, (pos_ - e0) / (e1 - e0))); c_ = cums[k]
            for f0, f1, t0, t1 in c_:
                if q <= f1 + 1e-9:
                    if end and abs(q - f0) < 1e-6 and c_.index((f0, f1, t0, t1)): return c_[c_.index((f0, f1, t0, t1)) - 1][3]
                    return t0 if q <= f0 + 1e-6 else (t1 if q >= f1 - 1e-6 else t0 + (t1 - t0) * (q - f0) / (f1 - f0))
            return c_[-1][3]
    chunks, chunk = [], []
    for t in toks:
        trial = chunk + [t]
        fits2 = any(W(" ".join(trial[:k])) <= 840 and W(" ".join(trial[k:])) <= 840 for k in range(0, len(trial)))
        if chunk and (not fits2 or len(" ".join(trial)) > 58): chunks.append(chunk); chunk = []
        chunk.append(t)
        if t[-1] in ".?!" or (t[-1] == "," and len(" ".join(chunk)) > 34): chunks.append(chunk); chunk = []
    if chunk: chunks.append(chunk)
    if len(chunks) > 1 and len(chunks[-1]) == 1:      # no orphan word as its own caption
        chunks[-2].append(chunks[-1][0]) if W(" ".join(chunks[-2] + chunks[-1])) <= 1500 else None
        if len(chunks[-1]) == 1 and chunks[-1][0] in chunks[-2]: chunks.pop()
    done = 0
    for txt in chunks:
        f0 = done / C; done += sum(len(t) for t in txt); f1 = done / C
        best = None
        if W(" ".join(txt)) > 840:
            for k in range(1, len(txt)):
                a_, b_ = " ".join(txt[:k]), " ".join(txt[k:])
                if W(a_) <= 840 and W(b_) <= 840:
                    sc = abs(W(a_) - W(b_)) - (150 if txt[k - 1][-1] in ",.;:" else 0)
                    if best is None or sc < best[0]: best = (sc, a_ + "\\N" + b_)
        caps.append([t_at(f0), t_at(f1, end=True), best[1] if best else " ".join(txt)])
for a_, b_ in zip(caps, caps[1:]):
    a_[1] = min(a_[1] + 0.25, b_[0] - 0.08)
caps[-1][1] = min(caps[-1][1] + 0.4, edl["length"] - 0.1)
if os.path.exists("tmp/VO_tv.ass"): os.replace("tmp/VO_tv.ass", "tmp/VO_tv_prev.ass")   # so glob above never picks its own output first next time
fmt = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
import glob
head = open(sorted(glob.glob("tmp/*_tv.ass"))[0], encoding="utf-8").read().split("[Events]")[0] + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
open("tmp/VO_tv.ass", "w", encoding="utf-8").write(head + "".join(
    f"Dialogue: 0,{fmt(max(0, a_ - 0.04))},{fmt(b_)},TV,,0,0,0,,{{\\an2\\pos(540,{edl.get('y', 1300)})}}{t}\n" for a_, b_, t in caps))
for a_, b_, t in caps: print(f"  {a_:6.2f}-{b_:6.2f}  {t}")

# ---- mux
run("-i", "tmp/VO_pic.mp4", "-i", "tmp/VO_dry.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{edl['length']}", "tmp/VO_TV.mp4")
run("-i", "tmp/VO_TV.mp4", "-vf", f"ass=tmp/VO_tv.ass:fontsdir={FONTS}", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "copy", "clips/VO.mp4")
print(f"clips/VO.mp4: {edl['length']} s, {len(edl['shots'])} shots, {len(caps)} captions")
