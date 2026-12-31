"""TV-style subtitles (the team's style) retimed to the words spoken in the clip, inside 1:1 and fitted to the width.

Why (editor, 2026-12-15, C20_NAN_EN: 'podnapise menjaj z tv style kot za ostale realisticne drame'): realistic dramas
keep the team's TV subtitles, but drama-ad's subs.py lets a row start seconds before its words (the rows follow each
other without gaps, L249) and puts some rows under the 1:1 crop (R25), and a long row can run out of the frame (L305).

Run from the ad folder AFTER drama-ad's finish_clip.sh made clips/<id>.mp4:
    python3 subs_tv.py <clip_id> [--fresh]
    python3 subs_tv.py <clip_id> --burn      burn tmp/<id>_tv.ass after a correction by hand
    python3 subs_tv.py <clip_id> --dry       print the captions only (compare with tmp/<id>_tv.ass), write nothing
It reads the rows subs.py wrote (tmp/<id>_subs_full.mp4.ass: script words, TV style, each with its height under the
mouth), finds each row's words in the clip (faster-whisper medium on the un-subtitled tmp/<id>_TV.mp4, cached in
tmp/words/<id>.json; --fresh redoes it) and sets its start to where the voice really starts (the level of the clip's
sound, because a recogniser stretches a word that follows a pause) and its end 0.25 s after its last word. A row lower
than the 1:1 crop moves up to y 1467. A row wider than 840 px (Inter Medium at the style's size, measured) is split into
two lines, or into two captions timed on their own words when two lines are not enough; a number such as 2.0 or
500,000 is never split. A caption whose tail would cross a picture cut by up to 0.6 s ends two frames before the
cut, so it never sits on the next person. Writes tmp/<id>_tv.ass, burns it on tmp/<id>_TV.mp4 and cuts clips/<id>.mp4 to its length.
Prints every caption with its times; then run subs_11_check.py <clip_id> tmp/<id>_tv.ass."""
import json, os, re, subprocess, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
from difflib import SequenceMatcher
from PIL import ImageFont

cid = sys.argv[1]; fresh = "--fresh" in sys.argv
ass_in, tv, clip = f"tmp/{cid}_subs_full.mp4.ass", f"tmp/{cid}_TV.mp4", f"clips/{cid}.mp4"
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "drama-ad/assets/fonts")
YMAX, WMAX = 1467, 840
def burn(ass, dur):
    tmp = f"tmp/{cid}_tvsub.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tv, "-vf", f"ass={ass}:fontsdir={FONTS}", "-t", f"{dur:.2f}",
                    "-af", f"afade=t=out:st={dur - 0.15:.2f}:d=0.15", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", tmp], check=True)
    os.replace(tmp, clip)
if "--burn" in sys.argv:   # tmp/<id>_tv.ass was corrected by hand (a caption's words or times): burn it as it is
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout)
    burn(f"tmp/{cid}_tv.ass", d); chain = json.load(open("plan.json")).get("voice_chain", "restore") if os.path.exists("plan.json") else "tv"; kept = ""
    cw = next((f for f in (f"tmp/{cid}_close.wav", f"tmp/voice_new/{cid}.wav" if chain == "restore" else "") if chain != "tv" and os.path.exists(f)), "")
    if cw:   # the burn takes the picture AND the sound of tmp/<id>_TV.mp4: give the clip its approved voice chain back (R45)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", clip, "-i", cw, "-filter_complex", f"[1:a]atrim=0:{d},afade=t=out:st={max(d - .3, 0):.2f}:d=0.3[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{d}", clip + ".new.mp4"], check=True)
        os.replace(clip + ".new.mp4", clip); kept = f", with the {chain} voice chain"
    print(f"{clip}: tmp/{cid}_tv.ass burned as it is, {d:.2f} s{kept}"); sys.exit(0)

