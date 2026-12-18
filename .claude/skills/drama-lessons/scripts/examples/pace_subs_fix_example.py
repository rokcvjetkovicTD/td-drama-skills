"""After mk_pace.py: move subtitles that sit below the 1:1 crop up to y=1467 and burn them again on the paced file
without subtitles. usage (from the ad folder): pace_subs_fix.py S01 S02 ..."""
import os, re, subprocess, sys
START = {"S01": 0.48}   # Vanessa starts speaking 0.5 s into the paced replay
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'drama-ad/assets/fonts'); YMAX = 1467
for cid in sys.argv[1:]:
    ass = f"tmp/edl/{cid}_p.mp4.ass"; out = []; ch = 0
    first = True
    for l in open(ass, encoding="utf-8").read().split("\n"):
        if cid in START and l.startswith("Dialogue:") and first:           # a subtitle that came up before the first word
            l = re.sub(r"^(Dialogue: \d+),[\d:.]+,", lambda m: f"{m.group(1)},0:00:{START[cid]:05.2f},", l); ch += 1; first = False
        m = re.match(r"(.*\{\\an2\\pos\(540,)(\d+)(\)\}.*)$", l)
        if m and int(m.group(2)) > YMAX: l = m.group(1) + str(YMAX) + m.group(3); ch += 1
        out.append(l)
    if ch:
        open(ass, "w", encoding="utf-8").write("\n".join(out))
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"tmp/{cid}_p_TV.mp4", "-vf", f"ass={ass}:fontsdir={FONTS}", "-c:a", "copy", "-c:v", "libx264", "-crf", "17", "-preset", "medium", f"tmp/edl/{cid}_p.mp4"], capture_output=True, text=True, timeout=300)
        assert r.returncode == 0, r.stderr[-300:]
    print(f"{cid}: {ch} subtitle(s) moved up")
