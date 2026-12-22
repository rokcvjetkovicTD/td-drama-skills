#!/usr/bin/env python3
"""Add a caption row to a finished clip, or lengthen one, WITHOUT touching any other frame (a fix version of an
uploaded final: everything outside the fix stays as approved). C20_TRAKTOR_DE, 2026-12-22.

    python3 caps_patch.py <approved.mp4> <out.mp4> '<events json>' [--new <new_shot.mp4> <first frame> <frames>]
                                                                                               (from the ad folder)
events: [{"text": "line one\\Nline two", "f0": 79, "f1": 105, "y": 1267}, ...]. The row is drawn on frames f0..f1
of the clip (24 fps; y in the 1920-high caption space, 1267 is the default height). Those frames must carry NO caption
in the approved clip: a new row in a gap; a caption that has to start earlier (f0 .. the frame before its old start);
one that has to stay longer (the frame after its old end .. f1). Same text, size and place as the approved caption,
so the seam does not show. To change a caption's words or take one away use caps_reburn.py (it needs the clean
picture).
--new: the first <frames> frames of the clip are replaced by <new_shot.mp4> from its frame <first> (a replaced shot,
cut from the middle of its take, never from frame 0); the rows are burned once on that clean picture.
The result is a lossless intermediate (x264 qp 0) with the approved sound stream copied. Decoded, every frame outside
the windows is bit-identical to the approved clip: the tool checks it and prints OK. Then:
  - cut as usual (roughcut.py) and prove what changed: ffmpeg -i new_final -i uploaded_final -lavfi psnr=stats_file=x
    -f null -   (frames with mse 0 are identical; frames next to a change differ by encoder rounding, mse under 1);
  - when the sound must not change, copy the uploaded final's sound track into the new final
    (ffmpeg -i new -i uploaded -map 0:v -map 1:a -c copy out): a new mix of the clips can differ numerically, because
    a clip's AAC sound read through a seek fills its noise bands with other random numbers."""
import sys, json, math, subprocess, os
import numpy as np
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'drama-ad', 'assets', 'fonts')
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment
Style: TV,Inter Medium,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,90,90,630,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
app, out, ev = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
new = None
if '--new' in sys.argv:
    i = sys.argv.index('--new'); new = (sys.argv[i + 1], int(sys.argv[i + 2]), int(sys.argv[i + 3]))
def ts(t):
    cs = int(round(t * 100)); return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"
ass = out[:-4] + '.ass'
with open(ass, 'w') as f:
    f.write(HEAD)
    for e in ev:
        S = math.floor(e['f0'] / 24 * 100) / 100; E = math.floor((e['f1'] + 1) / 24 * 100) / 100
        # the frame f0 must be the first drawn and f1 the last (times are cut to 1/100 s)
        assert math.ceil(S * 24 - 1e-9) == e['f0'] and math.ceil(E * 24 - 1e-9) == e['f1'] + 1, e
        f.write("Dialogue: 0,%s,%s,TV,,0,0,0,,{\\an2\\pos(540,%d)}%s\n" % (ts(S), ts(E), e.get('y', 1267), e['text']))
enc = ['-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'copy']
if new:
    src, first, n = new
    fc = (f"[0:v]trim=start_frame={first}:end_frame={first + n},setpts=PTS-STARTPTS,ass={ass}:fontsdir={FD},setsar=1[a];"
          f"[1:v]trim=start_frame={n},setpts=PTS-STARTPTS,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]")
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', app, '-filter_complex', fc, '-map', '[v]', '-map', '1:a', '-r', '24', *enc, out]
else:
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', app, '-vf', f"ass={ass}:fontsdir={FD}", '-map', '0:v', '-map', '0:a', '-r', '24', *enc, out]
subprocess.run(cmd, check=True)
# ---- check: frames outside the windows bit-identical, inside changed
W, H = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', app], capture_output=True, text=True).stdout.strip().strip(',').split(',')[:2]); FS = W * H * 3 // 2
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(FS)
        if len(b) < FS: break
        yield np.frombuffer(b, np.uint8)
win = set()
for e in ev: win |= set(range(e['f0'], e['f1'] + 1))
if new: win |= set(range(new[2]))
n = 0; diff_out = []; same_in = []; rows = []
for i, (a, b) in enumerate(zip(frames(app), frames(out))):
    n += 1; d = a != b
    if i in win:
        if not d.any(): same_in.append(i)
        elif not new or i >= new[2]:
            yy = np.where(d[:W * H].reshape(H, W).any(axis=1))[0]; rows.append((yy.min() / H * 100, yy.max() / H * 100))
    elif d.any(): diff_out.append(i)
na = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', app], capture_output=True, text=True).stdout.strip().strip(','))
no = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip().strip(','))
print(f"{os.path.basename(out)}: frames {no} (approved {na}) | changed window {len(win)} frames | frames outside the window that differ: {len(diff_out)} {diff_out[:6]}"
      f" | frames inside with no change: {len(same_in)} {same_in[:6]}" + (f" | new caption rows {min(r[0] for r in rows):.1f}%-{max(r[1] for r in rows):.1f}% of the height" if rows else ''))
def au(p): return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vn', '-f', 's16le', '-'], capture_output=True).stdout
print('   sound identical:', au(app) == au(out), '| OK' if (no == na and not diff_out and not same_in) else '| CHECK THIS')
