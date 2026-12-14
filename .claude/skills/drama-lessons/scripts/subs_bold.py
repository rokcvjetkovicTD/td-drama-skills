#!/usr/bin/env python3
"""Bold reference-style subtitles for a finished clip (editor's choice B, C20_DRESS_EN, 2026-12-14; lesson in lessons.json).

Run from the ad folder AFTER drama-ad's finish_clip.sh made clips/<id>.mp4 (TV subtitles):
    python3 subs_bold.py <clip_id> [--size 76]
It reads the script rows that subs.py wrote (tmp/<id>_subs_full.mp4.ass: script words, timed to the voice), times each
word with faster-whisper (medium) on the un-subtitled tmp/<id>_TV.mp4, cuts every row into captions of 1 to 3 words
(a break after punctuation, never a lone last word when it can be avoided, "Coffee 2.0" whole and alone), writes
tmp/<id>_bold.ass (Montserrat Black, upper case, white with a thick black outline and a soft shadow, centred at 66
percent of the height: inside the 1:1 and 4:5 crops, a short pop on every caption), burns it on tmp/<id>_TV.mp4 and
cuts it to the length of the finished clip. The TV-subtitled clip is kept as clips/<id>_tv.mp4.
Then run subs_11_check.py <id> tmp/<id>_bold.ass (R25). Needs fonts-montserrat (scripts/setup.sh of the repo)."""
import json, os, re, shutil, subprocess, sys

cid = sys.argv[1]
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 76
ass_in, tv, clip = f"tmp/{cid}_subs_full.mp4.ass", f"tmp/{cid}_TV.mp4", f"clips/{cid}.mp4"
for f in (ass_in, tv, clip):
    if not os.path.exists(f):
        sys.exit(f"{f} is missing: run finish_clip.sh for {cid} first")
FONTDIR = next((d for d in ("/usr/share/fonts/opentype/montserrat", os.path.expanduser("~/Library/Fonts"), "/Library/Fonts")
                if os.path.exists(os.path.join(d, "Montserrat-Black.otf")) or os.path.exists(os.path.join(d, "Montserrat-Black.ttf"))), None)
if not FONTDIR:
    sys.exit("Montserrat Black is missing: apt-get install fonts-montserrat (Linux) or install Montserrat (Mac)")


def secs(h, m, s):
    return int(h) * 3600 + int(m) * 60 + float(s)


rows = []
for m in re.finditer(r"^Dialogue: \d+,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+),[^,]*,,\d+,\d+,\d+,,(?:\{[^}]*\})?(.*)$",
                     open(ass_in, encoding="utf-8").read(), re.M):
    rows.append((secs(m[1], m[2], m[3]), secs(m[4], m[5], m[6]), m[7].replace("\\N", " ").strip()))
if not rows:
    sys.exit(f"no subtitle rows in {ass_in}")

from faster_whisper import WhisperModel  # noqa: E402  (heavy import only when needed)
model = WhisperModel("medium", device="cpu", compute_type="int8")
segs, _ = model.transcribe(tv, language=None, word_timestamps=True)
W = [(w.start, w.end) for s in segs for w in s.words]


LEADS = {"a", "an", "the", "to", "of", "in", "on", "at", "for", "with", "my", "your", "her", "his", "our", "their", "and", "but",
         "or", "so", "that", "this", "one", "two", "three", "four", "five", "six", "ten", "twelve", "no", "every", "is", "was", "are"}


def groups(words):
    """Captions of 1 to 3 words: break after punctuation; 'Coffee 2.0' alone; no lone last word when avoidable."""
    out, cur = [], []
    i = 0
    while i < len(words):
        if words[i].lower() == "coffee" and i + 1 < len(words) and re.match(r"2\.0", words[i + 1]):
            if cur: out.append(cur); cur = []
            out.append([i, i + 1]); i += 2; continue
        cur.append(i)
        end_punct = re.search(r"[.,?!;:]$", words[i])
        if end_punct or i == len(words) - 1:
            out.append(cur); cur = []
        elif len(cur) == 3:
            # never end a caption on a word that leads into the next one (two streets, a twelve, to the, your wedding)
            if len(cur) > 1 and words[cur[-1]].lower().strip("'") in LEADS:
                out.append(cur[:-1]); cur = [cur[-1]]
            else:
                out.append(cur); cur = []
        i += 1
    if cur: out.append(cur)
    fixed = []                      # 3 + 1 before a break becomes 2 + 2
    for g in out:
        if len(g) == 1 and fixed and len(fixed[-1]) == 3 and not re.search(r"[.,?!;:]$", words[fixed[-1][-1]]):
            fixed[-1], g = fixed[-1][:2], [fixed[-1][2]] + g
        fixed.append(g)
    return fixed


caps = []
for t0, t1, text in rows:
    words = text.split()
    ws = [w for w in W if w[0] >= t0 - 0.35 and w[1] <= t1 + 0.35]
    if len(ws) >= len(words):
        times = ws[:len(words)]
    else:                           # recogniser heard fewer words: share the row by letters
        n = sum(len(w) for w in words); acc = t0; times = []
        for w in words:
            d = (t1 - t0) * len(w) / n; times.append((acc, acc + d)); acc += d
    for k, g in enumerate(groups(words)):
        a = t0 if k == 0 else max(times[g[0]][0], t0)
        b = min(max(times[g[-1]][1], a + 0.35), t1 + 0.3)
        caps.append([a, b, " ".join(words[j] for j in g)])
for i in range(len(caps) - 1):      # no flicker: a caption stays until the next one when the gap is short
    if caps[i + 1][0] - caps[i][1] < 0.6:
        caps[i][1] = caps[i + 1][0]
    caps[i][1] = max(caps[i][1], caps[i][0] + 0.35)


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


outline, shadow = round(size * 0.076, 1), round(size * 0.033, 1)
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: BOLD,Montserrat Black,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,{outline},{shadow},5,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
pop = r"\an5\pos(540,1267)\t(0,80,\fscx108\fscy108)\t(80,160,\fscx100\fscy100)"
ev = "".join(f"Dialogue: 0,{ts(a)},{ts(b)},BOLD,,0,0,0,,{{{pop}}}{t.upper().replace('COFFEE 2.0', 'COFFEE\\h2.0')}\n"
             for a, b, t in caps)
out_ass = f"tmp/{cid}_bold.ass"
open(out_ass, "w", encoding="utf-8").write(head + ev)

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                           capture_output=True, text=True).stdout)
if not os.path.exists(f"clips/{cid}_tv.mp4"):
    shutil.copy(clip, f"clips/{cid}_tv.mp4")
tmp_out = f"tmp/{cid}_bold.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tv, "-t", f"{dur:.3f}", "-vf", f"subtitles={out_ass}:fontsdir={FONTDIR}",
                "-af", f"afade=t=out:st={dur - 0.15:.3f}:d=0.15", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k",
                tmp_out], check=True)
os.replace(tmp_out, clip)
json.dump(caps, open(f"tmp/{cid}_bold_caps.json", "w"), indent=0)
print(f"{clip}: bold subtitles, {len(caps)} captions, size {size}, {dur:.2f} s (TV version kept as clips/{cid}_tv.mp4)")
print(f"next: python3 subs_11_check.py {cid} {out_ass}")
