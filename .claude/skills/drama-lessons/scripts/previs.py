"""A moving storyboard (previs) of a scene from its Blender set, free, before any paid still or clip: every shot at its
planned length from its own camera, the mannequins walking their paths and handing over the props, the recorded lines
laid where they will be spoken. The editor judges the pace, the sides, the walks and the joins on it, and the shot
lengths and line times go from here into plan.json. Run from the ad folder, after blender_set.py:
    python3 previs.py blocking/<Lxx>_previs.json [out.mp4] [--only 4,11] [--still]
It reads the set (blocking/<Lxx>_set.blend), the setups file (cameras, positions, colors) and the previs file:
  {"location": "L04", "sky": [0.05, 0.08, 0.20], "hair": {"Emma": [0.30, 0.16, 0.08]}, "props": {"tray": {"shape": "disc", "color": [..]}, "gift": {"shape": "box", ..}},
   "rows": [{"setup": "A", "s": 2.9, "clip": "S31", "what": "short note for the editor",
             "lines": [{"file": "takes/lines/092_James.wav", "at": 0.6, "from": 1.65, "to": 3.15, "text": "Front row."}],
             "positions": {"Sarah": {...}},                      over the setup's own positions (null = not here)
             "paths": {"Sarah": [[0.2, -2.0, -2.5], [2.2, 0.2, -2.3]]},   seconds, x, y and optional z; the walk is eased
             "turn": {"James": [[1.5, 293], [1.9, 200]]},         seconds, where the head turns (degrees as in the set)
             "hold": {"tray": [[0, "Emma"], [1.6, "James"]]},     who holds a prop from which second (null = nobody)
             "push": [1.0, 1.08], "follow": "Emma",               a push-in; the camera travels with this person
             "fade_in": 0.6, "flash": 0.9, "frame": true, "dissolve": 0.5}]}      frame = shown as a printed photo
  A title card is {"card": "Christmas Eve\nFour weeks later", "s": 1.8}.
A row without paths, turns or a changing hold is one picture, so a 90 s scene renders in about a minute.
Prints a table of the shots (seconds, words, median and longest shot) and WARN lines: a line that runs over its row, a
line that starts under 0.15 s after the cut, a person who jumps between two rows of the same place."""
import json, math, os, sys

try:
    import bpy
    IN = True
except ImportError:
    IN = False

HAIR = (0.45, 0.42, 0.40)


def rows_of(D, S):
    """each row with its full positions at the first and the last moment"""
    out = []
    for i, r in enumerate(D["rows"], 1):
        st = S["setups"][r["setup"]] if not r.get("card") else {}
        pos = {**S.get("positions", {}), **st.get("positions", {}), **r.get("positions", {})} if st else {}
        out.append({"setup": "-", **r, "n": i, "st": st, "pos": {k: dict(v) for k, v in pos.items() if v}})
    return out


