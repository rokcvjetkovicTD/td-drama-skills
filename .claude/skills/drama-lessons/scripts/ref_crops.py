"""Location references for every camera setup, cut from the wide stills of the place (standing step 4, reference/process.md
section 3). Every view of the place comes from the same picture, so the houses, the tree and the furniture stay the same.
Run from the ad folder:
    python3 ref_crops.py blocking/<Lxx>_setups.json [--only A,B] [--force]        with a Blender set: fitted crops
    python3 ref_crops.py blocking/<Lxx>_setups.json locations/<Lxx>_master.png    without one: crops by size

Fitted crops: the setups file names one or more wide stills and the camera each was made from (blender_set.py renders their
empty blockouts from the same entry):
    "masters": {"N": {"image": "locations/L04_masterN.png", "cam": [0.3, -6.55, 1.3], "aim": [0.35, -2.3, 1.95], "lens": 26,
                      "size": [2880, 2880], "hide": []},  "W": {...}}          lens: 36 mm on the picture's longer side
For each setup the edges of the set's furniture are projected through the setup's camera and through each wide's camera (a
point another piece hides does not count); one scale and one shift that lay the first on the second are the crop. The wide
that fits best is taken; "master": "W" on a setup forces one, "crop": {"x", "y", "h"} (below) places it by hand.
Writes locations/<Lxx>_set_<setup>.png (1440x2560, softened for 50 mm and longer) and tmp/refs_jpg/<Lxx>_set_<setup>.jpg,
blocking/<Lxx>_plates.json (the crops) and tmp/<Lxx>_plates.jpg: every Blender view beside its crop, with the planned
heads drawn on it (head_plan.py). LOOK at it. A still
that this script did not make is kept (--force replaces it). It warns when the wide shows the place from another side, when
the fit is loose, and when the crop is too small: that setup needs its own still.

Crops by size: per setup, optional "crop": {"x": 0.30, "y": 0.55, "h": 1.0}: the crop centre as fractions of the
master's width and height, and the crop height as a fraction of the master height (1.0 = full height, 0.5 = a closer
view). Defaults by size: WS and MWS h 1.0, MS h 0.75, MCU and CU h 0.55, centred. INSERT setups get no crop (make the
insert reference as its own image).
Writes locations/<Lxx>_<setup>.png (9:16) and locations/<Lxx>_crops.png (all crops side by side to check), and warns
when a crop is under 900 px tall (below the 480p video's own height: too soft: make that view as a Seedream edit of the crop instead)."""
import json, math, os, subprocess, sys
import head_plan
from concurrent.futures import ThreadPoolExecutor


def box_edges(f):
    """points on the edges of a furniture piece in world metres, about every metre; a round piece gives its axis"""
    w, d, h, z = f.get("w", .5), f.get("d", .5), f.get("h", .75), f.get("z", 0.); a = math.radians(f.get("rot", 0)); ca, sa = math.cos(a), math.sin(a)
    if f.get("shape", "box") != "box": loc = [(0, 0, z + h * t) for t in (0, .25, .5, .75, 1)]
    else:
        c = [(x, y, q) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2) for q in (z, z + h)]; loc = []
        for i in range(8):
            for j in range(i + 1, 8):
                if sum(abs(p - q) > 1e-9 for p, q in zip(c[i], c[j])) == 1:
                    n = min(60, max(1, math.ceil(math.dist(c[i], c[j])))); loc += [tuple(p + (q - p) * t / n for p, q in zip(c[i], c[j])) for t in range(n + 1)]
    return [(f["x"] + ca * x - sa * y, f["y"] + sa * x + ca * y, q) for x, y, q in loc]


def room_pieces(D):
    """the corners, doors and windows of a closed room as thin pieces: landmarks like the furniture"""
    R = {"w": 5., "d": 4.5, "h": 2.6, "doors": [], "windows": [], "open_walls": [], **D.get("room", {})}; W, DP, H = R["w"], R["d"], R["h"]; out = []; shut = [s for s in "NSEW" if s not in R["open_walls"]]
    at = {"N": lambda a: (a, DP / 2), "S": lambda a: (a, -DP / 2), "E": lambda a: (W / 2, a), "W": lambda a: (-W / 2, a)}
    for kind, sill0 in (("doors", 0.), ("windows", .9)):
        for o in R[kind]:
            if o.get("wall") in shut:
                x, y = at[o["wall"]](o["at"]); ns = o["wall"] in "NS"; out.append(dict(name=kind[:-1], x=x, y=y, z=o.get("sill", sill0), w=o["width"] if ns else .02, d=.02 if ns else o["width"], h=o["height"]))
    return out + [dict(name="corner", x=x * W / 2, y=y * DP / 2, w=.02, d=.02, h=H) for x, a in ((-1, "W"), (1, "E")) for y, b in ((-1, "S"), (1, "N")) if a in shut and b in shut]


