"""Rough cut for the editor's review, in one step (run from the ad folder):
  1. assemble edl.json frame-exact (assemble_sync.py: picture and sound stay together at every join),
  2. flash check (no shot under 12 frames) and a sync check at every join (picture cut = sound join),
  3. a LABELLED review copy: top left the clip that is playing and the time inside that clip ("S28  13.4 s"),
     so the editor can name the place of a fault and we can find it in the clip file,
  4. open the labelled copy in QuickTime (no web player: editor, 2026-12-09; three placement views only when asked).
usage: roughcut.py <edl.json> <out.mp4> [--no-open] [--label-only]
writes <out>.mp4, <out>_oznake.mp4 and tmp/<name>_chapters.json ([label, start, end] per clip)."""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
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
    # the assembler's stems (the clips' own sound, and what the edit added) for the hiss check of the whole cut: a room laid by an edit
    # list's "db" came out 4 to 10 dB louder at 1 to 4 kHz than in the review copies of the same clips (C20_OMA_DE rough cut v1, 2026-12-29)
    stems = os.environ.get('ASM_STEMS') or f'tmp/{name}'; os.makedirs(os.path.dirname(stems) or '.', exist_ok=True)
    r = subprocess.run(['python3', f'{HERE}/assemble_sync.py', edl_path, out], capture_output=True, text=True, env={**os.environ, 'ASM_STEMS': stems})
    if r.returncode: sys.exit(r.stderr[-800:])
    print('\n'.join(l[:300] for l in r.stdout.strip().splitlines()[-2:]))
    h = subprocess.run(['python3', f'{HERE}/cut_hiss.py', stems, '--edl', edl_path], capture_output=True, text=True)
    print((h.stdout.strip() or ('hiss: not read: ' + h.stderr.strip()[-300:]))[:3000])
    flash = subprocess.Popen(['python3', f'{HERE}/flash_check.py', out], stdout=subprocess.PIPE, text=True)   # one core, beside the sync check and the labels

starts = json.load(open('tmp/asm_starts.json'))            # [file, start, end] per entry, written by assemble_sync.py
clips = json.load(open(edl_path))['clips']
assert len(starts) == len(clips), 'tmp/asm_starts.json is not from this edl: run without --label-only'

# sync at every join: the biggest picture change within half a second of the sound join must sit on it
def join_off(s):
    a = s[1]; raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a - 0.5:.3f}', '-t', '1.0', '-i', out, '-vf', 'scale=96:170,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, 170, 96).astype(float); d = np.abs(np.diff(x, axis=0)).mean(axis=(1, 2))
    return abs((int(np.argmax(d)) + 1) / 24 - 0.5) if d.max() > 12 else 0.0   # a join inside one continuous shot has no picture change
with ThreadPoolExecutor(os.cpu_count() or 2) as ex: worst = max([0.0, *ex.map(join_off, starts[1:])])
print(f"sync: picture cut to sound join, worst of {len(starts) - 1} joins: {worst:.2f} s" + ('' if worst < 0.03 else '   <- PICTURE AND SOUND APART'))

