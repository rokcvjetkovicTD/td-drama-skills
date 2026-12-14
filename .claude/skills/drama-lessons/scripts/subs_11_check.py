"""Check that every burned-in subtitle of a finished clip sits fully inside the 1:1 view (and the 4:5 view).
Reads the ASS file finish_clip.sh leaves in tmp/ (tmp/<clip>_subs_full.mp4.ass; for a re-burn, pass the .ass path).
The team's subs.py anchors each subtitle at its bottom centre (\\an2\\pos(x,y)) on a 1080x1920 canvas, so the
bottom edge is y and the top edge is y minus the number of lines times the line height.
Run from the ad folder:  python3 subs_11_check.py <clip_id> [file.ass]
The 1:1 crop of a 9:16 frame keeps 21.9 to 78.1 percent of the height; 4:5 keeps 14.9 to 85.1 percent."""
import re, sys
cid = sys.argv[1]; ass = sys.argv[2] if len(sys.argv) > 2 else f"tmp/{cid}_subs_full.mp4.ass"
txt = open(ass, encoding='utf-8').read()
H = int(re.search(r"PlayResY:\s*(\d+)", txt).group(1))
size = int(re.search(r"Style:\s*[^,]+,[^,]*,(\d+)", txt).group(1)); line_h = size * 1.25   # TV (team) or BOLD (subs_bold.py)
crops = {"1:1": (0.219, 0.781), "4:5": (0.149, 0.851)}; margin = 0.01
bad = []
for m in re.finditer(r"Dialogue:[^,]*,([^,]*),([^,]*),[^\n]*?\{([^}]*\\pos\((\d+),(\d+)\)[^}]*)\}([^\n]*)", txt):
    start, end, tags, y, text = m.group(1), m.group(2), m.group(3), int(m.group(5)), m.group(6)
    n = text.count("\\N") + 1
    if "\\an5" in tags:   # centred caption (subs_bold.py): half above, half below the anchor, plus the pop to 108 percent
        half = n * line_h * 1.08 / 2; top, bottom = (y - half) / H, (y + half) / H
    else:
        bottom = y / H; top = (y - n * line_h) / H
    for name, (lo, hi) in crops.items():
        if top < lo + margin or bottom > hi - margin:
            bad.append(f"  {start}-{end} outside {name}: top {top:.0%}, bottom {bottom:.0%}  {text[:50]}")
print("\n".join(bad) if bad else "", end="\n" if bad else "")
print(f"{cid}: SUBTITLES " + ("OUTSIDE 1:1 OR 4:5, move them up (see lines above)" if bad else "INSIDE 1:1 and 4:5"))
