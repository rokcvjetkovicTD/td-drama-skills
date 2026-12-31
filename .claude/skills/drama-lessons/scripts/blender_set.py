"""Build a location as a simple 3D set in Blender and render every camera setup (standing step 4,
reference/process.md section 4). Run from the ad folder with plain python3; it starts Blender in the background:
    python3 blender_set.py blocking/<Lxx>_setups.json [--quick] [--no-master] [--views] [--only A,B]
--quick renders at half size, --views renders only the pictures with the mannequins, --only renders the named setups and
keeps the rest: while staging use --quick --no-master --views --only <changed setups> (about 2 s a setup), at the end one full run.
It reads the setups file of shot_spec.py plus these keys (metres; x to the right as seen from the camera side, y away
from the camera side into the room, z up; the room is centred on 0, 0; all cameras stay on the -y side of the action):
  "room": {"w": 5.0, "d": 4.5, "h": 2.6,
           "doors": [{"wall": "E", "at": -0.45, "width": 1.0, "height": 2.1, "state": "closed"}],
           "windows": [{"wall": "N", "at": 0.8, "width": 1.4, "height": 1.1, "sill": 0.95}],
           "open_walls": []}                         walls N, S, E, W; "at" = centre along the wall (x for N and S, y for E and W)
  "style": "a cosy German living room, oak floor, warm white walls"            (for the photoreal prompts)
  "furniture": [{"name": "table", "x": 0, "y": 0.3, "w": 1.2, "d": 0.7, "h": 0.74, "rot": 0, "desc": "an oak dining table",
                 "color": "wood"}]                   color: wood | fabric | white | dark | [r, g, b]; optional "shape": box (default) |
                 cone (a fir tree: w, d at its foot, h) | cylinder | sphere
  "positions": {"Maria": {"x": -0.85, "y": 0.3, "face": "Thomas"}}   face: a person's name or degrees (0 = away from
                 the camera side, 180 = towards it); posture comes from "people" (standing | sitting);
                 optional "z": metres above the ground (standing on a ladder rung or a step), "look": where the head
                 turns, like "face" (a person on a ladder faces the tree and looks back over the shoulder at the street)
  "colors": {"Emma": [0.75, 0.05, 0.05]}           the mannequin wears the colour of the person's clothes (else a fixed colour each)
  "bodies": {"Sarah": {...}}                       real posed bodies (real_people.py) in place of the mannequins: needed wherever people sit, hold,
                 reach, drive, lie or touch furniture. In "positions" x, y are then the hips; a sitting body needs "z" = its hips' height above the ground
  "pieces": "blocking/<Lxx>_pieces.py"             a Python file run inside Blender after the furniture: real shapes for the set pieces a box cannot show
                 (a car's inside, a bed, a counter, stairs); it may use bpy, Vector, math, mat, box, rbox, tube, FURN
  "landmarks": ["steering_wheel"]                  the things that tell the viewer where the front is: the table says for every setup how much of each is in
                 the frame and on which side; WARN when one is cut to a stump. A setup's "landmarks": {"steering_wheel": "left"} is what it must show
  "light" (as for shot_spec) may add "pos": [x, y, z]; otherwise a source that names a window lights from the first
  window, one that names a lamp from the furniture item named "lamp", else a sun from the given side.
Per setup, optional: "positions": {"James": {...}, "Claire": null} for a later moment on the same set (this setup only;
null = not here), so one file holds a whole scene and no set piece can move between two staging files;
"cam": [x, y, z] and "aim": [x, y, z] to place a camera by hand; "target": a furniture name or
[x, y, z] for an INSERT; "top_down": true for a top-down insert.
"masters": {"N": {"cam": [x, y, z], "aim": [x, y, z], "lens": 26, "size": [2880, 2880], "hide": ["street_tree"], "image": "..."}}:
one or two wide views chosen by hand in place of the camera-side master (an exterior, a place seen from two sides); each empty
view goes to locations/<Lxx>_blockout_master<N>.png; "image" is its photoreal version, from which ref_crops.py cuts the
background of every setup. "lens" counts on the picture's longer side, "hide" takes pieces out that stand in the way.
Writes: locations/<Lxx>_blockout_<setup>.png (9:16, no people: the reference to make photoreal),
locations/<Lxx>_blockout_master.png (16:9, 3840x2160, no people), blocking/<Lxx>_view_<setup>.png (9:16 with grey
mannequins: to check the blocking), blocking/<Lxx>_views.png (all views side by side), blocking/<Lxx>_set.blend (open it
in Blender to adjust, then run again with "cam"/"aim" or new positions), blocking/<Lxx>_cameras.json, and
tmp/<Lxx>_photoreal_prompts.json (one Seedream edit prompt per render: never pass a grey render to Seedance).
Prints per setup: camera position and lens (changed when the geometry forced it), where each framed person's eyes and
mouth land in the 9:16 frame, the 4:5 and 1:1 checks, screen sides, blocked faces, and WARN lines."""
import json, math, os, sys

try:
    import bpy
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

