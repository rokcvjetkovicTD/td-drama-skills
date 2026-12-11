"""Move subtitles that sit below the 1:1 crop up to y=1467 and split a two-line one into two single lines at the
spoken line break, then burn them again and trim to the finished length.
usage (from the ad folder, after finish_clip.sh): subs_fix.py <clip_id> [<final seconds>]"""
import os, re, subprocess, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
cid = sys.argv[1]
ass = f"tmp/{cid}_subs_full.mp4.ass"; tv = f"tmp/{cid}_TV.mp4"
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'drama-ad/assets/fonts'); YMAX = 1467
def sec(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
def fmt(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
lines = open(ass, encoding="utf-8").read().split("\n"); out = []; M = None; changed = 0
for l in lines:
    m = re.match(r"(Dialogue: \d+),([\d:.]+),([\d:.]+),(.*?\{\\an2\\pos\(540,)(\d+)(\)\})(.*)$", l)
    if not m or int(m.group(5)) <= YMAX: out.append(l); continue
    head, t0, t1, mid, y, close, text = m.groups(); changed += 1
    if "\\N" not in text: out.append(f"{head},{t0},{t1},{mid}{YMAX}{close}{text}"); continue
    a, b = text.split("\\N", 1); s0, s1 = sec(t0), sec(t1)
    if M is None:
        from faster_whisper import WhisperModel
        M = WhisperModel("medium", device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(s0), "-t", str(s1 - s0), "-i", tv, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    segs, _ = M.transcribe(np.frombuffer(raw, np.float32), language="de", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    ws = [w for s in segs for w in (s.words or [])]; n1 = len(a.split()); n = len(text.replace("\\N", " ").split())
    if abs(len(ws) - n) <= 1 and len(ws) > n1: cut = s0 + ws[n1].start - 0.06
    else: cut = s0 + (s1 - s0) * len(a) / (len(a) + len(b))
    cut = min(max(cut, s0 + 0.5), s1 - 0.5)
    out.append(f"{head},{t0},{fmt(cut)},{mid}{YMAX}{close}{a}"); out.append(f"{head},{fmt(cut)},{t1},{mid}{YMAX}{close}{b}")
    print(f"  split at {cut:.2f}: {a} | {b}")
open(ass, "w", encoding="utf-8").write("\n".join(out))
dur = float(sys.argv[2]) if len(sys.argv) > 2 else float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"clips/{cid}.mp4"], capture_output=True, text=True).stdout)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tv, "-vf", f"ass={ass}:fontsdir={FONTS}", "-c:a", "copy", "-c:v", "libx264", "-crf", "17", "-preset", "medium", f"tmp/{cid}_subs_full.mp4"], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"tmp/{cid}_subs_full.mp4", "-t", f"{dur:.2f}", "-af", f"afade=t=out:st={dur - 0.15:.2f}:d=0.15", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "192k", f"clips/{cid}.mp4"], check=True)
print(f"{cid}: {changed} subtitle(s) moved, clips/{cid}.mp4 {dur:.2f} s")