def hidden(np, P, cam, own, furn):
    """is each point behind another piece, seen from this camera (slab test in the piece's own frame; ground sheets hide nothing)"""
    out = np.zeros(len(P), bool); c0 = np.array(cam, float)
    for i, f in enumerate(furn):
        w, d, h, z = f.get("w", .5), f.get("d", .5), f.get("h", .75), f.get("z", 0.)
        if h < .15: continue
        k = 1. if f.get("shape", "box") == "box" else .6; a = -math.radians(f.get("rot", 0)); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        o = M @ (c0 - (f["x"], f["y"], z + h / 2)); v = (P - c0) @ M.T; half = np.array([w * k / 2, d * k / 2, h / 2]) - .01
        with np.errstate(divide="ignore", invalid="ignore"): t1, t2 = (-half - o) / v, (half - o) / v
        lo, hi = np.nanmax(np.minimum(t1, t2), 1), np.nanmin(np.maximum(t1, t2), 1)
        out |= (lo < hi) & (hi > .02) & (lo < .98) & (own != i)
    return out


def project(np, P, cam, aim, lens, w, h):
    c = np.array(cam, float); f = np.array(aim, float) - c; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = P - c; z = d @ f; k = max(w, h) / 2 / (18 / lens); zz = np.where(z > .3, z, np.nan)
    return np.stack([w / 2 + d @ r / zz * k, h / 2 - d @ u / zz * k], 1), z, (f, r, u, k)