# ------------------------------------------------------------------------------------------------------------------
# 1. Outside Blender: find Blender, run this file inside it, then make the contact sheet
# ------------------------------------------------------------------------------------------------------------------
if not IN_BLENDER:
    import glob, shutil, subprocess
    if len(sys.argv) < 2: sys.exit(__doc__)
    # every output is named after "location": a copy of a location's file for one beat (blocking/L01w_setups.json)
    # that keeps "location": "L01" overwrites L01's .blend, cameras, views and photoreal prompts (C20_NEIGHBOUR_EN,
    # 2026-12-21). The file's own prefix must be its location id.
    _loc = json.load(open(sys.argv[1], encoding="utf-8")).get("location", "Lxx"); _base = os.path.basename(sys.argv[1])
    if _base.endswith("_setups.json") and _base[:-len("_setups.json")] != _loc:
        sys.exit(f'{sys.argv[1]} says "location": "{_loc}": its renders would overwrite {_loc}\'s files. Set "location" to '
                 f'"{_base[:-len("_setups.json")]}" (a variant of a location gets its own id, like L01w).')
    cands = [os.environ.get("BLENDER", ""), "/Applications/Blender.app/Contents/MacOS/Blender"] + \
        glob.glob("/Applications/Blender*.app/Contents/MacOS/Blender") + [shutil.which("blender") or ""]
    blender = next((c for c in cands if c and os.path.exists(c)), None)
    if not blender: sys.exit("Blender not found: install it in /Applications or set BLENDER=<path to the Blender binary>")
    if json.load(open(sys.argv[1], encoding="utf-8")).get("bodies"):   # real bodies in place of the boxes with a ball on top
        q = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "real_people.py"), sys.argv[1]], capture_output=True, text=True)
        print(q.stdout.strip())
        if q.returncode: print("real_people.py stopped:\n" + q.stderr[-1500:]); sys.exit(1)
    r = subprocess.run([blender, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", *sys.argv[1:],
                        "--cwd", os.getcwd()], capture_output=True, text=True)
    lines = [l[1:] for l in r.stdout.splitlines() if l.startswith("§")]
    print("\n".join(lines))
    if r.returncode != 0 or not any("SET DONE" in l for l in lines):
        print("Blender stopped with an error:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-25:])); sys.exit(1)
    loc = json.load(open(sys.argv[1], encoding="utf-8")).get("location", "Lxx")
    names = [k for k in json.load(open(sys.argv[1], encoding="utf-8")).get("setups", {}) if os.path.exists(f"blocking/{loc}_view_{k}.png")]
    views = [f"blocking/{loc}_view_{k}.png" for k in names]
    if views:   # rows of eight, in the order of the file
        n = min(8, len(views)); ins = sum((["-i", v] for v in views), [])
        font = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf") if os.path.exists(f)), None)
        tag = lambda k: f",drawtext=fontfile='{font}':text='{k}':x=12:y=8:fontsize=40:fontcolor=yellow:box=1:boxcolor=black:boxborderw=8" if font else ""
        fc = "".join(f"[{i}]scale=360:640{tag(k)}[s{i}];" for i, k in enumerate(names)) + "".join(f"[s{i}]" for i in range(len(views))) + \
            (f"xstack=inputs={len(views)}:fill=black:layout=" + "|".join(f"{(i % n) * 364}_{(i // n) * 644}" for i in range(len(views))) if len(views) > 1 else "null")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-frames:v", "1", f"blocking/{loc}_views.png"])
        print(f"views side by side: blocking/{loc}_views.png")
    sys.exit(0)

# ------------------------------------------------------------------------------------------------------------------
# 2. Inside Blender
# ------------------------------------------------------------------------------------------------------------------
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
os.chdir(argv[argv.index("--cwd") + 1])
SRC = argv[0]; QUICK = "--quick" in argv; MASTER = "--no-master" not in argv; VIEWS = "--views" in argv
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None
D = json.load(open(SRC, encoding="utf-8"))
LOC = D.get("location", "Lxx")
R = {"w": 5.0, "d": 4.5, "h": 2.6, "doors": [], "windows": [], "open_walls": []}; R.update(D.get("room", {}))
W, DP, H = R["w"], R["d"], R["h"]
for p in ("locations", "blocking", "tmp"): os.makedirs(p, exist_ok=True)
say = lambda s: print("§" + s)
warns = []
WARN = lambda s: warns.append("WARN " + s)

SIZES = {"WS": 3.2, "MWS": 1.8, "MS": 1.0, "MCU": 0.65, "CU": 0.40, "INSERT": 0.25}
DEFLENS = {"WS": 28, "MWS": 35, "MS": 50, "MCU": 85, "CU": 85, "INSERT": 100}
EYE_Z = {"standing": 1.58, "sitting": 1.18}
COLORS = {"wood": (0.40, 0.26, 0.16), "fabric": (0.45, 0.42, 0.38), "white": (0.85, 0.85, 0.82), "dark": (0.15, 0.15, 0.17)}
PERSON_COLORS = [(0.62, 0.30, 0.28), (0.30, 0.45, 0.32), (0.30, 0.36, 0.58), (0.60, 0.52, 0.25), (0.48, 0.30, 0.52)]
CROP = {"4:5": (0.149, 0.851), "1:1": (0.219, 0.781)}

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
_mats = {}


def mat(rgb, emit=0.0):
    key = (tuple(round(c, 3) for c in rgb), emit)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new("m%d" % len(_mats)); m.diffuse_color = (*rgb, 1)
    try:
        m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.8
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    except Exception:
        pass
    _mats[key] = m
    return m


def box(name, center, dims, rgb, rot=0.0, emit=0.0, shape="box"):
    if shape == "cone": bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.5, radius2=0.02, depth=1, location=center)
    elif shape == "cylinder": bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.5, depth=1, location=center)
    elif shape == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=center)
    else: bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.name = name; o.scale = dims; o.rotation_euler = (0, 0, math.radians(rot))
    o.data.materials.append(mat(rgb, emit))
    return o