# a cut that goes through a word leaves the rest of it standing alone at the cut (C20_NEIGHBOUR_EN 0:38: the end of "door", said
# twice; a clean voice shows it). The word times are the clip's (tmp/words/<clip>.json); a word silenced there is no fault.
def cut_word(e):
    (f, a, b), c = e; bn = os.path.basename(f)[:-4]; wf = f'tmp/words/{bn}.json'; bad = []
    if not os.path.exists(wf): return bad
    for q in json.load(open(wf)):
        for k, at in (('in', a), ('out', b)):
            if not q[0] + 0.03 < c[k] < q[1] - 0.03: continue
            x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
            lev = 20 * np.log10(np.sqrt((x[:len(x) // 320 * 320].reshape(-1, 320).astype(float) ** 2).mean(1)) + 1e-9); i = int(c[k] * 50)
            near = lev[i:i + 4] if k == 'in' else lev[max(0, i - 4):i]
            if len(near) and near.max() > np.percentile(lev, 95) - 30:
                bad.append(f"WARN word  {int(at // 60)}:{at % 60:05.2f}  the {k} point of {bn} ({c[k]:.2f} s) goes through \"{q[2]}\" ({q[0]:.2f}-{q[1]:.2f} s): its {'end' if k == 'in' else 'start'} stands alone at the cut; move the cut into the pause or silence it in the clip's sound")
    return bad
with ThreadPoolExecutor(os.cpu_count() or 2) as ex: print('\n'.join(sum(ex.map(cut_word, zip(starts, clips)), [])) or 'words: no cut goes through a spoken word')

# chapters (entries of the same clip merged) and the label filter (one per entry, with the clip's own time)
ch = []; dt = []
for (f, a, b), c in zip(starts, clips):
    bn = os.path.basename(f); m = re.match(r'[A-Z]\d\d[a-z]?', bn); lab = (m.group(0) if m else bn[:-4]) + (' hook' if 'hook' in bn else '')
    if ch and ch[-1][0] == lab: ch[-1][2] = round(b, 3)
    else: ch.append([lab, round(a, 3), round(b, 3)])
    k1 = round(c['in'] * 24) if abs(c['in'] * 24 - round(c['in'] * 24)) < 0.01 else math.ceil(c['in'] * 24 - 1e-6)   # as assemble_sync.py
    off = a - max(0, k1) / 24          # clip time = t - off
    dt.append((round(a * 24), round(b * 24), lab, off))
os.makedirs('tmp', exist_ok=True); json.dump(ch, open(f'tmp/{name}_chapters.json', 'w'))
# the labels are drawn on slices of the finished cut, half the cores at a time, and the slices joined without re-encoding
J = max(1, (os.cpu_count() or 2) // 2); per = dt[-1][1] / (2 * J); slices = [[]]
for e in dt:
    if slices[-1] and e[0] - slices[-1][0][0] >= per: slices.append([])
    slices[-1].append(e)
def draw(ks):
    k, s = ks; f0, f1 = s[0][0], s[-1][1]; ss = max(0.0, (f0 - 0.5) / 24); q = f'tmp/{name}_label{k}.mp4'; vf = []
    for a, b, lab, off in s:
        tt = f"(t+{ss - off:.4f})"
        vf.append(f"drawtext=fontfile={FONT}:text='{lab}  %{{eif\\:floor({tt})\\:d}}.%{{eif\\:mod(floor({tt}*10)\\,10)\\:d}} s'"
                  f":x=14:y=14:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6:enable='between(t,{(a - 0.25) / 24 - ss:.4f},{(b - 0.75) / 24 - ss:.4f})'")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{ss:.6f}', '-i', out, '-an', '-vf', ','.join(vf) + ',setpts=N/24/TB', '-frames:v', str(f1 - f0), '-r', '24',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-bf', '0', '-threads', '2', q], check=True)
    return q
with ThreadPoolExecutor(J) as ex: qs = list(ex.map(draw, enumerate(slices)))
open(f'tmp/{name}_labels.txt', 'w').write("".join(f"file '{os.path.abspath(q)}'\n" for q in qs))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'tmp/{name}_labels.txt', '-i', out, '-map', '0:v', '-map', '1:a?', '-c', 'copy', lab_out], check=True)
for q in qs: os.remove(q)
if '--label-only' not in flags: print(flash.communicate()[0].strip().splitlines()[-1][:200])
print('labelled copy:', lab_out, '|', ' '.join(f"{l} {int(a // 60)}:{int(a % 60):02d}" for l, a, b in ch[-8:]), '| total', round(starts[-1][2], 1), 's')
if '--no-open' not in flags and sys.platform == 'darwin':   # QuickTime only on a Mac; in the cloud the file is sent
    for _ in range(2): subprocess.run(['open', '-a', 'QuickTime Player', lab_out])