def fitted(D, src, only, force):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    loc, furn, S = D.get("location", "Lxx"), D.get("furniture", []) + room_pieces(D), D["setups"]; warn = []
    cj = f"blocking/{loc}_cameras.json"; C = json.load(open(cj, encoding="utf-8"))["setups"] if os.path.exists(cj) else {}
    M = {m: v for m, v in D["masters"].items() if os.path.exists(v.get("image", ""))}
    if not M: sys.exit("no wide still yet: \"masters\" in the setups file names no \"image\" that exists")
    pics = {m: Image.open(v["image"]).convert("RGB") for m, v in M.items()}
    for m, p in pics.items():
        a, b = M[m].get("size", p.size)
        if abs(p.width / p.height - a / b) > .01: warn.append(f"WARN master {m}: the picture is {p.width}x{p.height}, its entry says {a}x{b}: the crops will sit wrong")
    pts = [box_edges(f) for f in furn]; own = np.concatenate([[i] * len(p) for i, p in enumerate(pts)]); P = np.array([q for p in pts for q in p], float)
    pj = f"blocking/{loc}_plates.json"; done = json.load(open(pj)) if os.path.exists(pj) else {}; sheet, jobs = [], []
    os.makedirs("tmp/refs_jpg", exist_ok=True)
    for k, s in S.items():
        out = f"locations/{loc}_set_{k}.png"
        if only and k not in only: continue
        if os.path.exists(out) and k not in done and not force: print(f"SETUP {k}: {out} is its own still, kept"); continue
        c = s if all(x in s for x in ("cam", "aim", "lens")) else C.get(k)
        if not c: warn.append(f"WARN SETUP {k}: no camera yet, run blender_set.py first"); continue
        size = s.get("size", "MS").upper(); p, z, (f, *_) = project(np, P, c["cam"], c["aim"], c["lens"], 1080, 1920)
        who = [q for q in ({**D.get("positions", {}), **s.get("positions", {})}.get(n) for n in s.get("frames", [])) if q]
        far = min([max(.3, (np.array([q["x"], q["y"], 1.5]) - c["cam"]) @ f) for q in who], default=.3)      # what stands behind the person counts
        seen = (z > .3) & (p[:, 0] > -60) & (p[:, 0] < 1140) & (p[:, 1] > -100) & (p[:, 1] < 2020); seen[seen] = ~hidden(np, P[seen], c["cam"], own[seen], furn)
        best = None
        for m, v in M.items():
            if s.get("master", m) != m: continue
            pw, ph = pics[m].size; q, zq, (g, r, u, kk) = project(np, P, v["cam"], v["aim"], v["lens"], pw, ph)
            ok = seen & (zq > .3) & (q[:, 0] > 0) & (q[:, 0] < pw) & (q[:, 1] > 0) & (q[:, 1] < ph) & ~np.isin(own, [i for i, x in enumerate(furn) if x["name"] in v.get("hide", [])])
            ok[ok] = ~hidden(np, P[ok], v["cam"], own[ok], [x if x["name"] not in v.get("hide", []) else {**x, "h": 0} for x in furn])
            if "crop" in s and s.get("master"):
                ch = ph * s["crop"].get("h", .5); cw = ch * 9 / 16; best = (0, m, s["crop"].get("x", .5) * pw - cw / 2, s["crop"].get("y", .5) * ph - ch / 2, cw, 0, 0); break
            if ok.sum() < 4 or np.ptp(p[ok], 0).max() < 150: continue
            n = np.bincount(own[ok], minlength=len(furn)); wt = (1 / np.sqrt(n[own[ok]]) * np.where(z[ok] < far, .2, 1))[:, None]
            a, b = p[ok], q[ok]; w1 = wt
            for _ in range(12):      # things at other depths shift against each other between two cameras: follow the majority
                ma, mb = (a * w1).sum(0) / w1.sum(), (b * w1).sum(0) / w1.sum(); sc = max(1e-6, ((a - ma) * (b - mb) * w1).sum() / (((a - ma) ** 2) * w1).sum())
                x0, y0 = mb - ma * sc; res = np.sqrt(((a * sc + (x0, y0) - b) ** 2).sum(1)) / (1080 * sc); w1 = wt / (1 + (res / .06) ** 2)[:, None]
            if sc < .05: continue
            o = np.argsort(res); err = float(res[o][np.searchsorted(np.cumsum(wt[o, 0]), wt.sum() * .6)])      # 60 percent of the edges lie closer than this
            mid = (g + r * (x0 + 540 * sc - pw / 2) / kk - u * (y0 + 960 * sc - ph / 2) / kk); turn = math.degrees(math.acos(max(-1, min(1, mid @ f / np.linalg.norm(mid)))))
            if best is None or err + turn / 200 < best[0]: best = (err + turn / 200, m, x0, y0, 1080 * sc, err, turn)
        if best is None: warn.append(f"WARN SETUP {k}: no wide shows what stands behind it: make its own still"); continue
        _, m, x0, y0, cw, err, turn = best; pw, ph = pics[m].size; big = cw; cw = min(cw, pw, ph * 9 / 16); ch = cw * 16 / 9
        x1, y1 = min(max(0, x0), pw - cw), min(max(0, y0), ph - ch); off = max(abs(x1 - x0), abs(y1 - y0), big - cw) / big
        soft = 0 if size in ("WS", "MWS") or c["lens"] <= 40 else 1.5 if c["lens"] < 65 else 2.6
        done[k] = dict(master=m, x=round(x1), y=round(y1), w=round(cw), h=round(ch), fit=round(err, 3), turn=round(turn)); sheet.append(k); jobs.append((k, m, (round(x1), round(y1), round(x1 + cw), round(y1 + ch)), soft, out))
        print(f"SETUP {k}: from {m}, {round(cw)}x{round(ch)} at {round(x1)}, {round(y1)}; fit {err:.0%}, seen {turn:.0f} degrees from its own side")
        if turn > 35: warn.append(f"WARN SETUP {k}: the wide {m} looks {turn:.0f} degrees from another side: what stands behind the person shows its other face; make its own still")
        elif err > .12: warn.append(f"WARN SETUP {k}: loose fit ({err:.0%} of the width): compare the sheet; place it by hand (\"master\", \"crop\") or make its own still")
        if off > .15: warn.append(f"WARN SETUP {k}: the crop runs {off:.0%} over the edge of {m} and was moved inside: compare the sheet")
        if ch < (900 if soft < 2 else 780): warn.append(f"WARN SETUP {k}: the crop is only {round(cw)}x{round(ch)} px: too soft for a sharp background, fine only out of focus")
    def cut(j):
        k, m, bx, soft, out = j; im = pics[m].crop(bx).resize((1440, 2560), Image.LANCZOS)
        if soft: im = im.filter(ImageFilter.GaussianBlur(soft * 4 / 3))
        im.save(out, compress_level=3); im.save(f"tmp/refs_jpg/{loc}_set_{k}.jpg", quality=93)
    with ThreadPoolExecutor(4) as ex: list(ex.map(cut, jobs))
    json.dump(done, open(pj, "w"), indent=1)
    warn += head_plan.edges(D, C, sheet)
    if sheet:
        w, h, cols = 225, 400, 6; W = Image.new("RGB", (min(cols, len(sheet)) * (2 * w + 12), math.ceil(len(sheet) / cols) * (h + 22)), (16, 20, 28)); d = ImageDraw.Draw(W)
        for i, k in enumerate(sheet):
            x, y = i % cols * (2 * w + 12), i // cols * (h + 22); d.text((x + 4, y + 5), f"{k}  {S[k].get('size', 'MS')}  {done[k]['master']}  fit {done[k]['fit']:.0%}", fill=(255, 214, 90))
            for j, f in enumerate((f"blocking/{loc}_view_{k}.png", f"locations/{loc}_set_{k}.png")):
                if os.path.exists(f):
                    im = Image.open(f).convert("RGB").resize((w, h)); W.paste(head_plan.draw(im, head_plan.boxes(D, k, C)) if j else im, (x + j * w, y + 20))
        W.save(f"tmp/{loc}_plates.jpg", quality=88); print(f"tmp/{loc}_plates.jpg: every Blender view beside its crop, the planned heads drawn on the crop. LOOK: the same things behind the person, the same size? Nothing bright or pointed right above a head (L588)?")
    print("\n".join(warn) if warn else f"{loc}: CROPS OK")