# ------------------------------------------------------------------------------------------------------------------
# 1. Inside Blender: one picture per moment
# ------------------------------------------------------------------------------------------------------------------
if IN:
    from mathutils import Vector
    a = sys.argv[sys.argv.index("--") + 1:]
    os.chdir(a[0]); D = json.load(open(a[1], encoding="utf-8")); want = {int(x) for x in a[2].split(",")}
    S = json.load(open(f"blocking/{D['location']}_setups.json", encoding="utf-8")); out = a[3]; W_, H_ = D.get("size", [432, 768]); FPS = D.get("fps", 12)
    SC = bpy.context.scene
    SIT_Z = -0.40
    for o in list(bpy.data.objects):   # the set stays, its mannequins and cameras go
        if o.type == "CAMERA" or any(c.name == "people" for c in o.users_collection): bpy.data.objects.remove(o, do_unlink=True)

    def mat(rgb):
        m = bpy.data.materials.new("p"); m.diffuse_color = (*rgb, 1); return m

    def prim(kind, loc, dims, rgb, parent):
        if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=24, ring_count=12, location=(0, 0, 0)); bpy.ops.object.shade_smooth()
        elif kind == "disc": bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.5, depth=1, location=(0, 0, 0))
        elif kind == "limb": bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.5, depth=1, location=(0, 0, 0))
        else: bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        o = bpy.context.object; o.scale = dims; o.location = loc; o.data.materials.append(mat(rgb)); o.parent = parent; return o

    def empty(name):
        o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); return o

    P = {}
    for i, n in enumerate(S.get("people", {})):
        c = S.get("colors", {}).get(n, [(0.62, 0.30, 0.28), (0.30, 0.45, 0.32), (0.30, 0.36, 0.58), (0.60, 0.52, 0.25), (0.48, 0.30, 0.52)][i % 5])
        skin = (0.86, 0.68, 0.56); hair = D.get("hair", {}).get(n, HAIR); lo = [v * 0.55 for v in c]
        b, h, down, fwd = empty(n), empty(n + "_h"), empty(n + "_down"), empty(n + "_fwd")
        h.parent = b; down.parent = b; fwd.parent = b; h.location = (0, 0, 1.60)
        for s in (-1, 1):
            prim("limb", (0.09 * s, 0, 0.44), (0.15, 0.15, 0.88), lo, b)
            prim("limb", (0.24 * s, 0, 1.12), (0.09, 0.09, 0.62), c, down)
            o = prim("limb", (0.20 * s, 0.20, 1.12), (0.09, 0.09, 0.44), c, fwd); o.rotation_euler = (math.radians(80), 0, 0)
        prim("limb", (0, 0, 1.13), (0.42, 0.26, 0.62), c, b); prim("limb", (0, 0, 1.47), (0.10, 0.10, 0.12), skin, b)
        prim("sphere", (0, 0, 0.02), (0.18, 0.21, 0.25), skin, h); prim("cube", (0, 0.105, 0.0), (0.03, 0.04, 0.05), (0.75, 0.52, 0.42), h)
        for s in (-1, 1): prim("sphere", (0.038 * s, 0.092, 0.035), (0.026, 0.02, 0.02), (0.05, 0.05, 0.06), h)
        if hair: prim("sphere", (0, -0.03, 0.055), (0.215, 0.215, 0.235), hair, h)
        P[n] = dict(b=b, h=h, down=down, fwd=fwd, all=[o for o in bpy.data.objects if o.parent in (b, h, down, fwd)])
    PR = {}
    for n, p in D.get("props", {}).items():
        e = empty(n); k = p.get("shape", "box"); d = p.get("size", [0.34, 0.34, 0.03] if k == "disc" else [0.13, 0.13, 0.11])
        o = [prim("disc" if k == "disc" else "cube", (0, 0, 0), d, p.get("color", [0.8, 0.8, 0.82]), e)]
        if k == "disc": o += [prim("disc", (0.09 * math.cos(q), 0.09 * math.sin(q), 0.03), (0.08, 0.08, 0.04), (0.78, 0.55, 0.28), e) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.25)]
        else: o += [prim("cube", (0, 0, 0), (d[0] * 1.03, 0.025, d[2] * 1.03), (0.9, 0.7, 0.2), e), prim("cube", (0, 0, 0), (0.025, d[1] * 1.03, d[2] * 1.03), (0.9, 0.7, 0.2), e)]
        PR[n] = (e, o)

    import random
    for f in S["furniture"]:   # "lights": 150 on a cone = small warm lights and red baubles, so a Christmas tree reads as one
        if f.get("lights") and f.get("shape") == "cone":
            random.seed(4); ms = [mat((1.0, 0.86, 0.45)), mat((0.75, 0.05, 0.05))]
            for i in range(f["lights"]):
                u = 1 - math.sqrt(random.random()) * 0.97; q = random.random() * 6.283; rr = f["w"] / 2 * (1 - u) + 0.02
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035 if i % 5 else 0.06, segments=8, ring_count=6, location=(f["x"] + rr * math.cos(q), f["y"] + rr * math.sin(q), f.get("z", 0) + u * f["h"]))
                bpy.context.object.data.materials.append(ms[0 if i % 5 else 1])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); SC.collection.objects.link(cam); SC.camera = cam
    cam.data.sensor_width = cam.data.sensor_height = 36; cam.data.sensor_fit = "VERTICAL"; cam.data.clip_start = 0.05
    SC.render.engine = "BLENDER_WORKBENCH"; sh = SC.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"
    sh.show_shadows = True; sh.shadow_intensity = 0.35; sh.show_cavity = True; sh.show_object_outline = True
    SC.display.render_aa = "FXAA"; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W_, H_, 100
    SC.view_settings.view_transform = "Standard"; SC.world.color = tuple(D.get("sky", [0.06, 0.10, 0.22]))
    try: SC.world.use_nodes = False
    except Exception: pass

    ease = lambda t: t * t * (3 - 2 * t)

    def track(keys, t):
        """keys [[t, a, b..]..]: the values at t, eased between the first and the last key"""
        if t <= keys[0][0]: return list(keys[0][1:])
        if t >= keys[-1][0]: return list(keys[-1][1:])
        t0, t1 = keys[0][0], keys[-1][0]; u = t0 + (t1 - t0) * ease((t - t0) / (t1 - t0)) if len(keys) == 2 else t
        for k0, k1 in zip(keys, keys[1:]):
            if k0[0] <= u <= k1[0]:
                q = (u - k0[0]) / max(1e-6, k1[0] - k0[0]); return [x + (y - x) * q for x, y in zip(k0[1:], k1[1:])]

    def bearing(p, q): return math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))

    for r in rows_of(D, S):
        if r["n"] not in want: continue
        st, pos = r["st"], r["pos"]; paths, turn, hold = r.get("paths", {}), r.get("turn", {}), {k: (v if isinstance(v, list) else [[0, v]]) for k, v in r.get("hold", {}).items()}
        moving = bool(paths or turn or any(len(v) > 1 for v in hold.values())); N = max(1, round(r["s"] * FPS)) if moving else 1
        for f in range(N):
            t = f / FPS; xy = {}
            for n, p in pos.items():
                z0 = p.get("z", SIT_Z if S.get("people", {}).get(n) == "sitting" else 0.0)   # a seated person sits 0.40 m lower, as blender_set.py builds them (EYE_Z)
                q = track([[k[0], k[1], k[2], k[3] if len(k) > 3 else z0] for k in paths[n]], t) if n in paths else [p["x"], p["y"], z0]
                xy[n] = q
            ang = lambda n, v: bearing(xy[n], xy[v]) if isinstance(v, str) and v in xy else (float(v) if not isinstance(v, str) else 180.0)
            held = {k: [w for s0, w in v if s0 <= t][-1] for k, v in hold.items()}
            for n, g in P.items():
                on = n in pos
                for o in g["all"]: o.hide_render = not on
                if not on: continue
                p = pos[n]; fa = ang(n, p.get("face", 180))
                if n in paths and paths[n][0][0] < t < paths[n][-1][0]:   # walking: the body faces the way it goes
                    k = paths[n]; q2 = track([[x[0], x[1], x[2], x[3] if len(x) > 3 else 0.0] for x in k], min(t + 0.1, k[-1][0]))
                    if math.hypot(q2[0] - xy[n][0], q2[1] - xy[n][1]) > 0.01: fa = bearing(xy[n], q2)
                lo = track(turn[n], t)[0] if n in turn else ang(n, p["look"]) if "look" in p else fa
                bob = 0.02 * abs(math.sin(t * 7)) if n in paths and paths[n][0][0] < t < paths[n][-1][0] else 0
                g["b"].location = (xy[n][0], xy[n][1], xy[n][2] + bob); g["b"].rotation_euler = (0, 0, math.radians(-fa)); g["h"].rotation_euler = (0, 0, math.radians(fa - lo))
                h = n in held.values()
                for o in g["all"]:
                    if o.parent == g["down"]: o.hide_render = h
                    if o.parent == g["fwd"]: o.hide_render = not h
            for k, (e, os_) in PR.items():
                w = held.get(k)
                for o in os_: o.hide_render = not (w and w in xy)
                if w and w in xy: e.parent = P[w]["b"]; e.location = (0, 0.40, 1.10 if D["props"][k].get("shape") == "disc" else 1.16)
            cp, ap = Vector(st["cam"]), Vector(st["aim"])
            if r.get("follow"):   # the camera keeps its distance to this person; the setup's camera belongs to the setup's own position
                n = r["follow"]; b0 = st.get("positions", {}).get(n) or pos[n]; dv = Vector((xy[n][0] - b0["x"], xy[n][1] - b0["y"], 0)); cp, ap = cp + dv, ap + dv
            cam.location = cp; cam.data.lens = st["lens"]; cam.rotation_euler = (ap - cp).to_track_quat("-Z", "Y").to_euler()
            SC.render.filepath = os.path.join(out, f"r{r['n']:02d}_{f:04d}.png"); bpy.ops.render.render(write_still=True)
        print(f"§row {r['n']} {N} pictures")
    sys.exit(0)

