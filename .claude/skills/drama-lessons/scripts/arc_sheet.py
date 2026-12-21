"""Arc sheet: the whole cut as pictures, to read the ad's look without sound (R46, craft.md 9, standing step 8).
    python3 arc_sheet.py <cut.mp4> [--turn <seconds>] [--skip <seconds>] [--shots] [--cols 8] [--sections <s,s,...>]
Writes tmp/<name>_arc.png: the middle frame of every shot in story order, numbered, with its time; a white bar marks
the turn. Prints brightness (0 to 255), warmth (red minus blue), colour (saturation) and contrast (5th to 95th
percentile of brightness) for the part before and after the turn; --shots prints them per shot.
--turn  the second where the story turns (the decision, the product); without it the first and the last third of
        the cut are compared. --skip leaves a cold open of that many seconds out of the numbers (it stays on the sheet).
A WARN only says the measured direction runs against the colour arc of craft.md 4 (the result warmer, softer and no
darker than the problem) by more than 10 units; a smaller difference is noise. It is a pointer for the eye, not a
verdict: a brief's light or the ad's own look may want it, and a cut of one scene has no arc to measure.
The benchmark's checks (R48 to R50, reference/benchmark.md), pointers for the eye and the ear, not verdicts:
PACE   with --sections (the start of every section in seconds, from plan.json "beats"): shots, median and longest
       shot of each section against R49.
DIP    every dip to black with its frames out, black and in; a CHECK line when the repeats differ (R48 wants them
       identical).
MATCH  the five largest jumps in brightness or warmth (over 20) at hard cuts, from the middle frames: inside one scene
       match them in the finishing grade (within about 12 and 10) or name the light that moves them; a new place may
       differ (R50, craft.md 4). What fills a shot moves these numbers too, so the eye decides on the sheet.
LEVEL  every stretch whose 10 s windows sit more than 6 LU under the cut's integrated loudness: a planned silence, or a
       hole to lift (R50, process.md 7 Levels). Needs ffmpeg; a cut without sound is skipped."""
import os, re, subprocess, sys
import numpy as np, cv2

a = sys.argv[1:]
if not a or a[0].startswith("--"): sys.exit(__doc__)
def opt(name, default=None):
    return float(a[a.index(name) + 1]) if name in a else default
f = a[0]; turn = opt("--turn"); skip = opt("--skip", 0.0); cols = int(opt("--cols", 8))

cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 24
prev = None; i = 0; cuts = [0]; lum = []
while True:                                    # pass 1: shot changes, the same measure as flash_check.py
    ok, x = cap.read()
    if not ok: break
    g = cv2.resize(x, (96, 170)).astype(np.float32)
    if prev is not None and float(np.abs(g - prev).mean()) > 22: cuts.append(i)
    lum.append(float((0.114 * g[:, :, 0] + 0.587 * g[:, :, 1] + 0.299 * g[:, :, 2]).mean()))   # brightness per frame
    prev = g; i += 1