args = sys.argv[1:]
if not args: sys.exit(__doc__)
force = "--force" in args; only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
files = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--only")]
D = json.load(open(files[0], encoding="utf-8")); loc = D.get("location", "Lxx")
if len(files) < 2:
    if not D.get("masters"): sys.exit('name the wide still, or put "masters" into the setups file (see the top of this script)')
    fitted(D, files[0], only, force); sys.exit(0)
master = files[1]
W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                "-of", "csv=p=0", master], capture_output=True, text=True, check=True).stdout.strip().split(",")[:2])
if W < H: print(f"WARN master is {W}x{H}, portrait; the master should be a 16:9 landscape still (3840x2160)")
DEF_H = {"WS": 1.0, "MWS": 1.0, "MS": 0.75, "MCU": 0.55, "CU": 0.55}
outs, warn = [], []
for k, st in D.get("setups", {}).items():
    size = st.get("size", "MS").upper()
    if size == "INSERT": continue
    c = st.get("crop", {})
    ch = int(round(H * c.get("h", DEF_H.get(size, 0.75)))); cw = int(round(ch * 9 / 16))
    ch -= ch % 2; cw -= cw % 2
    if cw > W: cw = W - W % 2; ch = int(cw * 16 / 9) - int(cw * 16 / 9) % 2
    x0 = int(min(max(c.get("x", 0.5) * W - cw / 2, 0), W - cw)); y0 = int(min(max(c.get("y", 0.5) * H - ch / 2, 0), H - ch))
    out = os.path.join(os.path.dirname(master) or ".", f"{loc}_{k}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", master, "-vf", f"crop={cw}:{ch}:{x0}:{y0}", "-frames:v", "1", out], check=True)
    outs.append(out)
    if ch < 900: warn.append(f"WARN SETUP {k}: crop is only {cw}x{ch}; make this close view as a Seedream edit of the crop (L53)")
    print(f"SETUP {k}: {out}  {cw}x{ch} from x {x0}, y {y0}")
if outs:
    sheet = os.path.join(os.path.dirname(master) or ".", f"{loc}_crops.png")
    ins = sum((["-i", o] for o in outs), [])
    fc = "".join(f"[{i}]scale=-2:640[s{i}];" for i in range(len(outs))) + "".join(f"[s{i}]" for i in range(len(outs))) + (f"hstack={len(outs)}" if len(outs) > 1 else "null")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-frames:v", "1", sheet], check=True)
    print(f"contact sheet: {sheet}")
print("\n".join(warn) if warn else f"{loc}: CROPS OK")