def link(name, verts, faces, rgb, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); me.materials.append(mat(tuple(rgb)))
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def rbox(name, center, dims, rgb, rot=(0, 0, 0), r=0.03, taper=1.0):
    """a box with rounded edges (r, metres), turned by degrees about x, y, z; taper: the top's width against the bottom's"""
    o = box(name, center, dims, rgb); bpy.context.view_layer.update(); me = o.data
    for v in me.vertices:
        k = taper if v.co.z > 0 else 1.0; v.co.x *= dims[0] * k; v.co.y *= dims[1]; v.co.z *= dims[2]
    o.scale = (1, 1, 1); o.rotation_euler = [math.radians(a) for a in rot]
    b = o.modifiers.new("b", "BEVEL"); b.width = min(r, min(dims) * 0.49); b.segments = 4; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    try: me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(50)
    except Exception: pass
    return o


def tube(name, pts, radius, rgb, flat=1.0):
    """a round bar through points: a pillar, a rail, a belt (flat < 1), a wheel's rim"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, p_ in zip(sp.points, pts): q.co = (*p_, 1)
    o = bpy.data.objects.new(name, cu); SC.collection.objects.link(o); cu.materials.append(mat(tuple(rgb))); return o


# ---- room ----------------------------------------------------------------------------------------------------------
T = 0.1
WALL, FLOOR = (0.82, 0.80, 0.75), (0.45, 0.35, 0.27)
box("floor", (0, 0, -0.05), (W + 2 * T, DP + 2 * T, 0.1), FLOOR)
if D.get("interior", True): box("ceiling", (0, 0, H + 0.05), (W + 2 * T, DP + 2 * T, 0.1), (0.9, 0.9, 0.88))   # exteriors (interior: false) have open sky


def wall_piece(side, a, b, z0, z1, rgb=WALL, name="wall", thick=T, emit=0.0, out=0.0):
    if b - a <= 0.001 or z1 - z0 <= 0.001: return None
    c, L, z = (a + b) / 2, b - a, (z0 + z1) / 2; o_ = thick / 2 + out
    if side == "N": return box(f"{name}_N", (c, DP / 2 + o_, z), (L, thick, z1 - z0), rgb, emit=emit)
    if side == "S": return box(f"{name}_S", (c, -DP / 2 - o_, z), (L, thick, z1 - z0), rgb, emit=emit)
    if side == "E": return box(f"{name}_E", (W / 2 + o_, c, z), (thick, L, z1 - z0), rgb, emit=emit)
    return box(f"{name}_W", (-W / 2 - o_, c, z), (thick, L, z1 - z0), rgb, emit=emit)


for side in "NSEW":
    if side in R["open_walls"]: continue
    L = W if side in "NS" else DP
    ops = [dict(o, kind="door") for o in R["doors"] if o.get("wall") == side] + \
          [dict(o, kind="window") for o in R["windows"] if o.get("wall") == side]
    cur = -L / 2
    for o in sorted(ops, key=lambda o: o["at"]):
        a, b = o["at"] - o["width"] / 2, o["at"] + o["width"] / 2
        sill = o.get("sill", 0.0 if o["kind"] == "door" else 0.9); top = sill + o["height"]
        wall_piece(side, cur, a, 0, H); wall_piece(side, a, b, top, H); wall_piece(side, a, b, 0, sill)
        if o["kind"] == "window": wall_piece(side, a - 0.4, b + 0.4, sill - 0.4, top + 0.4, (0.85, 0.92, 1.0), "sky", 0.02, emit=2.0, out=0.6)
        elif o.get("state", "closed") == "closed": wall_piece(side, a, b, 0, top, (0.55, 0.45, 0.35), "door", 0.05)
        cur = max(cur, b)
    wall_piece(side, cur, L / 2, 0, H)

# ---- furniture -----------------------------------------------------------------------------------------------------
FURN = {}
for f in D.get("furniture", []):
    rgb = f.get("color", (0.6, 0.6, 0.6)); rgb = COLORS.get(rgb, (0.6, 0.6, 0.6)) if isinstance(rgb, str) else tuple(rgb)
    hh = f.get("h", 0.75); z0 = f.get("z", 0.0)
    o = box(f["name"], (f["x"], f["y"], z0 + hh / 2), (f.get("w", 0.5), f.get("d", 0.5), hh), rgb, f.get("rot", 0), shape=f.get("shape", "box"))
    if f.get("tilt"):   # degrees about the item's own x axis: a ladder leaning towards +y (positive) or -y; x, y is its centre
        o.rotation_euler = (math.radians(-f["tilt"]), 0, math.radians(f.get("rot", 0)))
    FURN[f["name"]] = f

if D.get("pieces"): exec(compile(open(D["pieces"], encoding="utf-8").read(), D["pieces"], "exec"))

# ---- people (grey mannequins with a nose that shows where they face) -----------------------------------------------
people_col = bpy.data.collections.new("people"); SC.collection.children.link(people_col)
POS, POST = D.get("positions", {}), {n: (v if isinstance(v, str) else "standing") for n, v in D.get("people", {}).items()}


def facing_angle(name, key="face"):
    """The body's facing ("face"), or with key="look" where the head turns (a person on a ladder facing the tree who looks
    back over the shoulder at the street); "look" falls back to "face"."""
    p = POS[name]; f = p.get(key, p.get("face", 180))
    if key == "look" and name in BODIES:   # a real body's head says where it looks
        z, M, _ = body_of(name); v = M @ (Matrix(z["head_R"]) @ Vector((0, -1, 0))); return math.atan2(v.x, v.y)
    if isinstance(f, str) and f in POS: return math.atan2(POS[f]["x"] - p["x"], POS[f]["y"] - p["y"])
    return math.radians(float(f)) if not isinstance(f, str) else math.pi


BODIES = D.get("bodies", {}); _bodies = {}; NOW = [None]   # NOW: the setup being built, for a pose of its own


def body_of(name):
    """the body's file for this moment, its turn about z and where its hips are"""
    own = f"blocking/bodies/{LOC}_{name}_{NOW[0]}.json"; f = own if NOW[0] and "pose" in ((D["setups"][NOW[0]].get("positions") or {}).get(name) or {}) else f"blocking/bodies/{LOC}_{name}.json"
    if f not in _bodies: _bodies[f] = json.load(open(f, encoding="utf-8"))
    z = _bodies[f]; p = POS[name]
    return z, Matrix.Rotation(math.pi - facing_angle(name), 3, "Z"), Vector((p["x"], p["y"], p.get("z", 0.55) if z["sit"] else p.get("z", 0.0) - z["foot"]))


