"""A top-down map of a Blender set for the editor: the furniture in its colours, the people with their names, the walks as
arrows and every camera as a wedge with its setup letter (standing step 4, process.md 3). Free, a second. From the ad folder:
    python3 set_map.py blocking/<Lxx>_setups.json [blocking/<Lxx>_previs.json] [out.png] [--area x0,y0,x1,y1] [--places B,H]
Without --area the map covers the people, the walks and the cameras. --places: only the people as they stand in these setups (a scene
with many moments gets unreadable with all of them); setups of one place in the frame share one label. "map": "Smreka" on a furniture item or
"map_labels": {"street_tree": "Smreka"} in the setups file gives it a label; items without one stay unnamed."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
a = [x for x in sys.argv[1:] if not x.startswith("--") and x not in (opt("--area"), opt("--places"))]
if not a: sys.exit(__doc__)
S = json.load(open(a[0], encoding="utf-8")); PV = json.load(open(a[1], encoding="utf-8")) if len(a) > 1 and a[1].endswith(".json") else {"rows": []}
OUT = next((x for x in a if x.endswith(".png")), f"blocking/{S['location']}_map.png")
ft = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf") if os.path.exists(f)), None)
F = lambda n: ImageFont.truetype(ft, n) if ft else ImageFont.load_default()
people, walks, only = {}, [], (opt("--places") or "").split(",") if opt("--places") else None
for n, p in S.get("positions", {}).items():
    if p and not only: people.setdefault(n, []).append((p["x"], p["y"], p.get("face")))
for k, st in S["setups"].items():
    if only and k not in only: continue
    for n, p in st.get("positions", {}).items():
        if p and all(math.hypot(p["x"] - q[0], p["y"] - q[1]) > 0.7 for q in people.get(n, [])): people.setdefault(n, []).append((p["x"], p["y"], p.get("face")))
for i, r in enumerate(PV["rows"], 1):
    for n, k in r.get("paths", {}).items():
        if math.hypot(k[-1][1] - k[0][1], k[-1][2] - k[0][2]) > 0.8: walks.append((n, [(q[1], q[2]) for q in k], i))
cams = {k: (st["cam"], st["aim"], st.get("lens", 50)) for k, st in S["setups"].items() if st.get("cam") and st.get("aim")}
pts = [(x, y) for v in people.values() for x, y, _ in v] + [q for _, w, _ in walks for q in w] + [(c[0][0], c[0][1]) for c in cams.values()]
if opt("--area"): x0, y0, x1, y1 = map(float, opt("--area").split(","))
else: x0, x1 = min(p[0] for p in pts) - 1.5, max(p[0] for p in pts) + 1.5; y0, y1 = min(p[1] for p in pts) - 1.0, max(p[1] for p in pts) + 2.5
Z = min(1800 / (x1 - x0), 1500 / (y1 - y0)); W, H = round((x1 - x0) * Z), round((y1 - y0) * Z)
P = lambda x, y: ((x - x0) * Z, (y1 - y) * Z)
im = Image.new("RGB", (W, H), (236, 239, 244)); d = ImageDraw.Draw(im, "RGBA"); lab = S.get("map_labels", {}); C = {"wood": (0.40, 0.26, 0.16), "fabric": (0.45, 0.42, 0.38), "white": (0.85, 0.85, 0.82), "dark": (0.15, 0.15, 0.17)}
names = []
for f in S.get("furniture", []):
    c = f.get("color", [0.6, 0.6, 0.6]); c = C.get(c, (0.6, 0.6, 0.6)) if isinstance(c, str) else c; c = tuple(int(255 * v ** 0.8) for v in c); w, dp, r = f.get("w", 0.5) / 2, f.get("d", 0.5) / 2, math.radians(f.get("rot", 0))
    if f.get("shape") in ("cone", "cylinder", "sphere"): x, y = P(f["x"], f["y"]); d.ellipse((x - w * Z, y - dp * Z, x + w * Z, y + dp * Z), fill=(*c, 235), outline=(40, 40, 40))
    else: d.polygon([P(f["x"] + u * w * math.cos(r) - v * dp * math.sin(r), f["y"] + u * w * math.sin(r) + v * dp * math.cos(r)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=(*c, 235), outline=(40, 40, 40) if f.get("h", 1) > 0.3 else None)
    t = f.get("map") or lab.get(f["name"])
    if t: names.append((t, f["x"], f["y"]))
taken = []
def tag(x, y, t, font, fill, bg, step=-1, to=None):
    w = d.textlength(t, font=font) / 2 + 6; h = font.size / 2 + 4 if hasattr(font, "size") else 10
    x = min(max(x, w + 2), W - w - 2); y = min(max(y, h + 2), H - h - 2)
    while any(abs(x - u) < w + v and abs(y - q) < h + g for u, q, v, g in taken) and 2 * h < y < H - 2 * h: y += 3 * step   # labels never lie on one another
    if to and abs(y - to[1]) > 40: d.line((x, y, *to), fill=bg, width=3)   # a label that had to move keeps a line to its person
    taken.append((x, y, w, h)); d.rounded_rectangle((x - w, y - h, x + w, y + h), 6, fill=bg); d.text((x, y), t, font=font, fill=fill, anchor="mm")
for k, (c, ai, l) in cams.items():
    x, y = P(c[0], c[1]); b = math.atan2(ai[0] - c[0], ai[1] - c[1]); h = math.atan(18 * 9 / 16 / l); L = min(3.0, math.hypot(ai[0] - c[0], ai[1] - c[1])) * Z
    d.polygon([(x, y)] + [(x + L * math.sin(b + q), y - L * math.cos(b + q)) for q in (-h, 0, h)], fill=(255, 170, 0, 45), outline=(200, 120, 0, 160))
col = S.get("colors", {}); used = []
for n, w, i in walks:
    c = tuple(int(255 * v) for v in col.get(n, [0.3, 0.3, 0.3])); q = [P(*p) for p in w]; d.line(q, fill=(*c, 255), width=6)
    (ax, ay), (bx, by) = q[-2], q[-1]; an = math.atan2(by - ay, bx - ax); d.polygon([(bx + 9 * math.cos(an), by + 9 * math.sin(an))] + [(bx - 20 * math.cos(an + s), by - 20 * math.sin(an + s)) for s in (0.45, -0.45)], fill=(*c, 255))
spots = {}
for k, (c, _, _) in cams.items(): spots.setdefault((round(c[0] * 2), round(c[1] * 2)), []).append(k)
for v in spots.values():
    x, y = P(*cams[v[0]][0][:2]); tag(x, y, " ".join(v), F(23), (255, 255, 255), (190, 100, 0, 240))
for n, v in people.items():
    c = tuple(int(255 * q) for q in col.get(n, [0.3, 0.3, 0.3]))
    for x, y, _ in v:
        X, Y = P(x, y); d.ellipse((X - 0.22 * Z, Y - 0.22 * Z, X + 0.22 * Z, Y + 0.22 * Z), fill=(*c, 255), outline=(255, 255, 255), width=3)
        used.append((X, Y)); tag(X, Y - 0.22 * Z - 14, n, F(19), (255, 255, 255), (*c, 230), to=(X, Y))
for t, x, y in names: tag(*P(x, y), t, F(24), (20, 20, 20), (255, 255, 255, 215), 1)
im.save(OUT); print(f"{OUT} {W}x{H}, {len(cams)} cameras, {sum(map(len, people.values()))} places of {len(people)} people, {len(walks)} walks")
