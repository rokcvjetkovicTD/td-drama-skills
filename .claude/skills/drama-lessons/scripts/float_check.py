#!/usr/bin/env python3
"""Does the camera float in a shot that should be held? Every shot of a clip, or of a cut, measured without a hand-made region.

    python3 float_check.py <clip.mp4> [<clip id>]     a raw or finished clip; with the clip id (run from the ad folder) the rows
                                                      of prompts/<clip id>.txt say which shots were asked to move
    python3 float_check.py --edl <edl.json>           every shot of a cut made with intercut.py, on the pictures it uses

Why: HappyWan lets the frame travel 7 to 17 px in 5 to 7 s although the prompt says locked off, with almost no jitter
(C20_DANCE_EN, 2026-12-28: five of nine clips; the editor: "closeupov in premikov kamere je malo prevec"). shake_check.py
needs a region drawn by hand, so nobody ran it; scene_check.py clip now runs this script on every clip.

How: the people of each shot are found with the detector of people_check.py (the large ones; small villagers in the
background count as room). What is left is tried as up to three boxes of room: the band above the heads and the strips to
the left and right of the people. Each box is followed on its own (phase correlation, as shake_check.py does) and read in
pixels at 480 px width: drift = how far the frame travels over the shot, jitter = the shake around the smooth path. A box
without detail cannot be followed and is left out. The steps are measured as camera_motion.py measures them, so the numbers
are the ones shake_check.py and steady_shots.py give for the same region. Boxes that disagree (2 px against 40 px): the larger one holds something
that moves (hair, a shoulder, a door), the smallest is the camera.
  held shot, drift over 4 px      WARN float with the ready steady_shots.py line (a held shot stays under 2 px); a file that
                                  is already *_steady and keeps up to 8 px gets a note: a slow zoom or parallax stays
  held shot, drift over 40 px     WARN float: a move nobody asked for, too far to lock (cut around it or make it again)
  jitter over 0.3 px              WARN shake (handheld look) in a held shot; a row that was asked to move warns over 0.5 px
                                  and gets a smoothing (C20_DANCE_EN S04d, a push-in: 1.10 px raw, 0.39 after smoothing
                                  0.8, 0.30 after 1.5 at twice the zoom: about 0.3 px is the floor in a push-in)
  a row asked to move             a note with its numbers, no fault (push-in, pull-back, pan, tilt, slide, follow, lead, arc, whip pan, orbit)
  people fill the frame           a note: a close shot cannot be read this way; draw a box of room for shake_check.py
                                  (the hood above her: b45,0,100,12) or judge it by eye
Shots under 1 s are skipped. About 3 s a shot."""
import json, os, re, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from camera_motion import jitter_drift, zero
W480 = 480
MOVE = re.compile(r"glides|push[- ]?in|pull[- ]?back|pulls back|pans?\b|tilts?\b|slides?\b|follows|leads\b|tracks\b|dolly|alongside|travels|smooth arc", re.I)

def read(path, a=None, b=None):
    """frames a..b of a video, 480 px wide, gray float32 and colour, and the fps"""
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    if a: cap.set(cv2.CAP_PROP_POS_FRAMES, a)
    col = []; k = a or 0
    while b is None or k < b:
        ok, f = cap.read()
        if not ok: break
        h, w = f.shape[:2]
        if w != W480: f = cv2.resize(f, (W480, int(round(h * W480 / w / 2)) * 2), interpolation=cv2.INTER_AREA)
        col.append(f); k += 1
    cap.release(); return col, fps

def cuts(col):
    """the clip's own hard cuts: isolated spikes of the frame difference"""
    s = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (64, 114), interpolation=cv2.INTER_AREA).astype(np.float32) for f in col]
    d = [0.0] + [float(np.abs(s[i] - s[i - 1]).mean()) for i in range(1, len(s))]
    return [i for i in range(2, len(d) - 2) if d[i] > 14 and d[i] > 2.2 * max(d[i - 1], d[i + 1], 1e-3)]

_net = None
def big_people(col):
    """the union of the large people of five frames of a shot, in percent of the frame: (x0, y0, x1, y1) or None"""
    global _net
    import people_check as pc
    if _net is None: _net = pc.net()
    bx = []
    for k in np.linspace(0, len(col) - 1, 5).astype(int):
        for x0, y0, x1, y1, s in pc.people(_net, col[k], conf=.30):
            if (x1 - x0) * (y1 - y0) >= .04 or (y1 - y0) >= .35: bx.append((x0, y0, x1, y1))     # small figures far away are room
    if not bx: return None
    a = np.array(bx) * 100; return float(a[:, 0].min()), float(a[:, 1].min()), float(a[:, 2].max()), float(a[:, 3].max())