def eye(name):
    if name in BODIES: z, M, at = body_of(name); return M @ Vector(z["eye"]) + at
    p = POS[name]; return Vector((p["x"], p["y"], EYE_Z[POST.get(name, "standing")] + p.get("z", 0.0)))   # "z": standing on a rung, a step, a stage


ORDER = list(D.get("people", {})) + [n for n in POS if n not in D.get("people", {})]   # a person keeps their colour in every setup


def build_people():
    """the mannequins of POS; called again for a setup that brings its own "positions" (a later moment on the same set)"""
    for o in list(people_col.objects): bpy.data.objects.remove(o, do_unlink=True)
    for i, (n, p) in enumerate(POS.items()):
        post = POST.get(n, "standing"); a = facing_angle(n)
        own = D.get("colors", {}).get(n); rgb = tuple(own) if own else PERSON_COLORS[ORDER.index(n) % len(PERSON_COLORS)]
        e = eye(n); objs = []
        if n in BODIES:
            z, M, at = body_of(n); b_ = BODIES[n]; V = [M @ Vector(v) + at for v in z["V"]]; skin = (0.80, 0.60, 0.50)
            o = link(f"{n}_body", V, z["F"], skin); rgbs = [skin, b_.get("top", rgb), b_.get("legs", (0.12, 0.16, 0.26)), b_.get("shoes", (0.2, 0.14, 0.1)), b_.get("hair_color", (0.12, 0.08, 0.05)), (0.85, 0.84, 0.82), (0.07, 0.05, 0.04), (0.60, 0.30, 0.28)]
            for c_ in rgbs[1:]: o.data.materials.append(mat(tuple(c_)))
            o.data.polygons.foreach_set("material_index", z["grp"]); objs.append(o)
            if b_.get("hair", "short") != "none":   # a cap round the skull, for longer hair a curtain at the back and the sides
                hc = b_.get("hair_color", (0.12, 0.08, 0.05)); Rh = M @ Matrix(z["head_R"]); long_ = {"short": 0.0, "chin": 0.10, "shoulder": 0.20, "long": 0.34}[b_.get("hair", "short")]
                vs, fs = [], []; nu, nv = 28, 14; up0 = Rh @ Vector((0, 0.095, 0.035)) + e
                for iv in range(nv + 1):
                    for iu in range(nu + 1):
                        th = math.radians(-180 + 360 * iu / nu); ph = math.radians(90 * iv / nv)   # 0 = the back of the head
                        front = max(0.0, -math.cos(th)); low = -0.02 - long_ * (1 - front ** 0.5) if front < 0.55 else 0.062 * front
                        x_, y_ = math.sin(th) * 0.095, math.cos(th) * 0.112
                        if iv <= nv // 2: q = iv / (nv // 2); zz = low + (0.02 - low) * q; sc = 1.0
                        else: a_ = math.pi / 2 * (iv - nv // 2) / (nv - nv // 2); zz = 0.02 + 0.105 * math.sin(a_); sc = math.cos(a_)
                        vs.append(Rh @ Vector((x_ * sc, y_ * sc, zz)) + up0)
                for iv in range(nv):
                    for iu in range(nu): k0 = iv * (nu + 1) + iu; fs.append((k0, k0 + 1, k0 + nu + 2, k0 + nu + 1))
                objs.append(link(f"{n}_hair", vs, fs, hc))
            cR = M @ Matrix(z["chest_R"]); nk = M @ Vector(z["neck"]) + at   # a collar: a ring round the neck, lower at the throat
            ring = [nk + cR @ Vector((math.sin(q) * 0.092, math.cos(q) * 0.086 - 0.010, 0.004 + 0.030 * math.cos(q))) for q in (2 * math.pi * k_ / 36 for k_ in range(37))]
            objs.append(tube(f"{n}_collar", ring, 0.026, rgbs[1]))
            pose = ((D["setups"][NOW[0]].get("positions") or {}).get(n) or {}).get("pose") if NOW[0] else None
            for h_ in (pose or b_.get("pose", {})).get("holds", []):   # what the person holds, in the body's own frame like the hands
                o = box(f"{n}_{h_['name']}", tuple(M @ Vector(h_["at"]) + at), h_["dims"], tuple(h_.get("color", (.8, .8, .8))), shape=h_.get("shape", "box"))
                rx, ry, rz = h_.get("rot", (0, 0, 0)); o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz) + math.pi - facing_angle(n)); objs.append(o)
            for o in objs:
                for c in list(o.users_collection): c.objects.unlink(o)
                people_col.objects.link(o)
            continue
        fwd = Vector((math.sin(a), math.cos(a), 0))
        if post == "sitting":
            objs.append(box(f"{n}_chair", (p["x"] - fwd.x * 0.05, p["y"] - fwd.y * 0.05, 0.23), (0.45, 0.45, 0.46), (0.25, 0.2, 0.15), math.degrees(-a)))
            objs.append(box(f"{n}_legs", (p["x"] + fwd.x * 0.2, p["y"] + fwd.y * 0.2, 0.5), (0.32, 0.45, 0.14), rgb, math.degrees(-a)))
            torso_z = 0.78
        else:
            objs.append(box(f"{n}_legs", (p["x"], p["y"], 0.44 + p.get("z", 0.0)), (0.30, 0.20, 0.88), rgb, math.degrees(-a)))
            torso_z = 1.18 + p.get("z", 0.0)
        objs.append(box(f"{n}_body", (p["x"], p["y"], torso_z), (0.40, 0.24, 0.60), rgb, math.degrees(-a)))
        objs.append(box(f"{n}_neck", (p["x"], p["y"], e.z - 0.13), (0.10, 0.10, 0.10), (0.85, 0.70, 0.60)))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(p["x"], p["y"], e.z + 0.03)); hd = bpy.context.object
        hd.name = f"{n}_head"; hd.data.materials.append(mat((0.85, 0.70, 0.60))); bpy.ops.object.shade_smooth(); objs.append(hd)
        al = facing_angle(n, "look"); lk = Vector((math.sin(al), math.cos(al), 0))
        objs.append(box(f"{n}_nose", (p["x"] + lk.x * 0.09, p["y"] + lk.y * 0.09, e.z - 0.01), (0.03, 0.03, 0.04), (0.75, 0.55, 0.45)))
        for o in objs:
            for c in list(o.users_collection): c.objects.unlink(o)
            people_col.objects.link(o)


