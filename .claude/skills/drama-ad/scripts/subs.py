"""Burn TV-drama style subtitles into a scene clip.
Words come from the SCRIPT (lines.json), timing comes from the clip's own audio (whisper word timestamps
aligned to the script words). Style follows Netflix timed-text rules: max 42 chars per line, max 2 lines,
bottom-heavy line breaks, ellipsis character attached to the word, min 5/6 s, max 7 s, 2-frame gap.
Position: just under the lowest visible mouth (3% gap), never higher than 66% of frame height, never lower than 84%.
usage: python3 subs.py clip.mp4 first_line last_line out.mp4
"""
import json, re, subprocess, sys, numpy as np
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
from common import lines, nw, LANG, FONT_DIR

clip, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
META = lines()

def clean(t):
    """script text in subtitle punctuation: ellipsis attached, no stage directions"""
    t = re.sub(r"\(.*?\)\s*", "", t).strip()
    t = t.replace("...", "…")
    t = re.sub(r"\s+…$", "…", t)          # 'Dame …' -> 'Dame…'
    t = re.sub(r"^…\s+", "…", t)          # '… den' -> '…den'
    t = t.replace(" — ", ", ").replace("—", ", ").replace(" – ", ", ").replace("–", ", ")   # no long dashes on screen
    return t

def split2(t, maxc=42):
    if len(t) <= maxc: return [t]
    words = t.split(); best = None
    for i in range(1, len(words)):
        l1, l2 = " ".join(words[:i]), " ".join(words[i:])
        if len(l1) > maxc or len(l2) > maxc: continue
        score = abs(len(l1) - len(l2)) + (0 if len(l2) >= len(l1) else 4)   # prefer bottom-heavy
        score -= (25 if l1[-1] in ".?!…" else 8 if l1[-1] in ",:" else 0)                            # break after punctuation
        if best is None or score < best[0]: best = (score, l1, l2)
    return [best[1], best[2]] if best else [t]

# 1. transcribe the clip's own audio with word timestamps
m = WhisperModel('small', device='cpu', compute_type='int8')
aud = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vn', '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'],
                                   capture_output=True).stdout, np.float32)
segs, _ = m.transcribe(aud, language=LANG, beam_size=5, word_timestamps=True, condition_on_previous_text=False)
W = [(nw(w.word), w.start, w.end) for s in segs for w in s.words if nw(w.word)]

# 2. align script words to heard words; long lines are split into subtitle chunks (max 2 lines of 42)
def chunks_of(t, maxc=42):
    """split a cleaned line into chunks that each fit on max 2 lines, preferring sentence/comma breaks"""
    sents = re.split(r'(?<=[.?!…])\s+', t)
    if len(sents) > 1:                    # one chunk per sentence; re-merged later if spoken without a pause
        return [c for x in sents for c in chunks_of(x, maxc)]
    if len(split2(t, maxc)) <= 2 and all(len(x) <= maxc for x in split2(t, maxc)): return [t]
    parts = [t]
    if len(parts) == 1: parts = re.split(r'(?<=,)\s+', t)
    if len(parts) == 1:
        w = t.split(); h = len(w) // 2; parts = [" ".join(w[:h]), " ".join(w[h:])]
    out, cur = [], ""
    for p in parts:
        cand = (cur + " " + p).strip()
        if cur and not all(len(x) <= maxc for x in split2(cand, maxc)) or len(split2(cand, maxc)) > 2 or (cur and len(cand) > 2 * maxc):
            out.append(cur); cur = p
        else: cur = cand
    if cur: out.append(cur)
    res = []
    for c in out: res += [c] if c == t else chunks_of(c, maxc)
    return res
sw, owner, cid = [], [], []
CH = []                                   # (line, chunk text)
for n in range(a, b + 1):
    for c in chunks_of(clean(META[n]['text'])):
        CH.append((n, c))
        for w in c.split():
            x = nw(w)
            if x: sw.append(x); owner.append(n); cid.append(len(CH) - 1)
sm = SequenceMatcher(None, sw, [w[0] for w in W], autojunk=False)
match = {}
for blk in sm.get_matching_blocks():
    for k in range(blk.size): match[blk.a + k] = blk.b + k