def boxes_of_room(p):
    """up to three boxes that show only room, in percent, with the region word steady_shots.py takes"""
    if p is None: return [((0, 0, 100, 100), "full")]
    x0, y0, x1, y1 = p; out = []
    top = int(y0 - 2)
    if top >= 4: out.append(((0, 0, 100, top), f"top{top}"))
    lx = int(x0 - 3)
    if lx >= 9: out.append(((0, 0, lx, 72), f"b0,0,{lx},72"))
    rx = int(np.ceil(x1 + 3))
    if 100 - rx >= 9: out.append(((rx, 0, 100, 72), f"b{rx},0,100,72"))
    return out

def follow(gray, box):
    """the path of one box through the shot (px) and how sure each step was"""
    h, w = gray[0].shape; x0, y0, x1, y1 = int(w * box[0] / 100), int(h * box[1] / 100), int(w * box[2] / 100), int(h * box[3] / 100)
    win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F); d = [(0.0, 0.0)]; r = []
    zx, zy = zero(x1 - x0, y1 - y0)                                # OpenCV's half pixel on a side padded to an odd length (camera_motion.py)
    for i in range(1, len(gray)):
        a = gray[i - 1][y0:y1, x0:x1]; b = gray[i][y0:y1, x0:x1]
        (dx, dy), resp = cv2.phaseCorrelate(a - a.mean(), b - b.mean(), win); dx -= zx; dy -= zy
        ok = abs(dx) < 12 and abs(dy) < 12; d.append((dx, dy) if ok else (0.0, 0.0)); r.append(resp if ok else 0.0)
    detail = float(np.median([gray[k][y0:y1, x0:x1].std() for k in (0, len(gray) // 2, len(gray) - 1)]))
    return np.cumsum(np.array(d), axis=0), float(np.median(r)) if r else 0.0, detail

def measure(col, fps):
    """one shot: (kind, drift px, jitter px, region word, share of the frame that is room, note)"""
    gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in col]
    p = big_people(col); cand = boxes_of_room(p); res = []
    for box, word in cand:
        P, sure, detail = follow(gray, box)
        if sure < .08 or detail < 4: continue                      # a plain wall or a blur: nothing to follow
        j, d = jitter_drift(P, fps); res.append((d, j, word, (box[2] - box[0]) * (box[3] - box[1]) / 100))
    if not res: return ("close", 0, 0, "", 0, "people fill the frame" if p else "nothing to follow in the picture")
    res.sort(); d, j, word, share = res[0]
    note = ""
    if len(res) > 1 and res[-1][0] > max(3 * d, d + 8): note = f"{res[-1][2]} reads {res[-1][0]:.0f} px: something moves in it, the camera is the smaller number"
    return ("room", d, j, word, share, note)

def rows_of(cid):
    """[(t0, t1, moves?)] from prompts/<cid>.txt: a row moves when its own text or its SETUP line asks for a move"""
    f = f"prompts/{cid}.txt"
    if not os.path.exists(f): return []
    t = open(f, encoding="utf-8").read()
    setups = {m.group(1): bool(MOVE.search(m.group(2))) and "locked off" not in m.group(2) for m in re.finditer(r"^SETUP (\w+): (.*)$", t, re.M)}
    out = []
    for m in re.finditer(r"^(\d\d\.\d\d)-(\d\d\.\d\d) \| (.*)$", t, re.M):
        s = re.match(r"SETUP (\w+)", m.group(3)); mv = bool(s and setups.get(s.group(1))) or bool(re.search(r"the camera (glides|pushes|pulls|pans|tilts|slides|follows|leads|tracks|comes|moves|travels)", m.group(3), re.I))
        out.append((float(m.group(1)), float(m.group(2)), mv))
    return out

def judge(kind, d, j, word, share, note, moves, label, t0, t1, src, out):
    """prints the line of one shot; returns the number of WARNs"""
    if kind == "close":
        print(f"   {label}  close shot: {note}; draw a box of room for shake_check.py or judge it by eye"); return 0
    tail = f"on {word} ({share:.0f} percent of the frame)" + (f"; {note}" if note else "")
    print(f"   {label}  {'moves' if moves else 'held '}  drift {d:5.1f} px  jitter {j:.2f} px  {tail}")
    n = 0; st = os.path.join(HERE, "steady_shots.py"); done = src == out
    if done:                                                       # an already steadied file is never written over itself: the line starts from its raw
        raw = src.replace("_steady", ""); src = raw if os.path.exists(raw) else "<the raw clip>"
    if moves:
        # a push-in reads 0.3 to 0.4 px even when it is smooth (the band scales while it is followed): the floor of this measure
        if j > .5 and done: print(f"WARN shake  {label}: the asked move still shakes {j:.2f} px after smoothing: smooth the raw again with a longer window (the zoom grows with it): python3 \"{st}\" {src} {out} \"{t0:.2f}-{t1:.2f}:{word}:1.5:move\""); n += 1
        elif j > .5: print(f"WARN shake  {label}: the asked move shakes {j:.2f} px around its path: python3 \"{st}\" {src} {out} \"{t0:.2f}-{t1:.2f}:{word}:0.8:move\""); n += 1
        else: print(f"note  {label}: the row asks for a camera move ({d:.0f} px, jitter {j:.2f} px): no fault")
    else:
        if d > 40: print(f"WARN float  {label}: the camera travels {d:.0f} px in a shot written as held (jitter {j:.2f} px): a move the prompt did not ask for; too far to lock (the zoom would be {100 * d / 480:.0f} percent): cut around it, smooth it with \"{t0:.2f}-{t1:.2f}:{word}:0.8:move\", or make the shot again"); n += 1
        elif d > 4 and done and d <= 8: print(f"note  {label}: already locked; the {d:.1f} px left are a slow zoom or parallax, which a lock cannot take out")
        elif d > 4: print(f"WARN float  {label}: the camera floats {d:.1f} px in a held shot (a held shot stays under 2 px; jitter {j:.2f} px): python3 \"{st}\" {src} {out} \"{t0:.2f}-{t1:.2f}:{word}\""); n += 1
        elif j > .3: print(f"WARN shake  {label}: jitter {j:.2f} px in a held shot: python3 \"{st}\" {src} {out} \"{t0:.2f}-{t1:.2f}:{word}\""); n += 1
    return n

def clip(path, cid=None):
    col, fps = read(path); c = [0] + cuts(col) + [len(col)]; rows = rows_of(cid) if cid else []; n = 0
    print(f"{path}: {len(col)} frames, {len(c) - 1} shot(s)" + (f", rows of prompts/{cid}.txt" if rows else ""))
    stem, ext = os.path.splitext(path); out = path if stem.endswith("_steady") else f"{stem}_steady{ext}"
    for a, b in zip(c[:-1], c[1:]):
        if b - a < fps: continue
        t0, t1 = a / fps, b / fps; mid = (t0 + t1) / 2
        moves = any(x[2] for x in rows if x[0] <= mid < x[1])
        n += judge(*measure(col[a + 1:b - 1], fps), moves, f"{t0:6.2f}-{t1:6.2f} s", t0, t1, path, out)
    print(f"{os.path.basename(path)}: FLOAT CHECK " + ("OK" if not n else f"{n} WARNING(S)"))

def edl(path):
    E = json.load(open(path)); pics = E.get("pics", {}); n = 0; t = 0.0
    plan = json.load(open("plan.json")) if os.path.exists("plan.json") else {}
    take = {c["id"]: c.get("take") for l in plan.get("locations", []) for c in l.get("clips", []) if c.get("take")}
    print(f"{path}: {len(E['shots'])} shots")
    for i, s in enumerate(E["shots"], 1):
        L = s["out"] - s["in"]; src = s.get("pic") or pics.get(s.get("clip")) or (f"raw/{s['clip']}_clean.mp4" if os.path.exists(f"raw/{s.get('clip')}_clean.mp4") else take.get(s.get("clip")))
        if s.get("pic") or not src or not os.path.exists(src) or L < 1: t += L; continue
        cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 24; cap.release()
        col, fps = read(src, int(round(s["in"] * fps)) + 1, int(round(s["out"] * fps)) - 1)
        if len(col) < fps * .8: t += L; continue
        rows = rows_of(s["clip"]); mid = (s["in"] + s["out"]) / 2; moves = any(x[2] for x in rows if x[0] <= mid < x[1])
        stem, ext = os.path.splitext(src); out = src if stem.endswith("_steady") else f"{stem}_steady{ext}"
        n += judge(*measure(col, fps), moves, f"shot {i:2d} at {int(t // 60)}:{t % 60:04.1f} ({s['clip']} {s['in']:.2f}-{s['out']:.2f})", s["in"], s["out"], src, out)
        t += L
    print(f"{os.path.basename(path)}: FLOAT CHECK " + ("OK" if not n else f"{n} WARNING(S)"))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--edl": edl(a[1])
    else: clip(a[0], a[1] if len(a) > 1 else None)