build_people()
BASE_POS = dict(POS)


# ---- light ---------------------------------------------------------------------------------------------------------
def kelvin_rgb(k):
    t = k / 100
    r = 255 if t <= 66 else 329.698727446 * (t - 60) ** -0.1332047592
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * (t - 60) ** -0.0755148492
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    return tuple(max(0.0, min(1.0, v / 255)) for v in (r, g, b))


Lt = D.get("light", {}); K = Lt.get("kelvin", 5600); ratio = Lt.get("ratio", 4); src = Lt.get("source", "").lower()
col = kelvin_rgb(K)
if Lt.get("pos"):
    bpy.ops.object.light_add(type="AREA", location=Lt["pos"]); li = bpy.context.object; li.data.energy = 400; li.data.size = 1.0
    li.rotation_euler = (Vector((0, 0, 1.0)) - Vector(Lt["pos"])).to_track_quat("-Z", "Y").to_euler()
elif "window" in src and R["windows"]:
    w0 = R["windows"][0]; s = w0["wall"]; sill = w0.get("sill", 0.9); zc = sill + w0["height"] / 2
    at = {"N": (w0["at"], DP / 2 - 0.02, zc), "S": (w0["at"], -DP / 2 + 0.02, zc),
          "E": (W / 2 - 0.02, w0["at"], zc), "W": (-W / 2 + 0.02, w0["at"], zc)}[s]
    inward = {"N": (0, -1, -0.25), "S": (0, 1, -0.25), "E": (-1, 0, -0.25), "W": (1, 0, -0.25)}[s]
    bpy.ops.object.light_add(type="AREA", location=at); li = bpy.context.object
    li.data.shape = "RECTANGLE"; li.data.size = w0["width"]; li.data.size_y = w0["height"]
    li.data.energy = 900 * w0["width"] * w0["height"]
    li.rotation_euler = Vector(inward).to_track_quat("-Z", "Y").to_euler()
elif ("lamp" in src or "light" in src) and "lamp" in FURN:
    f = FURN["lamp"]; bpy.ops.object.light_add(type="POINT", location=(f["x"], f["y"], f.get("h", 1.6) + 0.05))
    li = bpy.context.object; li.data.energy = 150; li.data.shadow_soft_size = 0.2
else:
    sd = 1 if Lt.get("side", "left") == "right" else -1; ang = math.radians(Lt.get("angle", 45))
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 5)); li = bpy.context.object; li.data.energy = 4
    li.rotation_euler = (math.radians(50), 0, sd * (math.pi - ang))
li.data.color = col; li.name = "key_light"
SC.world = bpy.data.worlds.new("fill"); g = max(0.3, min(0.7, 2.4 / max(ratio, 1)))
SC.world.color = (g * 0.95, g * 0.95, g)
try:   # Blender 4 and 5 worlds use a node tree; the plain colour above is only the fallback
    SC.world.use_nodes = True
    bg = SC.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (g * 0.95, g * 0.95, g, 1); bg.inputs["Strength"].default_value = 1.0
except Exception:
    pass
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
SC.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in eng else ("BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_WORKBENCH")
try:
    SC.eevee.taa_render_samples = 16 if QUICK else 32
    if BODIES: SC.eevee.use_gtao = True; SC.eevee.gtao_distance = 0.5; SC.eevee.gtao_factor = 1.6; SC.eevee.use_soft_shadows = True; li.data.angle = 0.3 if li.data.type == "SUN" else 0
except Exception: pass
bpy.context.view_layer.update()