# ------------------------------------------------------------------------------------------------------------------
# 2. Outside Blender: run it in parts side by side, then cut the film
# ------------------------------------------------------------------------------------------------------------------
import glob, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 2: sys.exit(__doc__)
SRC = sys.argv[1]; D = json.load(open(SRC, encoding="utf-8")); LOC = D["location"]; S = json.load(open(f"blocking/{LOC}_setups.json", encoding="utf-8"))
outs = [x for x in sys.argv[2:] if x.endswith(".mp4")]; OUT = outs[0] if outs else f"out/{LOC}_previs.mp4"
R = rows_of(D, S); FPS = D.get("fps", 12); W_, H_ = D.get("size", [432, 768]); only = {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")} if "--only" in sys.argv else None
warn = []
tmp = f"tmp/previs_{LOC}"; os.makedirs(tmp, exist_ok=True); os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)

# ---- checks and the table -----------------------------------------------------------------------------------------
import soundfile as sf
t0 = 0.0; secs = [r["s"] for r in R]; speech = 0.0
print(f"{'#':>2} {'clip':5} {'set':4} {'from':>6} {'s':>5}  words")
for r in R:
    r["t0"] = t0; t0 += r["s"]; w = []
    for l in r.get("lines", []):
        x, sr = sf.read(l["file"], always_2d=True); a = l.get("from", 0.0); b = l.get("to") or len(x) / sr
        e = np.abs(x[int(a * sr):int(b * sr)]).max(1); on = np.nonzero(e > 10 ** (-45 / 20))[0]; l["len"] = b - a
        if len(on): b = a + on[-1] / sr + 0.02; l["len"] = b - a   # the audible part, not the length of the file
        speech += l["len"]
        if l["at"] < 0.15: warn.append(f"row {r['n']}: '{l['text'][:30]}' starts {l['at']:.2f} s after the cut")
        if l["at"] + l["len"] > r["s"] + 0.01 and not l.get("over"): warn.append(f"row {r['n']}: '{l['text'][:30]}' ends {l['at'] + l['len'] - r['s']:.2f} s after the row (say \"over\": true for an L-cut)")
        w.append(f"{l['text']} ({l['at']:.1f}-{l['at'] + l['len']:.1f})")
    print(f"{r['n']:2d} {r.get('clip', ''):5} {r['setup']:4} {r['t0']:6.1f} {r['s']:5.1f}  {' / '.join(w) or '-'}")
