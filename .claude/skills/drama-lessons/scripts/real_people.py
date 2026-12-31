#!/usr/bin/env python3
"""Real human bodies for blender_set.py: posed, dressed in plain colours, with the right height, age, weight and hands.
Boxes with a ball on top do not show whether a person can sit, reach or turn like that; a body with joints does.
    python3 real_people.py blocking/<Lxx>_setups.json        (blender_set.py calls it by itself when the file has "bodies")
"bodies": {"Sarah": {"gender": "female", "age": 48, "height": 1.65, "weight": 0.85, "hair": "shoulder", "hair_color": [r, g, b],
                     "top": [r, g, b], "legs": [r, g, b], "shoes": [r, g, b], "local": {"stomach-navel-out": 0.3},
                     "pose": {...}}}                      weight 0 to 1: 0.35 slim, 0.5 average, 0.85 heavy
A setup's "positions" may give a person another "pose" for that moment ("positions": {"Sarah": {..., "pose": {...}}}).
pose, all optional, in the body's own frame: metres from the hips, x to the person's LEFT, y negative = FORWARD, z up; degrees:
  "sit": true               hips bent; "feet": [[x, y, z], [x, y, z]] = left and right ankle; standing needs no feet
  "lean": 18                the back leans backward (negative: forward); "twist": 15 = chest to the person's left (negative: right);
  "side": 6                 the upper body leans over to the person's left (negative: right)
  "head": [yaw, pitch]      where the head points, against the hips: yaw to the person's left, pitch up; "eyes": 80 = the eyes turn further than the head
  "hands": {"L": {"at": [x, y, z], "fingers": [x, y, z], "palm": [x, y, z], "curl": 35, "elbow": [x, y, z]}, "R": {...}}
                            at = the wrist, fingers = where the fingers point, palm = where the palm looks, elbow = which way it bends out
  "holds": [{"name": "cup", "at": [x, y, z], "dims": [w, d, h], "shape": "cylinder", "color": [r, g, b], "rot": [x, y, z]}]   things in the hands
Writes blocking/bodies/<Lxx>_<name>[_<setup>].json (mesh, colour groups, eye, wrists) and prints per body: height, eye height above the
hips, and WARN when a hand or foot target is out of reach (the arm is stretched): then the prop or the seat is in the wrong place.
The body model is Anny 0.6.2 (NAVER, Apache 2.0) on MakeHuman's CC0 bodies, fetched once from PyPI at the fixed versions and hashes below."""
import json, math, os, subprocess, sys
HOME = os.path.expanduser("~/.cache/td_people/0.6.2")
PINS = ["anny==0.6.2 --hash=sha256:bad70bdc2be0dfa9880d60129c3a1339678f08f493184f637dc2825c3e27b8d2", "roma==1.7.1 --hash=sha256:f213b7129710e60bc48d592b72f58cd7f2cbe74e70e9c47a02e5f989d57dc5bc", "trimesh==4.5.3 --hash=sha256:c56ccbf7e2783eadcc1eec191273fcb08801c74a03f2a08c8a5dcc3d55b031e3"]


def ready():
    if not os.path.isdir(HOME + "/lib/anny"):
        os.makedirs(HOME, exist_ok=True); open(HOME + "/req.txt", "w").write("\n".join(PINS) + "\n")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--only-binary", ":all:", "--require-hashes", "--target", HOME + "/lib", "-r", HOME + "/req.txt"], check=True)
    os.environ.setdefault("ANNY_CACHE_DIR", HOME + "/cache"); sys.path.insert(0, HOME + "/lib")


