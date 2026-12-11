"""Break down a reference ad: shots, key frames, transcript, one contact sheet per 10 shots.
  python3 ref_breakdown.py <reference.mp4> [scene_threshold 0.28]
Run from the ad folder. Writes:
  ref/reference.mp4            copy of the input
  ref/shots.json               [{"shot": 1, "start": 0.0, "end": 2.4, "frame": "ref/frames/shot_001.jpg", "words": "..."}]
  ref/transcript.json          {"language": "de", "segments": [{"start", "end", "text"}]}
  ref/frames/shot_NNN.jpg      middle frame of every shot (for the operator to look at; never a face reference)
  ref/sheets/sheet_NN.jpg      10 shots per sheet, numbered, for a fast read
  ref/breakdown_draft.md       one row per shot with its time and words; the operator groups rows into scenes"""
import json, os, re, subprocess, sys, shutil
if len(sys.argv) < 2: print(__doc__); raise SystemExit(1)
src = sys.argv[1]; thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.28
for d in ('ref', 'ref/frames', 'ref/sheets'): os.makedirs(d, exist_ok=True)
if os.path.abspath(src) != os.path.abspath('ref/reference.mp4'): shutil.copy(src, 'ref/reference.mp4')
src = 'ref/reference.mp4'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)

# 1 shot changes
log = subprocess.run(['ffmpeg', '-i', src, '-vf', f"select='gt(scene,{thr})',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [float(t) for t in re.findall(r'pts_time:([0-9.]+)', log)]
cuts = [c for c in cuts if 0.3 < c < dur - 0.3]
b = [0.0]
for c in cuts:
    if c - b[-1] >= 0.4: b.append(c)          # ignore flashes shorter than 0.4 s
b.append(dur)
shots = [{"shot": i + 1, "start": round(b[i], 2), "end": round(b[i + 1], 2)} for i in range(len(b) - 1)]

# 2 key frames
for s in shots:
    f = f"ref/frames/shot_{s['shot']:03d}.jpg"; s['frame'] = f
    t = s['start'] + (s['end'] - s['start']) / 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', src, '-frames:v', '1', '-vf', 'scale=360:-2', '-q:v', '3', f])

# 3 contact sheets (10 shots each, numbered)
for k in range(0, len(shots), 10):
    grp = shots[k:k + 10]; tmp = 'ref/sheets/_t'; os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
    for i, s in enumerate(grp):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', s['frame'], '-vf',
                        f"scale=180:-2,drawtext=text='{s['shot']} {s['start']:.1f}s':fontcolor=yellow:fontsize=14:box=1:boxcolor=black@0.6:x=3:y=3",
                        f"{tmp}/{i:02d}.png"])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{tmp}/*.png', '-vf', 'tile=10x1', f'ref/sheets/sheet_{k // 10 + 1:02d}.jpg'])
    shutil.rmtree(tmp)

# 4 transcript (language detected)
from faster_whisper import WhisperModel
M = WhisperModel('medium', device='cpu', compute_type='int8')
import numpy as np
aud = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
segs, info = M.transcribe(aud, beam_size=5, word_timestamps=True, vad_filter=True)
segs = list(segs)
words = [(w.start, w.end, w.word.strip()) for sg in segs for w in (sg.words or [])]
json.dump({"language": info.language, "segments": [{"start": round(sg.start, 2), "end": round(sg.end, 2), "text": sg.text.strip()} for sg in segs]},
          open('ref/transcript.json', 'w'), ensure_ascii=False, indent=1)
for s in shots:
    s['words'] = " ".join(w for a, e, w in words if s['start'] <= (a + e) / 2 < s['end'])
json.dump(shots, open('ref/shots.json', 'w'), ensure_ascii=False, indent=1)

# 5 draft breakdown for the operator
with open('ref/breakdown_draft.md', 'w') as f:
    f.write(f"# Reference breakdown (draft)\nDuration {dur:.1f} s, {len(shots)} shots, average {dur / max(1, len(shots)):.1f} s, language {info.language}.\n\n")
    f.write("| Shot | Time | Words | Scene | Where | Who (type, not faces) | Shot type | Notes |\n|---|---|---|---|---|---|---|---|\n")
    for s in shots:
        f.write(f"| {s['shot']} | {s['start']:.1f}-{s['end']:.1f} | {s['words']} |  |  |  |  |  |\n")
print(f"{len(shots)} shots, {dur:.1f} s, language {info.language}")
print(f"sheets: {len(range(0, len(shots), 10))} in ref/sheets/, draft: ref/breakdown_draft.md")
