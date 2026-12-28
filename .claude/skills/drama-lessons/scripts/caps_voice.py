"""Before a final goes out: is a caption on the screen for as long as somebody speaks? The burned captions, found in the
pixels, against the LOUDNESS of the voice layer (C20_NEIGHBOUR_EN, 2026-12-28: "Christmas Eve, five o'clock," left the
screen 0.7 s before "five o'clock" was said; six captions of a locked film left or came at the wrong time. caption_sync.py
looks only at a caption's start and the word times of a transcript stretch over the pauses, so neither saw it).

    python3 caps_voice.py <film.mp4> <voice.wav>[@seconds] [<more voice.wav>@seconds ...] [--words w.json] [--floor -38]

voice.wav: the dialogue alone on the film's time line (a stem: ASM_STEMS=tmp/x of assemble_sync.py writes x_dia.wav);
@seconds: where a layer of its own starts in the film (a phone voice). --words: [[start, end, word, ...], ...], printed
beside a finding. No clean picture and no list of captions is needed: letters are white pixels with a dark rim.
Prints  UNCAPTIONED  voice of 0.2 s or more with no caption (a word: lengthen or add the caption with caps_patch.py;
a laugh, a sob, a "hm": nothing to do),  EARLY  a caption 0.35 s or more before its voice (caps_reburn.py),
SILENT  a caption with no voice under it (a voice layer is missing, or a leftover caption)."""
import subprocess, sys, json, math, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
def opt(k, d=None):
    if k not in sys.argv: return d
    i = sys.argv.index(k); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
WORDS = json.load(open(opt('--words'))) if '--words' in sys.argv else []; FLOOR = float(opt('--floor', -38)); V, LAY = sys.argv[1], sys.argv[2:]
W, H, NB = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,nb_read_packets', '-of', 'csv=p=0', V], capture_output=True, text=True).stdout.strip().strip(',').split(',')
W, H, NB = int(W), int(H), int(NB); y0, y1 = int(H * .5), int(H * .85); need = 60 * W * H / (480 * 854); K = np.ones((5, 5), np.uint8)
def letters(ab):                       # per frame: letter pixels, and whether the text is another one than on the frame before
    a, b = ab; p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-ss', f'{max(0, a - .5) / 24:.5f}', '-i', V, '-frames:v', str(b - a), '-an', '-vf', f'crop={W}:{y1 - y0}:0:{y0},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    out = []; old = None; n = W * (y1 - y0)
    for _ in range(a, b):
        r = p.stdout.read(n)
        if len(r) < n: break
        y = np.frombuffer(r, np.uint8).reshape(-1, W); t = ((y > 225).astype(np.uint8) & cv2.dilate((y < 45).astype(np.uint8), K)).astype(bool); s = int(t.sum())
        out.append((s, old is not None and s > need and int((t & old).sum()) < .5 * max(s, int(old.sum())))); old = t
    p.kill(); return out
q = [NB * i // 4 for i in range(5)]
with ThreadPoolExecutor(4) as ex: L = [x for part in ex.map(letters, zip(q, q[1:])) for x in part]
if len(L) < NB: sys.exit(f'FAIL only {len(L)} of {NB} frames could be read')
caps = []                              # [first frame, last frame]
for i, (s, new) in enumerate(L):
    if s <= need: continue
    if caps and caps[-1][1] == i - 1 and not new: caps[-1][1] = i
    else: caps.append([i, i])
caps = [c for c in caps if c[1] - c[0] >= 5]
N = math.ceil(NB / 24 * 100) + 1; lev = np.full(N, -120.)
for l in LAY:
    f, _, at = l.partition('@'); x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); k = len(x) // 480
    e = 20 * np.log10(np.sqrt((x[:k * 480].reshape(k, 480) ** 2).mean(1)) + 1e-6); e -= np.percentile(e[e > -60], 99) + 6 if (e > -60).any() else 0; o = round(float(at or 0) * 100); m = min(k, N - o); lev[o:o + m] = np.maximum(lev[o:o + m], e[:m])
def runs(b): d = np.diff(np.r_[0, b.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))
v = lev > FLOOR
for a, b in runs(~v):
    if b - a < 8: v[a:b] = True
voice = [(a / 100, b / 100) for a, b in runs(v) if b - a >= 6]; T = lambda s: f'{int(s // 60)}:{s % 60:05.2f}'; bad = 0
print(f'{V}: {len(caps)} captions, {len(voice)} stretches of voice')
cov = np.zeros(N, bool)
for a, b in caps: cov[int(a / 24 * 100):math.ceil((b + 1) / 24 * 100)] = True
for a, b in voice:
    for c, d in runs(~cov[round(a * 100):round(b * 100)]):
        if d - c < 20: continue
        s, f = a + c / 100, a + d / 100; before = [s - (y + 1) / 24 for x, y in caps if (y + 1) / 24 <= s + .06]; after = [x / 24 - f for x, y in caps if x / 24 >= f - .06]
        print(f'UNCAPTIONED {T(s)}-{T(f)} {f - s:.2f} s, loudest {lev[round(s * 100):round(f * 100)].max():.0f} dB; a caption ended {min(before, default=99):.2f} s before, the next comes {min(after, default=99):.2f} s after; words {[w[2] for w in WORDS if w[1] > s - .05 and w[0] < f + .05]}'); bad += 1
for a, b in caps:
    a, b = a / 24, (b + 1) / 24; u = [x for x in voice if x[1] > a and x[0] < b]
    if not u: print(f'SILENT      {T(a)}-{T(b)}: no voice under this caption'); bad += 1
    elif u[0][0] - a >= .35: print(f'EARLY       {T(a)}-{T(b)}: the voice starts {u[0][0] - a:.2f} s after the caption'); bad += 1
print('CAPS VOICE ' + ('OK' if not bad else f'{bad} PLACE(S) TO LOOK AT'))