cap.release()
if i == 0: sys.exit(f"cannot read {f}")
shots = [(s, e) for s, e in zip(cuts, cuts[1:] + [i]) if e - s >= 6]      # a flash frame is not a shot (flash_check reports it)
want = {(s + e) // 2: k for k, (s, e) in enumerate(shots)}

TW, TH = 144, 256
thumbs = [None] * len(shots); stats = [None] * len(shots)
cap = cv2.VideoCapture(f); j = 0
while want:                                    # pass 2: the middle frame of every shot
    ok, x = cap.read()
    if not ok: break
    k = want.pop(j, None)
    if k is not None:
        t = cv2.resize(x, (TW, TH), interpolation=cv2.INTER_AREA); thumbs[k] = t
        b, g_, r = [c.astype(np.float32) for c in cv2.split(t)]
        y = 0.299 * r + 0.587 * g_ + 0.114 * b
        sat = cv2.cvtColor(t, cv2.COLOR_BGR2HSV)[:, :, 1].astype(np.float32)
        stats[k] = (float(y.mean()), float(r.mean() - b.mean()), float(sat.mean()), float(np.percentile(y, 95) - np.percentile(y, 5)))
    j += 1
cap.release()
keep = [k for k in range(len(shots)) if thumbs[k] is not None]
shots = [shots[k] for k in keep]; thumbs = [thumbs[k] for k in keep]; stats = [stats[k] for k in keep]
times = [s / fps for s, e in shots]; total = i / fps

# ---- the sheet -------------------------------------------------------------------------------------
PAD, LAB = 4, 18
rows = -(-len(shots) // cols)
sheet = np.full((rows * (TH + LAB + PAD) + PAD, cols * (TW + PAD) + PAD, 3), 24, np.uint8)
turn_k = next((k for k, t in enumerate(times) if turn is not None and t >= turn), None)
for k, t in enumerate(thumbs):
    x0 = PAD + (k % cols) * (TW + PAD); y0 = PAD + (k // cols) * (TH + LAB + PAD)
    sheet[y0 + LAB:y0 + LAB + TH, x0:x0 + TW] = t
    cv2.putText(sheet, f"{k + 1}  {int(times[k] // 60)}:{times[k] % 60:04.1f}", (x0 + 2, y0 + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (230, 230, 230), 1, cv2.LINE_AA)
    if k == turn_k: sheet[y0:y0 + LAB + TH, max(x0 - PAD, 0):x0 - 1] = 255
os.makedirs("tmp", exist_ok=True)
out = os.path.join("tmp", os.path.splitext(os.path.basename(f))[0] + "_arc.png")
cv2.imwrite(out, sheet)

# ---- the numbers -----------------------------------------------------------------------------------
NAMES = ("bright", "warmth", "colour", "contrast")
FLOOR = 10      # smaller differences are noise: which face fills a shot moves the numbers more than that in a short cut
def part(sel):
    rows_ = [stats[k] for k in sel]
    w = np.array([shots[k][1] - shots[k][0] for k in sel], float)          # weighted by shot length
    return [float(np.average([r[c] for r in rows_], weights=w)) for c in range(4)] if rows_ else None
if "--shots" in a:
    print(" shot   time   " + "  ".join(f"{n:>8s}" for n in NAMES))
    for k, s in enumerate(stats):
        print(f"{k + 1:5d} {int(times[k] // 60):2d}:{times[k] % 60:04.1f} " + "  ".join(f"{v:8.1f}" for v in s))
if turn is not None:
    before = [k for k, t in enumerate(times) if skip <= t < turn]; after = [k for k, t in enumerate(times) if t >= turn]
    label = f"before {turn:.0f} s | after"
else:
    before = [k for k, t in enumerate(times) if skip <= t < skip + (total - skip) / 3]
    after = [k for k, t in enumerate(times) if t >= total - (total - skip) / 3]
    label = "first third | last third (no --turn given)"
pb, pa = part(before), part(after)
print(f"{f}: {total:.1f} s, {len(shots)} shots, sheet {out}")
warn = []
if pb and pa:
    print(f"  {label}: " + ", ".join(f"{n} {b_:.0f} > {a_:.0f} ({a_ - b_:+.0f})" for n, b_, a_ in zip(NAMES, pb, pa)))
    if pb[1] - pa[1] > FLOOR: warn.append(f"the result is cooler than the problem (warmth {pb[1]:.0f} to {pa[1]:.0f})")
    if pa[3] - pb[3] > FLOOR: warn.append(f"the result is harder than the problem (contrast {pb[3]:.0f} to {pa[3]:.0f})")
    if pb[0] - pa[0] > FLOOR: warn.append(f"the result is darker than the problem (brightness {pb[0]:.0f} to {pa[0]:.0f})")
else:
    print("  not enough shots on both sides to compare")
for w in warn: print(f"WARN arc     {w}; look at the sheet: is that the ad's look or a drift? (craft.md 4 and 9)")
print("ARC SHEET: " + (f"{len(warn)} pointer(s) for the eye" if warn else "direction as the colour arc of craft.md 4") + "; read the sheet with the sound off against plan.json \"look\"")

# ---- the benchmark's checks (R48 to R50, reference/benchmark.md) --------------------------------------
def mmss(t): return f"{int(t // 60)}:{t % 60:04.1f}"
lum = np.array(lum); n = len(lum)
sections = "--sections" in a
if sections:                                   # PACE: the median shot of every section (R49)
    starts = sorted(float(v) for v in a[a.index("--sections") + 1].split(",") if v.strip())
    edges = [0.0] + [s for s in starts if 0 < s < total] + [total]
    for s0, s1 in zip(edges, edges[1:]):
        d = [(e - s) / fps for (s, e), t in zip(shots, times) if s0 <= t < s1]
        if d: print(f"PACE   {mmss(s0)}-{mmss(s1)}: {len(d)} shots, median {np.median(d):.1f} s, longest {max(d):.1f} s")
    print("       R49: a conflict 1.3 to 2.3 s, dialogue 2.5 to 3.7 s, a montage 2 to 4 s a day, the payoff 2 s or less, one hold of 6 to 10 s at the turn")

dips = []; k = 0                               # DIP: every dip to black, frames out, black and in (R48)
while k < n:
    if lum[k] >= 12: k += 1; continue
    b0 = k
    while k < n and lum[k] < 12: k += 1
    b1 = k
    pre = float(np.median(lum[max(0, b0 - 25):max(1, b0 - 10)])) if b0 > 10 else 0.0
    post = float(np.median(lum[min(n - 1, b1 + 10):min(n, b1 + 25)])) if b1 + 10 < n else 0.0
    o = 0
    while pre > 20 and o < 30 and b0 - o - 1 >= 0 and lum[b0 - o - 1] < 0.92 * pre: o += 1
    q = 0
    while post > 20 and q < 30 and b1 + q < n and lum[b1 + q] < 0.92 * post: q += 1
    dips.append((b0, b1, o, q))
inner = [d for d in dips if d[0] > 0 and d[1] < n]
for b0, b1, o, q in dips:
    where = "the start" if b0 == 0 else "the end" if b1 == n else mmss(b0 / fps)
    print(f"DIP    at {where}: {o} frames out, {b1 - b0} black, {q} in")
dip_check = 0
if len(inner) >= 2:
    spread = [max(v) - min(v) for v in zip(*[(o, b1 - b0, q) for b0, b1, o, q in inner])]
    if spread[0] > 3 or spread[1] > 3 or spread[2] > 4:
        dip_check = 1
        print(f"CHECK  the dips differ (out by {spread[0]}, black by {spread[1]}, in by {spread[2]} frames): R48 wants every repeat of a device identical")

jumps = []                                     # MATCH: the largest brightness and warmth jumps at hard cuts (R50)
for k in range(len(shots) - 1):
    e0, s1 = shots[k][1], shots[k + 1][0]
    if s1 > e0: continue                       # a flash or a short insert between: a transition, not a match
    if lum[max(0, e0 - 8):min(n, s1 + 8)].min() < 20: continue                 # a dip: a change of scene
    db = stats[k + 1][0] - stats[k][0]; dw = stats[k + 1][1] - stats[k][1]
    if max(abs(db), abs(dw)) > 20: jumps.append((max(abs(db), abs(dw)), k, s1, db, dw))
# The middle frame's mean also moves with what fills the shot (a dark coat, a window): measured on the benchmark, a
# 12-unit limit flags three of four cuts. So only the five largest jumps are listed, for the eye to judge on the sheet.
nmatch = len(jumps)
for _, k, s1, db, dw in sorted(sorted(jumps, reverse=True)[:5], key=lambda j: j[2]):
    print(f"MATCH  cut at {mmss(s1 / fps)} (shot {k + 1} > {k + 2}): brightness {stats[k][0]:.0f} > {stats[k + 1][0]:.0f} ({db:+.0f}), warmth {stats[k][1]:.0f} > {stats[k + 1][1]:.0f} ({dw:+.0f})")
if nmatch: print(f"       the largest of {nmatch} jump(s) over 20: inside one scene match them within about 12 brightness and 10 warmth in the finishing grade, or name the light that moves them; a new place may differ (R50, craft.md 4)")

holes = []                                     # LEVEL: 10 s windows more than 6 LU under the cut (R50)
os.makedirs("tmp", exist_ok=True); st_file = os.path.join("tmp", "arc_sheet_level.txt")
try:
    r = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-i", f, "-vn", "-af",
                        f"ebur128=metadata=1,ametadata=mode=print:key=lavfi.r128.S:file={st_file}", "-f", "null", "-"],
                       capture_output=True, text=True)
except FileNotFoundError:
    r = None
integ = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", r.stderr, re.M) if r is not None else []
if r is not None and r.returncode == 0 and integ and os.path.exists(st_file):
    I = float(integ[-1]); ts, S = [], []; t_ = None
    for line in open(st_file):
        m = re.search(r"pts_time:([\d.]+)", line)
        if m: t_ = float(m.group(1)); continue
        m = re.search(r"lavfi\.r128\.S=(\S+)", line)
        if m and t_ is not None:
            v = float(m.group(1)) if m.group(1) not in ("-inf", "inf", "nan") else -70.0
            ts.append(t_); S.append(max(v, -70.0))
    ts, S = np.array(ts), np.array(S)
    w0 = 0.0
    while len(ts) and w0 + 10 <= ts[-1] + 0.05:
        sel = (ts >= w0) & (ts < w0 + 10)
        if sel.any():
            L = 10 * np.log10(np.mean(10 ** (S[sel] / 10)))
            if L < I - 6:
                if holes and w0 <= holes[-1][1]: holes[-1] = (holes[-1][0], w0 + 10, min(holes[-1][2], L))
                else: holes.append((w0, w0 + 10, L))
        w0 += 1.0
    for h0, h1, L in holes:
        print(f"LEVEL  {mmss(h0)}-{mmss(min(h1, total))} sits {I - L:.0f} LU under the cut ({L:.0f} against {I:.0f} LUFS): a planned silence? otherwise lift it (R50, process.md 7 Levels)")
else:
    print("LEVEL  no sound measured (no audio stream, or ffmpeg missing)")
print(f"BENCHMARK: {len(inner)} dip(s){' that differ' if dip_check else ''}, {nmatch} match jump(s), {len(holes)} level hole(s)"
      + ("" if sections else "; add --sections for the pace of R49") + "; read them against R48 to R50 and reference/benchmark.md")
