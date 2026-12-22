"""Rough cut for the editor's review, in one step (run from the ad folder):
  1. assemble edl.json frame-exact (assemble_sync.py: picture and sound stay together at every join),
  2. flash check (no shot under 12 frames) and a sync check at every join (picture cut = sound join),
  3. a LABELLED review copy: top left the clip that is playing and the time inside that clip ("S28  13.4 s"),
     so the editor can name the place of a fault and we can find it in the clip file,
  4. open the labelled copy in QuickTime (no web player: editor, 2026-12-09; three placement views only when asked).
usage: roughcut.py <edl.json> <out.mp4> [--no-open] [--label-only]
writes <out>.mp4, <out>_oznake.mp4 and tmp/<name>_chapters.json ([label, start, end] per clip)."""
import json, math, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
edl_path, out = sys.argv[1], sys.argv[2]
flags = sys.argv[3:]
lab_out = out[:-4] + '_oznake.mp4'
# the label font: Helvetica on a Mac, else the team's Inter or DejaVu (a cloud session has no /System/Library/Fonts: C20, 2026-12-22)
FONT = next((f for f in ('/System/Library/Fonts/Helvetica.ttc', os.path.join(os.path.dirname(os.path.dirname(HERE)), 'drama-ad/assets/fonts/Inter-Medium.otf'),
                         '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)), '/System/Library/Fonts/Helvetica.ttc')
name = os.path.basename(out)[:-4]

if '--label-only' not in flags:
    r = subprocess.run(['python3', f'{HERE}/assemble_sync.py', edl_path, out], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-800:])
    print(r.stdout.strip().splitlines()[-1][:300])
    print(subprocess.run(['python3', f'{HERE}/flash_check.py', out], capture_output=True, text=True).stdout.strip().splitlines()[-1][:200])

starts = json.load(open('tmp/asm_starts.json'))            # [file, start, end] per entry, written by assemble_sync.py
clips = json.load(open(edl_path))['clips']
assert len(starts) == len(clips), 'tmp/asm_starts.json is not from this edl: run without --label-only'

# sync at every join: the biggest picture change within half a second of the sound join must sit on it
worst = 0.0
for f, a, b in starts[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a - 0.5:.3f}', '-t', '1.0', '-i', out, '-vf', 'scale=96:170,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, 170, 96).astype(float); d = np.abs(np.diff(x, axis=0)).mean(axis=(1, 2))
    if d.max() > 12: worst = max(worst, abs((int(np.argmax(d)) + 1) / 24 - 0.5))   # a join inside one continuous shot has no picture change
print(f"sync: picture cut to sound join, worst of {len(starts) - 1} joins: {worst:.2f} s" + ('' if worst < 0.03 else '   <- PICTURE AND SOUND APART'))

# chapters (entries of the same clip merged) and the label filter (one per entry, with the clip's own time)
ch = []; dt = []
for (f, a, b), c in zip(starts, clips):
    bn = os.path.basename(f); m = re.match(r'[A-Z]\d\d[a-z]?', bn); lab = (m.group(0) if m else bn[:-4]) + (' hook' if 'hook' in bn else '')
    if ch and ch[-1][0] == lab: ch[-1][2] = round(b, 3)
    else: ch.append([lab, round(a, 3), round(b, 3)])
    k1 = round(c['in'] * 24) if abs(c['in'] * 24 - round(c['in'] * 24)) < 0.01 else math.ceil(c['in'] * 24 - 1e-6)   # as assemble_sync.py
    off = a - max(0, k1) / 24          # clip time = t - off
    tt = f"(t-({off:.4f}))"
    dt.append(f"drawtext=fontfile={FONT}:text='{lab}  %{{eif\\:floor({tt})\\:d}}.%{{eif\\:mod(floor({tt}*10)\\,10)\\:d}} s'"
              f":x=14:y=14:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6:enable='between(t,{a:.4f},{b - 0.0005:.4f})'")
os.makedirs('tmp', exist_ok=True); json.dump(ch, open(f'tmp/{name}_chapters.json', 'w'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', ','.join(dt), '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', lab_out], check=True)
print('labelled copy:', lab_out, '|', ' '.join(f"{l} {int(a // 60)}:{int(a % 60):02d}" for l, a, b in ch[-8:]), '| total', round(starts[-1][2], 1), 's')
if '--no-open' not in flags and sys.platform == 'darwin':   # QuickTime only on a Mac; in the cloud the file is sent
    for _ in range(2): subprocess.run(['open', '-a', 'QuickTime Player', lab_out])