# ---- cameras -------------------------------------------------------------------------------------------------------
def rot_toward_camera_side(u, deg):
    """rotate a horizontal unit vector by deg towards the camera side (-y)."""
    a = math.radians(deg); c1 = Vector((u.x * math.cos(a) - u.y * math.sin(a), u.x * math.sin(a) + u.y * math.cos(a), 0))
    c2 = Vector((u.x * math.cos(-a) - u.y * math.sin(-a), u.x * math.sin(-a) + u.y * math.cos(-a), 0))
    return c1 if c1.y < c2.y else c2


def target_point(t):
    if isinstance(t, str) and t in FURN:
        f = FURN[t]; return Vector((f["x"], f["y"], f.get("z", 0.0) + f.get("h", 0.75)))
    if isinstance(t, (list, tuple)): return Vector(t)
    return Vector((0, 0, 0.75))


def place(k, st):
    size = st.get("size", "MS").upper(); h = SIZES.get(size, 1.0); f = st.get("lens", DEFLENS.get(size, 50)); d = h * f / 36
    notes = []; fr = [n for n in st.get("frames", []) if n in POS]; sp = st.get("speaker", fr[0] if fr else None)
    off = {"slightly_high": 0.25, "slightly_low": -0.25}.get(st.get("angle", "eye"), 0)
    if "cam" in st:
        pos = Vector(st["cam"]); aim = Vector(st.get("aim", (0, 0, 1.2)))
        return pos, aim, st.get("lens", f), h, ["camera placed by hand"]
    if size == "INSERT":
        tgt = target_point(st.get("target"))
        v = Vector((0, -0.02, 1)).normalized() if st.get("top_down") else Vector((0, -1, 0.9)).normalized()
        return tgt + v * d, tgt, f, h, notes
    if len(fr) == 1:
        S = eye(sp); partner = st.get("over")
        if not partner:
            fa = POS[sp].get("face"); partner = fa if isinstance(fa, str) and fa in POS else None
        if partner:
            u = eye(partner) - S; u.z = 0; dist_p = u.length; u.normalize()
            if st.get("over"):
                th = math.degrees(math.atan2(0.22, max(dist_p, 0.3)))   # the line to the speaker passes 0.22 m beside the listener's head
                Dd = max(d, dist_p + 0.8); v = rot_toward_camera_side(u, th)
                if Dd > d + 0.01:
                    f = round(36 * Dd / h); notes.append(f"camera behind {partner} at {Dd:.1f} m: {f} mm keeps the {size}")
            else:
                Dd = d; v = rot_toward_camera_side(u, 30)
        else:
            a = facing_angle(sp, "look"); v = rot_toward_camera_side(Vector((math.sin(a), math.cos(a), 0)), 15); Dd = d
        pos = S + v * Dd; pos.z = S.z + off
        tops = S.z + 0.12
        aim = Vector((S.x, S.y, (tops + 0.08 * h + 0.02 - h / 2) if h < 1.8 else pos.z - off))
    else:
        pts = [eye(n) for n in fr]; C = sum(pts, Vector()) / len(pts)
        arr = st.get("arrangement", "side")
        if arr == "depth" and len(fr) >= 2:
            ax = eye(fr[0]) - eye(fr[1]); ax.z = 0; ax.normalize(); v = rot_toward_camera_side(ax, 14)
        else:
            ax = eye(fr[1]) - eye(fr[0]); ax.z = 0; ax.normalize(); v = Vector((-ax.y, ax.x, 0))
            if v.y > 0: v = -v
        Dd = d
        if arr == "depth":
            need = (eye(fr[0]) - C).length + 0.8
            if Dd < need: Dd = need; f = round(36 * Dd / h); notes.append(f"camera pushed back to {Dd:.1f} m to stay in front of {fr[0]}: {f} mm")
        sp_eye = eye(sp) if sp else C
        pos = C + v * Dd; pos.z = sp_eye.z + off
        top = max(p.z for p in pts) + 0.12
        aim = Vector((C.x, C.y, pos.z - off if h >= 1.8 else top + 0.08 * h + 0.02 - h / 2))
    # keep the camera inside the room
    m = 0.15; inside = Vector((min(max(pos.x, -W / 2 + m), W / 2 - m), min(max(pos.y, -DP / 2 + m), DP / 2 - m), pos.z))
    if (inside - pos).length > 0.01:
        D2 = (Vector((inside.x, inside.y, 0)) - Vector((aim.x, aim.y, 0))).length
        f = max(14, round(36 * D2 / h)); notes.append(f"room too small: camera at the wall, {D2:.1f} m away, lens widened to {f} mm")
        pos = inside
    return pos, aim, f, h, notes


def make_cam(name, pos, aim, lens, vertical=True):
    bpy.ops.object.camera_add(location=pos); c = bpy.context.object; c.name = name
    c.data.lens = lens; c.data.sensor_width = 36; c.data.sensor_height = 36   # the 36 mm side spans the frame's long side, as in shot_spec
    c.data.sensor_fit = "VERTICAL" if vertical else "HORIZONTAL"
    c.data.clip_start = 0.05
    c.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return c


def set_res(vertical):
    SC.render.resolution_x, SC.render.resolution_y = (1080, 1920) if vertical else (3840, 2160)
    SC.render.resolution_percentage = 50 if QUICK else 100


def render(cam, path, people):
    SC.camera = cam; people_col.hide_render = not people; SC.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def where(cam, p):
    v = world_to_camera_view(SC, cam, Vector(p)); return v.x, 1 - v.y, v.z