events = []
for ci, (n, c) in enumerate(CH):
    idx = [i for i, o in enumerate(cid) if o == ci]
    hit = [match[i] for i in idx if i in match]
    if not hit:
        print("WARNING: chunk not heard, timing interpolated:", c); events.append([ci, None, None]); continue
    events.append([ci, W[min(hit)][1], W[max(hit)][2]])
for i, e in enumerate(events):
    if e[1] is None:
        prev_end = events[i - 1][2] if i else 0.0
        nxt = next((x[1] for x in events[i + 1:] if x[1] is not None), prev_end + 1.5)
        e[1], e[2] = prev_end + 0.15, max(prev_end + 1.0, nxt - 0.15)

# merge neighbouring chunks of the same line when spoken without a real pause and they still fit 2 lines
def fits(t): return all(len(x) <= 42 for x in split2(t)) and len(split2(t)) <= 2
i = 0
while i < len(events) - 1:
    (c1, s1, e1), (c2, s2, e2) = events[i], events[i + 1]
    (n1, t1), (n2, t2) = CH[c1], CH[c2]
    if n1 == n2 and s2 - e1 < 0.45 and fits(t1 + " " + t2):
        CH.append((n1, t1 + " " + t2)); events[i] = [len(CH) - 1, s1, e2]; del events[i + 1]
    else: i += 1

# 3. timing rules
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip],
                           capture_output=True, text=True).stdout)
GAP = 2 / 24
for i, e in enumerate(events):
    nxt = events[i + 1][1] if i + 1 < len(events) else dur
    e[1] = max(0.0, e[1] - 0.05)                       # appear just before the first syllable
    e[2] = min(e[2] + 0.35, nxt - GAP, dur)            # linger a little after the last word
    if e[2] - e[1] < 5 / 6: e[2] = min(e[1] + 5 / 6, nxt - GAP, dur)
    e[2] = min(e[2], e[1] + 7.0)

# 4. write ASS (positioned for 1080x1920 canvas, scales to any 9:16 size)
def ts(t):
    h = int(t // 3600); m_ = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m_:02d}:{s:05.2f}"
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TV,Inter Medium,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,90,90,630,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# 5. placement: every subtitle sits just below the lowest visible mouth
from mouthpos import lowest_mouth
H = 1920; LINE = 66; GAP_BELOW_MOUTH = 0.03 * H; SAFE_BOTTOM = 0.84 * H; DEFAULT_BOTTOM = 0.66 * H   # never lower than needed: right under the mouth, about two thirds down in wide shots
def place(m, nlines):
    need = (m * H + GAP_BELOW_MOUTH + LINE * nlines + 10) if m is not None else DEFAULT_BOTTOM
    return min(SAFE_BOTTOM, max(DEFAULT_BOTTOM, need)), need <= SAFE_BOTTOM + 1
def emit(s, e, lines, y):
    global ass
    pos = "{" + chr(92) + f"an2{chr(92)}pos(540,{int(y)})" + "}"
    ass += f"Dialogue: 0,{ts(s)},{ts(e)},TV,,0,0,0,,{pos}{(chr(92)+'N').join(lines)}\n"
for ci, s, e in events:
    n, txt = CH[ci]
    lines = split2(txt)
    m = lowest_mouth(clip, s, e)
    y, ok = place(m, len(lines))
    if not ok and len(lines) == 2:                 # no room for two lines below the mouth: two timed one-liners
        tot = len(lines[0]) + len(lines[1]); mid = s + (e - s) * len(lines[0]) / tot
        for (a_, b_, l) in ((s, mid - GAP / 2, lines[0]), (mid + GAP / 2, e, lines[1])):
            y1, ok1 = place(lowest_mouth(clip, a_, b_), 1)
            if not ok1: print(f"  NOTE: mouth too low for line {n}, subtitle placed at the floor, check the frame and note it in the report")
            emit(a_, b_, [l], y1); print(f"{a_:6.2f}-{b_:6.2f}  {META[n]['name']:8s} {l}  [y={y1/H:.0%}]")
        continue
    if not ok: print(f"  NOTE: mouth too low for line {n}, subtitle placed at the floor, check the frame and note it in the report")
    emit(s, e, lines, y)
    print(f"{s:6.2f}-{e:6.2f}  {META[n]['name']:8s} {' / '.join(lines)}  [y={y/H:.0%}]")
open(out + '.ass', 'w').write(ass)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-vf', f"ass={out}.ass:fontsdir={FONT_DIR}",
                '-c:a', 'copy', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', out], check=True)
