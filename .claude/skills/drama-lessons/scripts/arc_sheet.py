"""Arc sheet: the whole cut as pictures, to read the ad's look without sound (R46, craft.md 9, standing step 8).
    python3 arc_sheet.py <cut.mp4> [--turn <seconds>] [--skip <seconds>] [--shots] [--cols 8]
Writes tmp/<name>_arc.png: the middle frame of every shot in story order, numbered, with its time; a white bar marks
the turn. Prints brightness (0 to 255), warmth (red minus blue), colour (saturation) and contrast (5th to 95th
percentile of brightness) for the part before and after the turn; --shots prints them per shot.
--turn  the second where the story turns (the decision, the product); without it the first and the last third of
        the cut are compared. --skip leaves a cold open of that many seconds out of the numbers (it stays on the sheet).
A WARN only says the measured direction runs against the colour arc of craft.md 4 (the result warmer, softer and no
darker than the problem) by more than 10 units; a smaller difference is noise. It is a pointer for the eye, not a
verdict: a brief's light or the ad's own look may want it, and a cut of one scene has no arc to measure."""
import os, sys
import numpy as np, cv2

a = sys.argv[1:]
if not a or a[0].startswith("--"): sys.exit(__doc__)
def opt(name, default=None):
    return float(a[a.index(name) + 1]) if name in a else default
f = a[0]; turn = opt("--turn"); skip = opt("--skip", 0.0); cols = int(opt("--cols", 8))

cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 24
prev = None; i = 0; cuts = [0]
while True:                                    # pass 1: shot changes, the same measure as flash_check.py
    ok, x = cap.read()
    if not ok: break
    g = cv2.resize(x, (96, 170)).astype(np.float32)
    if prev is not None and float(np.abs(g - prev).mean()) > 22: cuts.append(i)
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