def visible_items(cam):
    out = []
    for n, f in FURN.items():
        x, y, z = where(cam, (f["x"], f["y"], f.get("z", 0.0) + f.get("h", 0.75) / 2))
        if z > 0 and -0.05 <= x <= 1.05 and -0.05 <= y <= 1.05:
            hor = "on the left" if x < 0.33 else "in the centre" if x < 0.66 else "on the right"
            dist = "near the camera" if z < 2.0 else "further back"
            out.append(f"the shape {hor}, {dist}: {f.get('desc', f['name'])}")
    return out


setups = D.get("setups", {}); report = {"location": LOC, "setups": {}}
depsgraph = bpy.context.evaluated_depsgraph_get()
say(f"## {LOC}: Blender set {W:g} x {DP:g} x {H:g} m, {len(FURN)} furniture items, {len(POS)} people, light: {li.data.type.lower()} {K}K")
say("| Setup | Camera (x, y, z) | Lens, distance | Faces in 9:16 (eyes / mouth from the top) | Notes |")
say("|---|---|---|---|---|")
prompts = {}
LOGIC = ("Every door fully closed or clearly open, light only from the visible window or lamp, every object in one "
         "clear state. No people, no readable text, no logos, no brands.")
style = D.get("style", "a real lived-in room")
for k, st in setups.items():
    if ONLY and k not in ONLY: continue
    size = st.get("size", "MS").upper()
    now = {**BASE_POS, **st.get("positions", {})}; now = {n: p for n, p in now.items() if p}   # null = this person is not here now
    fresh = any(n in BODIES and p and "pose" in p for n, p in (st.get("positions") or {}).items()) or NOW[0] != k and any(n in BODIES for n in now)
    NOW[0] = k
    if now != POS or fresh:
        POS.clear(); POS.update(now); build_people(); bpy.context.view_layer.update(); depsgraph = bpy.context.evaluated_depsgraph_get()
    pos, aim, lens, h, notes = place(k, st)
    cam = make_cam(f"SETUP_{k}", pos, aim, lens); set_res(True); bpy.context.view_layer.update()
    faces, fr = [], [n for n in st.get("frames", []) if n in POS]
    sides = dict(st.get("sides", {}))
    if st.get("screen") and fr: sides[st.get("speaker", fr[0])] = st["screen"]
    sp = st.get("speaker", fr[0] if fr else None)
    for n in fr:
        e = eye(n); ex, ey, ez = where(cam, e); mx, my, mz = where(cam, e - Vector((0, 0, 0.06)))
        cx, cy, cz = where(cam, e - Vector((0, 0, 0.11)))
        faces.append(f"{n} {ey:.0%} / {my:.0%}")
        if ez <= 0 or not (0 <= ex <= 1 and -0.02 <= ey <= 1.02): WARN(f"SETUP {k}: {n}'s face is outside the frame")
        else:
            side = "left" if ex < 0.5 else "right"
            if len(fr) > 1 and abs(ex - 0.5) > 0.08 and n in sides and sides[n] != side:
                WARN(f"SETUP {k}: {n} lands screen-{side}, the plan says screen-{sides[n]}: the camera crossed the line")
            a_ = facing_angle(n, "look"); nx, ny, nz = where(cam, e + Vector((math.sin(a_), math.cos(a_), 0)) * 0.15)
            look = "right" if nx - ex > 0.01 else "left" if nx - ex < -0.01 else None
            if len(fr) == 1 and st.get("look") and look and look != st["look"]:
                WARN(f"SETUP {k}: {n} looks screen-{look} from this camera, the plan says screen-{st['look']}: the eyeline breaks, move the camera to the other side of {n}'s gaze")
            if n == sp:
                lo, hi = CROP["4:5"]
                if ey < lo or cy > hi: WARN(f"SETUP {k}: speaker {n} outside 4:5 (eyes {ey:.0%}, chin {cy:.0%})")
            to_cam = (pos - e).normalized()
            to_light = (-(li.matrix_world.to_quaternion() @ Vector((0, 0, -1)))) if li.data.type == "SUN" else (li.location - e).normalized()
            if to_cam.dot(to_light) < -0.2:
                WARN(f"SETUP {k}: {n} has the light behind them from this camera, the face falls into shadow; move the person, the camera side or the light, or keep it as a deliberate silhouette")
            d_ = (e - pos); hit = SC.ray_cast(depsgraph, pos, d_.normalized(), distance=d_.length - 0.02)
            if hit[0] and hit[4] is not None and not hit[4].name.startswith(n):
                WARN(f"SETUP {k}: {n}'s face is blocked by '{hit[4].name}'")
    for n in POS:
        if n not in fr and size not in ("WS",):
            x, y, z = where(cam, eye(n))
            if z > 0 and 0.1 <= x <= 0.9 and 0.0 <= y <= 0.8 and st.get("over") != n:
                notes.append(f"{n} is also in frame")
    want = st.get("landmarks", {})
    for lm in D.get("landmarks", []):
        ob = bpy.data.objects.get(lm)
        if not ob: WARN(f"landmark {lm}: no such piece in the set"); continue
        pts = [ob.matrix_world @ v.co for v in ob.data.vertices][::3]; sh = [where(cam, q) for q in pts]
        inn = [(q, v) for q, v in zip(pts, sh) if v[2] > 0.05 and 0 <= v[0] <= 1 and 0 <= v[1] <= 1]; free = 0; xs = []
        for q, v in inn:
            dd = q - pos; hh = SC.ray_cast(bpy.context.evaluated_depsgraph_get(), pos + dd.normalized() * 0.05, dd.normalized(), distance=max(0.01, dd.length - 0.08))
            if not hh[0] or hh[4].name == lm: free += 1; xs.append(v[0])
        a_, b_ = len(inn) / len(pts), free / len(pts); side = "-" if not xs else "left" if sum(xs) / len(xs) < 0.42 else "right" if sum(xs) / len(xs) > 0.58 else "middle"
        notes.append(f"{lm}: {a_:.0%} in the frame, {b_:.0%} seen, {side}")
        if 0.02 < a_ < 0.45: WARN(f"SETUP {k}: {lm} is cut to a stump ({a_:.0%} in the frame): show it clearly or keep it out")
        if lm in want and (want[lm] or "-") != side: WARN(f"SETUP {k}: {lm} lands {side}, the plan says {want[lm] or 'not in the frame'}")
    dist = (aim - pos).length
    say(f"| {k} | {pos.x:.2f}, {pos.y:.2f}, {pos.z:.2f} | {lens} mm, {dist:.1f} m | {'; '.join(faces) or '-'} | {'; '.join(notes) or '-'} |")
    render(cam, f"blocking/{LOC}_view_{k}.png", True)
    ref = f"locations/{LOC}_blockout_{k}.png"
    if not VIEWS: render(cam, ref, False)
    items = visible_items(cam)
    prompts[ref] = ("Edit the reference image. Turn this grey 3D blockout into a photoreal photograph of " + style +
                    ". Keep exactly the room layout, the camera position, lens and perspective, the walls, door and window "
                    "openings and the direction of the light. Every simple shape becomes the real object in the same place "
                    "and size: " + ("; ".join(items) if items else "keep the empty room") + ". " + LOGIC)
    report["setups"][k] = {"size": size, "cam": [round(c, 3) for c in pos], "aim": [round(c, 3) for c in aim], "lens": lens,
                           "distance": round(dist, 2), "faces": faces, "notes": notes, "ref": ref}