def sec(t): h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def fmt(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
SAME = {"kordizeps": "cordyceps", "chordizeps": "cordyceps", "cordizeps": "cordyceps", "ok": "okay", "alright": "allright"}      # one spoken word, two spellings: Whisper writes "Okay" for the script's "OK", and the caption started at the next word it knew, 0.7 s late (C20_GIFTTAG_EN L07v)
def nw(w): w = re.sub(r"[^\w]", "", w.lower().replace("’", "'").replace("'", "")); return SAME.get(w, w)

src = open(ass_in, encoding="utf-8").read().split("\n")
size = next(int(l.split(",")[2]) for l in src if l.startswith("Style: TV"))
font = ImageFont.truetype(os.path.join(FONTS, "Inter-Medium.otf"), size)
def width(t): return font.getlength(t)
head = [l for l in src if not l.startswith("Dialogue:")]
rows = []
for l in src:
    m = re.match(r"Dialogue: \d+,([\d:.]+),([\d:.]+),.*?\{\\an2\\pos\(540,(\d+)\)\}(.*)$", l)
    if m: rows.append({"y": min(int(m.group(3)), YMAX), "text": m.group(4).replace("\\N", " ").strip(), "t0": sec(m.group(1)), "t1": sec(m.group(2))})

# words spoken in the clip
os.makedirs("tmp/words", exist_ok=True); wp = f"tmp/words/{cid}.json"
x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", tv, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
if fresh or not os.path.exists(wp):
    from faster_whisper import WhisperModel
    lang = json.load(open("project.json")).get("lang", "en")
    segs, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(x, language=lang, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    W = [[round(w.start, 2), round(w.end, 2), nw(w.word), round(w.probability, 2)] for s in segs for w in s.words if nw(w.word)]
    json.dump(W, open(wp, "w"))
W = json.load(open(wp))

# level of the clip's sound, 10 ms frames
H = 160; nf = len(x) // H
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i * H:(i + 1) * H] ** 2)) + 1e-9) for i in range(nf)])
# 26 dB under the loud frames, but never inside the clip's own floor: on the voice chain "raw" the room HappyWan made lies only 15 to 20 dB under
# the voice, every frame read as loud and each caption walked back to the end of the line before it (C20_MUSEUM_DE S02: 'Wofür war das?' on
# screen 4 s before it was said). A clip with a silent floor (restore, clean) keeps the old threshold.
thr = max(np.percentile(db, 95) - 26, np.percentile(db, 30) + 8)
def loud(i): return 0 <= i < nf and db[i] > thr
def onset(t_in, lo):                      # walk back from a point inside the word to the last pause of 150 ms or more
    i = int(t_in * 100); quiet = 0; first = i
    while i > int(lo * 100):
        if loud(i): first = i; quiet = 0
        else:
            quiet += 1
            if quiet >= 15: break
        i -= 1
    return first / 100
def offset(t_in, hi):
    i = int(t_in * 100); quiet = 0; last = i
    while i < min(int(hi * 100), nf):
        if loud(i): last = i; quiet = 0
        else:
            quiet += 1
            if quiet >= 15: break
        i += 1
    return last / 100

# script words of all rows against the heard words
sw = [(nw(w), r) for r, row in enumerate(rows) for w in row["text"].split() if nw(w)]
sm = SequenceMatcher(None, [a for a, _ in sw], [w[2] for w in W], autojunk=False)
hit = {}                                   # index of the script word -> heard word
for a, b, n in sm.get_matching_blocks():
    for k in range(n): hit[a + k] = W[b + k]
def span(r0, i0, i1):                      # first and last heard word of the script words i0..i1 (indices inside sw)
    hs = [hit[i] for i in range(i0, i1 + 1) if i in hit]
    return (hs[0], hs[-1]) if hs else (None, None)
idx = {}
for i, (_, r) in enumerate(sw): idx.setdefault(r, []).append(i)