def main(path):
    ready()
    import warnings; warnings.filterwarnings("ignore")
    import numpy as np, torch, anny
    D = json.load(open(path, encoding="utf-8")); LOC = D.get("location", "Lxx"); B = D.get("bodies", {}); os.makedirs("blocking/bodies", exist_ok=True)
    m = anny.Anny(local_changes="default").to(dtype=torch.float32); names = list(m.bone_labels); ix = {n: i for i, n in enumerate(names)}
    parent = [int(p) for p in m.bone_parents]
    F = np.asarray(m.faces); w = m.vertex_bone_weights.cpu().numpy(); wi = m.vertex_bone_indices.cpu().numpy()
    main_bone = wi[np.arange(len(w)), w.argmax(1)]
    unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)

    def rot(axis, deg):
        a = unit(axis); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K

    def align(a, b):   # the smallest turn that brings direction a onto b
        a, b = unit(a), unit(b); v = np.cross(a, b); c = float(a @ b)
        if np.linalg.norm(v) < 1e-6: return np.eye(3) if c > 0 else rot((1, 0, 0), 180)
        return rot(v, math.degrees(math.atan2(np.linalg.norm(v), c)))

    def frame(f, p):
        f = unit(f); p = np.asarray(p, float); p = unit(p - f * (p @ f)); return np.stack([f, p, np.cross(f, p)], 1)

    def shape(b, h):
        age = b.get("age", 45); g = {"female": 1.0, "male": 0.0}[b.get("gender", "female")]
        a = 2 / 3 + max(0, age - 25) / 65 / 3 if age >= 25 else 1 / 3 + (age - 10) / 15 / 3 if age >= 10 else age / 10 / 3
        return {"gender": g, "age": min(1.0, a), "muscle": b.get("muscle", 0.45), "weight": b.get("weight", 0.5), "height": h, "proportions": b.get("proportions", 0.5)}

    def run(b, h, D_):
        P = torch.eye(4)[None, None].repeat(1, len(names), 1, 1); P[0, :, :3, :3] = torch.tensor(np.stack(D_), dtype=torch.float32)
        with torch.no_grad(): o = m(pose_parameters=P, phenotype_kwargs=shape(b, h), local_changes_kwargs=b.get("local", {}))
        return o["vertices"][0].numpy().astype(float), o["bone_poses"][0, :, :3, 3].numpy().astype(float)

    I = [np.eye(3)] * len(names)
    rest_V = lambda b, h: run(b, h, I)[0]

    def make(n, b, pose, tag):
        lo, hi = 0.0, 1.0
        for _ in range(9):
            h = (lo + hi) / 2; V, J = run(b, h, I); s = V[:, 2].max() - V[:, 2].min()
            lo, hi = (h, hi) if s < b.get("height", 1.66) else (lo, h)
        rest = J; feet0 = V[:, 2].min(); W = [np.eye(3) for _ in names]; warn = []
        lean, tw = pose.get("lean", 0), pose.get("twist", 0); hy, hp = pose.get("head", [0, 0])
        Wr = rot((0, 1, 0), pose.get("side", 0)) @ rot((1, 0, 0), -lean)   # the forward side is -y: leaning back turns the head towards +y
        def setw(bone, R): W[ix[bone]] = R
        base = rot((1, 0, 0), -lean) if pose.get("sit") else np.eye(3)
        for i in range(len(names)): W[i] = base
        up = Wr
        for k, s in enumerate(("spine05", "spine04", "spine03", "spine02", "spine01")): setw(s, rot((0, 0, 1), tw * (k + 1) / 5) @ up)
        chest = rot((0, 0, 1), tw) @ up
        for i, nm in enumerate(names):
            if any(k in nm for k in ("clavicle", "shoulder", "arm", "wrist", "finger", "metac")): W[i] = chest
        headR = rot((0, 0, 1), hy) @ rot((1, 0, 0), -hp)
        import roma
        q0, q1 = (roma.rotmat_to_unitquat(torch.tensor(x)) for x in (chest, headR))
        for k, s in enumerate(("neck01", "neck02", "neck03", "head")):
            setw(s, roma.unitquat_to_rotmat(roma.unitquat_slerp(q0, q1, torch.tensor([(k + 1) / 4.0], dtype=torch.float64))[0]).numpy())
        for e in ("eye.L", "eye.R"): setw(e, rot((0, 0, 1), pose.get("eyes", hy)) @ rot((1, 0, 0), -hp))

        def local(): return [W[i] if parent[i] < 0 else W[parent[i]].T @ W[i] for i in range(len(names))]

        def limb(a1, a2, b1, b2, end, target, pole, what):
            _, J = run(b, h, local()); r = J[ix[a1]]; l1 = np.linalg.norm(rest[ix[b1]] - rest[ix[a1]]); l2 = np.linalg.norm(rest[ix[end]] - rest[ix[b1]])
            t = np.asarray(target, float); d = np.linalg.norm(t - r)
            if d > (l1 + l2) * 0.995: warn.append(f"{what} is {(d - l1 - l2) * 100:+.0f} cm out of reach"); t = r + (t - r) / d * (l1 + l2) * 0.995; d = (l1 + l2) * 0.995
            u = unit(t - r); c = (l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d); c = max(-1, min(1, c)); p = np.asarray(pole, float); p = unit(p - u * (p @ u))
            k = r + u * l1 * c + p * l1 * math.sqrt(max(0, 1 - c * c))
            R1 = align(W[ix[a1]] @ (rest[ix[b1]] - rest[ix[a1]]), k - r) @ W[ix[a1]]; W[ix[a1]] = W[ix[a2]] = R1
            R2 = align(R1 @ (rest[ix[end]] - rest[ix[b1]]), t - k) @ R1; W[ix[b1]] = W[ix[b2]] = R2; return R2

        if pose.get("sit") or pose.get("feet"):
            ft = pose.get("feet") or [[0.11, -0.45, -0.42], [-0.11, -0.45, -0.42]]
            for s, t in zip("LR", ft):
                limb(f"upperleg01.{s}", f"upperleg02.{s}", f"lowerleg01.{s}", f"lowerleg02.{s}", f"foot.{s}", t, (0.15 if s == "L" else -0.15, -0.5, 1), f"{n}'s {'left' if s == 'L' else 'right'} foot")
                Rf = rot((1, 0, 0), -pose.get("toe_up", 0))
                for i, nm in enumerate(names):
                    if nm.endswith("." + s) and (nm.startswith("foot") or nm.startswith("toe")): W[i] = Rf
        H = pose.get("hands", {})
        for s in "LR":
            sg = 1 if s == "L" else -1; hd = H.get(s)
            if not hd:   # the arm hangs, a little away from the body
                for x in (f"upperarm01.{s}", f"upperarm02.{s}"): W[ix[x]] = rot((0, 1, 0), sg * 30) @ chest
                R2 = rot((1, 0, 0), -12) @ rot((0, 1, 0), sg * 36) @ chest
                for i, nm in enumerate(names):
                    if nm.endswith("." + s) and any(k in nm for k in ("lowerarm", "wrist", "finger", "metac")): W[i] = R2
                continue
            R2 = limb(f"upperarm01.{s}", f"upperarm02.{s}", f"lowerarm01.{s}", f"lowerarm02.{s}", f"wrist.{s}", hd["at"], hd.get("elbow", (sg * 0.5, 0.3, -1)), f"{n}'s {'left' if s == 'L' else 'right'} hand")
            f0 = rest[ix[f"finger3-1.{s}"]] - rest[ix[f"wrist.{s}"]]; side = rest[ix[f"finger2-1.{s}"]] - rest[ix[f"finger5-1.{s}"]]
            p0 = np.cross(f0, side) * sg; p0 = p0 if p0[2] < 0 else -p0   # in the rest pose the palm looks down
            Rh = R2 if "fingers" not in hd else frame(hd["fingers"], hd.get("palm", (0, 0, -1))) @ frame(f0, p0).T
            ax = np.cross(unit(f0), unit(p0)); cu = hd.get("curl", 20)
            for i, nm in enumerate(names):
                if nm.endswith("." + s) and any(k in nm for k in ("wrist", "finger", "metac")):
                    j = 0 if not nm.startswith("finger") or nm.startswith("finger1") else int(nm.split("-")[1][0])
                    W[i] = Rh @ rot(ax, cu * j) if j else (Rh @ rot(ax, cu * 0.4 * int(nm.split("-")[1][0])) if nm.startswith("finger1") else Rh)
        V, J = run(b, h, local())
        # colour groups: 0 skin, 1 top, 2 legs, 3 shoes, 4 brows, 5 eye, 6 iris, 7 lips
        grp = np.zeros(len(V), int); bn = np.array(names)[main_bone]
        for i, nm in enumerate(bn):
            grp[i] = 2 if nm.startswith(("root", "pelvis", "upperleg", "lowerleg")) else 3 if nm.startswith(("foot", "toe")) else 1 if nm.startswith(("spine", "clavicle", "shoulder", "upperarm", "lowerarm")) else 0
        grp[(grp == 2) & (np.array([x == "root" for x in bn]))] = 1
        N = np.zeros_like(V); tri = F[:, :3]; fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
        for c in range(3): np.add.at(N, tri[:, c], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        adj = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); adj = np.concatenate([adj, adj[:, ::-1]]); deg = np.bincount(adj[:, 0], minlength=len(V)) + 1e-9
        for _ in range(6):   # straight seams: every vertex takes the garment most of its neighbours wear
            votes = np.stack([np.bincount(adj[:, 0], weights=grp[adj[:, 1]] == g, minlength=len(V)) for g in range(4)], 1); votes[np.arange(len(V)), grp] += 0.5
            grp = np.where(np.char.find(bn.astype(str), "eye") >= 0, grp, votes.argmax(1))
        cloth = np.isin(grp, (1, 2)) & ~np.array([x.startswith(("wrist", "finger", "metac")) for x in bn])   # a jacket hangs over the body: it bridges the hollows and hides the anatomy
        seam = np.bincount(adj[:, 0], weights=grp[adj[:, 1]] != grp[adj[:, 0]], minlength=len(V)) > 0; free = (cloth & ~seam)[:, None]; V1 = V.copy()
        R0 = torch.tensor(rest_V(b, h), dtype=torch.float32); ar = np.zeros(len(V)); a3 = np.linalg.norm(np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]), axis=1)
        for c in range(3): np.add.at(ar, tri[:, c], a3)
        ci = np.where(cloth)[0]; trunk = np.array([x.startswith(("spine", "root", "pelvis", "clavicle")) for x in bn])[ci]
        sg = torch.tensor(np.where(trunk, 0.045, 0.016) * b.get("loose", 1.0), dtype=torch.float32)[:, None]; X = torch.tensor(V[ci], dtype=torch.float32); G = torch.exp(-torch.cdist(R0[ci], R0[ci]) ** 2 / (2 * sg ** 2)) * torch.tensor(ar[ci], dtype=torch.float32)[None]
        for _ in range(2): X = X * 0 + (G @ X) / G.sum(1, keepdim=True)   # every point of the cloth follows the average surface around it
        V1[ci] = np.where(free[ci], X.numpy(), V[ci]); V1 = np.where((cloth & seam)[:, None], np.stack([np.bincount(adj[:, 0], weights=V1[adj[:, 1], c], minlength=len(V)) for c in range(3)], 1) / deg[:, None], V1)
        N = np.zeros_like(V); fn = np.cross(V1[tri[:, 1]] - V1[tri[:, 0]], V1[tri[:, 2]] - V1[tri[:, 0]])
        for c in range(3): np.add.at(N, tri[:, c], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; back = np.zeros(len(V)); back[ci] = np.where(trunk, 0.016, 0.004)
        V = V1
        off = np.array([0, 0.028, 0.014, 0.012])[grp]   # cloth stands off the skin, softly at the seams
        for _ in range(3): off = 0.5 * off + 0.5 * np.bincount(adj[:, 0], weights=off[adj[:, 1]], minlength=len(V)) / deg
        V = V + N * (off + np.where(free[:, 0], back, 0))[:, None]
        Lh = (rest_V(b, h) - (rest[ix["eye.L"]] + rest[ix["eye.R"]]) / 2)[tri].mean(1); ax_ = np.abs(Lh[:, 0]); headf = np.isin(bn[tri[:, 0]], ["head", "neck03", "eye.L", "eye.R"])   # face marks, measured from the eyes
        fg = np.median(grp[tri], 1).astype(int); iseye = np.char.find(bn[tri[:, 0]].astype(str), "eye") >= 0
        fg[iseye] = 5; fg[iseye & (np.hypot(ax_ - abs(rest[ix["eye.L"]][0]), Lh[:, 2]) < 0.0065) & (Lh[:, 1] < 0)] = 6
        fg[headf & (Lh[:, 1] < 0.0) & (ax_ > 0.013) & (ax_ < 0.050) & (Lh[:, 2] > 0.017 - 0.10 * (ax_ - 0.03) ** 2 / 0.03) & (Lh[:, 2] < 0.024)] = 4
        fg[headf & (Lh[:, 1] < -0.005) & (ax_ < 0.024) & (np.abs(Lh[:, 2] + 0.068) < 0.0075 * (1 - (ax_ / 0.026) ** 2) + 0.001)] = 7
        eye = (J[ix["eye.L"]] + J[ix["eye.R"]]) / 2; hc = J[ix["head"]]; Rhd = W[ix["head"]]
        sit = bool(pose.get("sit")); R_ = lambda x, k=4: np.round(np.asarray(x, float), k).tolist()
        json.dump({"V": R_(V), "F": F.tolist(), "grp": fg.tolist(), "eye": R_(eye), "head_R": R_(Rhd, 6), "chest_R": R_(chest, 6), "neck": R_(J[ix["neck01"]]), "wrist_L": R_(J[ix["wrist.L"]]), "wrist_R": R_(J[ix["wrist.R"]]),
                   "foot": float(feet0 if not (sit or pose.get("feet")) else V[:, 2].min()), "sit": sit}, open(f"blocking/bodies/{LOC}_{n}{tag}.json", "w"))
        st = f"{n}{tag}: eyes {eye[2]:.2f} m above the hips, {'sitting' if pose.get('sit') else 'standing'}, " + (f"seat {-V[(np.abs(V[:, 1]) < 0.1) & (np.abs(V[:, 0]) < 0.2)][:, 2].min():.2f} m under them" if pose.get("sit") else f"feet {-feet0:.2f} m under them")
        print(st + "".join(f"\nWARN body {x}" for x in warn))

    for n, b in B.items():
        make(n, b, b.get("pose", {}), "")
        for k, st in D.get("setups", {}).items():
            p = (st.get("positions") or {}).get(n)
            if p and "pose" in p: make(n, b, p["pose"], "_" + k)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1])