for m, v in (D.get("masters", {}) if MASTER else {}).items():   # the wides that ref_crops.py cuts every setup's background from
    w_, h_ = v.get("size", [3840, 2160]); mc = make_cam(f"MASTER_{m}", v["cam"], v["aim"], v["lens"], vertical=h_ > w_)
    SC.render.resolution_x, SC.render.resolution_y = w_ // 2, h_ // 2; SC.render.resolution_percentage = 50 if QUICK else 100
    gone = [o for o in bpy.data.objects if not o.hide_render and any(o.name == n or o.name.startswith((n + ".", n + "_")) for n in v.get("hide", []))]
    for o in gone: o.hide_render = True
    mref = f"locations/{LOC}_blockout_master{m}.png"; render(mc, mref, False); items = [x for x in visible_items(mc) if not any(x.endswith(": " + FURN[n].get("desc", n)) for n in v.get("hide", []) if n in FURN)]
    for o in gone: o.hide_render = False
    prompts[mref] = ("Edit the reference image. Turn this grey 3D blockout into a photoreal wide photograph of " + style + ". Keep exactly the layout, the camera, lens and perspective and the light direction. "
                     "Every simple shape becomes the real object in the same place and size: " + "; ".join(items) + ". " + LOGIC)
    report.setdefault("masters", {})[m] = {"cam": v["cam"], "aim": v["aim"], "lens": v["lens"], "ref": mref}; say(f"wide {m}: {mref} ({w_} x {h_} for the photo, {v['lens']} mm)")
if MASTER and not D.get("masters"):
    zc = 1.5; D_ = DP - 0.3; lens = max(14, min(35, round(36 * D_ / (W * 1.05))))
    mc = make_cam("MASTER", (0, -DP / 2 + 0.15, zc), (0, DP / 2, 1.2), lens, vertical=False); set_res(False)
    mref = f"locations/{LOC}_blockout_master.png"; render(mc, mref, False)
    items = visible_items(mc)
    prompts[mref] = ("Edit the reference image. Turn this grey 3D blockout into a photoreal wide photograph of " + style +
                     ". Keep exactly the room layout, the camera, lens and perspective, the openings and the light direction. "
                     "Every simple shape becomes the real object in the same place and size: " + "; ".join(items) + ". " + LOGIC)
    say(f"master 16:9: {mref} ({lens} mm from the camera-side wall)")
    report["master"] = {"lens": lens, "ref": mref}
def keep(path, new, key=None):
    """a run of --only setups updates its own entries and keeps the others"""
    if not (ONLY and os.path.exists(path)): return new
    old = json.load(open(path, encoding="utf-8")); (old.get(key, {}) if key else old).update(new[key] if key else new); return old


pp, cp = f"tmp/{LOC}_photoreal_prompts.json", f"blocking/{LOC}_cameras.json"
if not VIEWS or not os.path.exists(pp): json.dump(keep(pp, prompts), open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(keep(cp, report, "setups"), open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
NOW[0] = None
if POS != BASE_POS or BODIES: POS.clear(); POS.update(BASE_POS); build_people()
people_col.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f"blocking/{LOC}_set.blend"))
say(f"renders: blocking/{LOC}_view_<setup>.png (with mannequins), locations/{LOC}_blockout_<setup>.png (empty, to make photoreal)")
say(f"photoreal prompts: tmp/{LOC}_photoreal_prompts.json; scene: blocking/{LOC}_set.blend")
for w in warns: say(w)
say(f"{LOC}: SET DONE, " + (f"{len(warns)} WARNING(S): fix positions or setups, or say why they stay" if warns else "no warnings"))