def walked(r, n, last):
    p = r["pos"].get(n)
    if not p: return None
    k = r.get("paths", {}).get(n); return (k[-1 if last else 0][1], k[-1 if last else 0][2]) if k else (p["x"], p["y"])
seen = {}
for r in R:   # a person who is somewhere else than where the last shot with them left them
    for n in r["pos"]:
        a, b = seen.get(n), walked(r, n, False)
        if a and not r.get("jump"):
            d, gap = math.hypot(a[0][0] - b[0], a[0][1] - b[1]), r["t0"] - a[1]
            if d > 0.4 + 1.6 * gap: warn.append(f"row {r['n']}: {n} is {d:.1f} m from where row {a[2]} left them {gap:.1f} s earlier: a walk that nobody saw (or \"jump\": true with a reason)")
        seen[n] = (walked(r, n, True), r["t0"] + r["s"], r["n"])
ss = sorted(secs); print(f"{len(R)} shots, {t0:.1f} s, speech {speech:.1f} s, median {ss[len(ss) // 2]:.1f} s, longest {ss[-1]:.1f} s")
for w in warn: print("WARN " + w)

# ---- the pictures -------------------------------------------------------------------------------------------------
cands = [os.environ.get("BLENDER", ""), "/Applications/Blender.app/Contents/MacOS/Blender"] + glob.glob("/Applications/Blender*.app/Contents/MacOS/Blender") + [shutil.which("blender") or ""]
blender = next((c for c in cands if c and os.path.exists(c)), None)
if not blender: sys.exit("Blender not found: see blender_set.py")
import hashlib
code = hashlib.md5(open(os.path.abspath(__file__), "rb").read().split(b"# 2. Outside Blender")[0]).hexdigest()
def key(r):   # everything the pictures of a row depend on
    return hashlib.md5(json.dumps([code, r["st"], r["pos"], r["s"], r.get("paths"), r.get("turn"), r.get("hold"), r.get("follow"), D.get("hair"), D.get("props"), D.get("sky"), W_, H_, FPS, S["furniture"], S.get("colors")], sort_keys=True).encode()).hexdigest()