def pieces(text):                          # one caption, two lines, or several captions that fit the width
    if width(text) <= WMAX: return [text]
    ws = text.split(" ")
    best = None
    for k in range(1, len(ws)):
        a, b = " ".join(ws[:k]), " ".join(ws[k:])
        if width(a) <= WMAX and width(b) <= WMAX:
            sc = abs(width(a) - width(b)) - (60 if a[-1] in ",.;:?!" else 0)
            if best is None or sc < best[0]: best = (sc, a + "\\N" + b)
    if best: return [best[1]]
    k = max(1, len(ws) // 2)                # too long for two lines: two captions, each on its own words
    for j in range(len(ws) // 2, 0, -1):
        if ws[j - 1][-1] in ",.;:?!": k = j; break
    return pieces(" ".join(ws[:k])) + pieces(" ".join(ws[k:]))

caps = []; prev_word_end = 0.0
for r, row in enumerate(rows):
    ii = idx.get(r, [])
    parts = pieces(row["text"]); c0 = 0
    for p in parts:
        n = len([w for w in p.replace("\\N", " ").split() if nw(w)])
        a, b = span(r, ii[c0], ii[c0 + n - 1]) if ii and c0 + n - 1 < len(ii) else (None, None)
        c0 += n
        if a is None:                       # nothing heard for these words: keep the row's own times
            t0, t1 = row["t0"], row["t1"]
        else:                               # the start from the sound, never before the previous caption's last word
            if a[1] - a[0] <= 0.8:                                   # a normal word: the recogniser's start holds unless the sound says otherwise
                i0, lo = int(a[0] * 100), max(prev_word_end - 0.05, 0)
                if any(loud(i) for i in range(max(i0 - 8, int(lo * 100)), i0)):   # the voice already sounds before it: a short word
                    t0 = max(onset(a[0], lo) - 0.06, 0)                           # after a pause placed late (C20 S09 "No.": 0.56 s late)
                elif not any(loud(i) for i in range(i0, i0 + 6)):                 # silence where it starts: stretched back over a pause
                    t0 = max(next((i for i in range(i0, int(a[1] * 100)) if loud(i)), i0) / 100 - 0.06, 0)
                else: t0 = max(a[0] - 0.06, 0)
            else:                                                    # a word stretched back over a pause: find its real start in the sound
                t_in = a[1] - 0.05
                while t_in > a[1] - 0.35 and not loud(int(t_in * 100)): t_in -= 0.01
                t0 = max(onset(t_in, max(prev_word_end - 0.05, a[0], 0)) - 0.06, a[1] - 0.66, 0)
            t1 = min(offset(max(b[0], b[1] - 0.3), b[1] + 1.2) + 0.25, b[1] + 0.45)
            prev_word_end = b[1]
        caps.append({"t0": t0, "t1": t1, "y": row["y"], "text": p})
for a, b in zip(caps, caps[1:]):            # a caption gives way to the next one, which starts on its own words
    if b["t0"] < a["t0"] + 0.3: b["t0"] = a["t0"] + 0.3
    if a["t1"] > b["t0"] - 0.03: a["t1"] = b["t0"] - 0.03
for c in caps:
    if c["t1"] < c["t0"] + 0.5: c["t1"] = c["t0"] + 0.5
for a, b in zip(caps, caps[1:]):
    if a["t1"] > b["t0"] - 0.03: a["t1"] = max(a["t0"] + 0.25, b["t0"] - 0.03)
# a caption never hangs over into the next shot: when its tail crosses a picture cut by up to 0.6 s it ends two frames before the cut
cut_log = subprocess.run(["ffmpeg", "-nostdin", "-i", tv, "-an", "-vf", "select='gt(scene,0.2)',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", cut_log)]
for c in caps:
    for k in cuts:
        if c["t0"] + 0.5 < k < c["t1"] <= k + 0.6: c["t1"] = round(k - 0.08, 2)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip], capture_output=True, text=True).stdout)
out = head[:]
while out and out[-1] == "": out.pop()
for c in caps:
    c["t1"] = min(c["t1"], dur - 0.05)
    out.append(f"Dialogue: 0,{fmt(c['t0'])},{fmt(c['t1'])},TV,,0,0,0,,{{\\an2\\pos(540,{c['y']})}}{c['text']}")
    print(f"  {c['t0']:6.2f}-{c['t1']:6.2f}  y={c['y'] / 19.2:.0f}%  w={max(width(t) for t in c['text'].split(chr(92) + 'N')):.0f}px  {c['text']}")
if "--dry" in sys.argv: sys.exit(0)        # --dry: print the captions, write and burn nothing
ass = f"tmp/{cid}_tv.ass"; open(ass, "w", encoding="utf-8").write("\n".join(out) + "\n")
burn(ass, dur)
print(f"{clip}: TV subtitles, {len(caps)} captions, {dur:.2f} s; next: python3 subs_11_check.py {cid} {ass}")