def fresh(r):
    k = f"{tmp}/r{r['n']:02d}.key"; return os.path.exists(k) and open(k).read() == key(r) and glob.glob(f"{tmp}/r{r['n']:02d}_*.png")
todo = [r for r in R if not r.get("card") and (r["n"] in only if only else not fresh(r))]; load = lambda r: r["s"] * FPS if r.get("paths") or r.get("turn") or any(isinstance(v, list) and len(v) > 1 for v in r.get("hold", {}).values()) else 1
for r in todo:
    for f in glob.glob(f"{tmp}/r{r['n']:02d}*"): os.remove(f)
print(f"pictures of {len(todo)} rows to render, the rest kept")
parts = [[] for _ in range(min(3, len(todo)))]
for r in sorted(todo, key=load, reverse=True): min(parts, key=lambda p: sum(map(load, p)) + len(p)).append(r)
parts = [p for p in parts if p]
ps = [subprocess.Popen([blender, "-b", f"blocking/{LOC}_set.blend", "-P", os.path.abspath(__file__), "--", os.getcwd(), SRC, ",".join(str(r["n"]) for r in p), os.path.abspath(tmp)],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for p in parts]
for p, part in zip(ps, parts):   # every row must report itself: Blender's own start-up warnings also say "Error" and "Traceback"
    o = p.communicate()[0]
    if p.returncode or any(f"§row {r['n']} " not in o for r in part): print("\n".join([l for l in o.splitlines() if not l.startswith(("Saved", "Time")) and l.strip()][-25:])); sys.exit("Blender stopped with an error")
for r in todo: open(f"{tmp}/r{r['n']:02d}.key", "w").write(key(r))
if "--still" in sys.argv: sys.exit(f"pictures: {tmp}")

# ---- the film -----------------------------------------------------------------------------------------------------
OW, OH, OF = 540, 960, 24
ft = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf") if os.path.exists(f)), None)
F = lambda n: ImageFont.truetype(ft, n) if ft else ImageFont.load_default()
f1, f2, f3 = F(17), F(25), F(15)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(OF), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{tmp}/pic.mp4"], stdin=subprocess.PIPE)


def wrap(d, text, font, width):
    out = [""]
    for w in text.split():
        if d.textlength((out[-1] + " " + w).strip(), font=font) > width: out.append(w)
        else: out[-1] = (out[-1] + " " + w).strip()
    return out


def moment(r, t):
    if r.get("card"):
        im = Image.new("RGB", (OW, OH)); d = ImageDraw.Draw(im)
        for i, l in enumerate(r["card"].split("\n")): d.text((OW / 2, OH / 2 - 20 + 44 * i), l, font=F(38 if i == 0 else 22), fill=(255, 255, 255), anchor="mm")
        return im
    fs = r["files"]; im = r["cache"].get(min(len(fs) - 1, int(t * FPS)))
    if im is None:
        im = Image.open(fs[min(len(fs) - 1, int(t * FPS))]).convert("RGB").resize((OW, OH), Image.LANCZOS); r["cache"] = {min(len(fs) - 1, int(t * FPS)): im}
    p0, p1 = r.get("push", [1, 1]); z = p0 + (p1 - p0) * (t / r["s"])
    if z > 1.001: w, h = OW / z, OH / z; im = im.resize((OW, OH), Image.BILINEAR, box=((OW - w) / 2, (OH - h) * 0.42, (OW + w) / 2, (OH - h) * 0.42 + h))
    if r.get("frame"):
        c = Image.new("RGB", (OW, OH), (10, 14, 28)); ph = im.resize((OW - 80, round((OW - 80) * OH / OW))); b = Image.new("RGB", (ph.width + 24, ph.height + 24), (245, 243, 236)); b.paste(ph, (12, 12)); c.paste(b, ((OW - b.width) // 2, (OH - b.height) // 2)); im = c
    return im


prev = None; total = round(t0 * OF); k = 0
for r in R:
    r["files"] = sorted(glob.glob(f"{tmp}/r{r['n']:02d}_*.png")); r["cache"] = {}
    if not r["files"] and not r.get("card"): sys.exit(f"no pictures of row {r['n']}: run without --only first")
    while k < round((r["t0"] + r["s"]) * OF):
        t = k / OF - r["t0"]; im = moment(r, max(0, t)).copy()
        if r.get("dissolve") and prev is not None and t < r["dissolve"]: im = Image.blend(prev, im, max(0, t) / r["dissolve"])
        if r.get("fade_in") and t < r["fade_in"]: im = Image.blend(Image.new("RGB", (OW, OH)), im, max(0, t) / r["fade_in"])
        if r.get("flash") is not None and 0 <= t - r["flash"] < 0.4: im = Image.blend(im, Image.new("RGB", (OW, OH), (255, 255, 255)), 1 - (t - r["flash"]) / 0.4)
        clean = im.copy(); d = ImageDraw.Draw(im, "RGBA")
        head = f"{r['n']} · {r.get('clip', '')} · {r['setup']} · {r['s']:.1f} s"; note = wrap(d, r.get("what", ""), f3, OW - 32)
        d.rectangle((0, 0, OW, 34 + 20 * len(note)), fill=(0, 0, 0, 150)); d.text((14, 7), head, font=f1, fill=(255, 220, 90)); d.text((OW - 70, 7), f"{k / OF:5.1f}", font=f1, fill=(200, 200, 200))
        for i, l in enumerate(note): d.text((14, 30 + 20 * i), l, font=f3, fill=(255, 255, 255))
        for q in R[max(0, r["n"] - 2):r["n"]]:
            for l in q.get("lines", []):
                if q["t0"] + l["at"] <= k / OF < q["t0"] + l["at"] + l["len"] + 0.12:
                    ls = wrap(d, l["text"], f2, OW - 110)
                    for i, x in enumerate(ls): d.text((OW / 2, 634 - 32 * (len(ls) - 1 - i)), x, font=f2, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="ms")
        enc.stdin.write(im.tobytes()); k += 1
    prev = clean
enc.stdin.close(); enc.wait()
SR = 48000; mix = np.zeros(int(t0 * SR) + SR)
for r in R:
    for l in r.get("lines", []):
        a = l.get("from", 0.0); raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(l["len"]), "-i", l["file"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).copy(); n = min(240, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        i = int((r["t0"] + l["at"]) * SR); mix[i:i + len(x)] += x[:len(mix) - i]
    for b in r.get("beeps", []):   # [second, hertz, seconds]: a timer, a shutter
        n = int(b[2] * SR); i = int((r["t0"] + b[0]) * SR); mix[i:i + n] += 0.06 * np.sin(2 * np.pi * b[1] * np.arange(n) / SR) * np.hanning(n)
sf.write(f"{tmp}/voice.wav", np.clip(mix[:int(t0 * SR)], -1, 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/pic.mp4", "-i", f"{tmp}/voice.wav", "-c:v", "copy", "-af", "loudnorm=I=-18:TP=-2,aresample=48000", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT], check=True)
print(f"previs: {OUT} ({t0:.1f} s)")
