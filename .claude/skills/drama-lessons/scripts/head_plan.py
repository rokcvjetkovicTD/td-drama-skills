#!/usr/bin/env python3
"""Where the heads will be: the planned head of every framed person, drawn on the still or the empty background of its setup.
A background without people hides the commonest fault of a single: a string of lights, a lit branch, a bow or a porch roof
right above the hair is read as worn (antlers, a tiara, a hat; L588), and nobody sees it before the clip is paid for.

    python3 head_plan.py blocking/<Lxx>_setups.json [--only N,Y]                                   (run from the ad folder)
        -> tmp/<Lxx>_heads.jpg: every setup's newest locations/<Lxx>_set_<setup>*.png with the heads on it

LOOK at each: above and close around an outline only an even, dark surface; the lights stand beside the head, in the space the
person looks into. When they do not, move the crop of the background sideways (ref_crops.py "crop"): free, before the order.
A tree full of lights behind the whole picture is fine, it reads as a tree. The solid outline is the head as the setup's camera
sees it, the thin one lies ten points higher: where HappyWan puts a head without the full HEADROOM block (L592).
ref_crops.py and scene_check.py pre draw the same outlines on their sheets. It measures nothing on purpose: brightness above the
head called every tree a fault and missed a porch roof (C20_NEIGHBOUR_EN L04, 23 backgrounds). One thing it does measure: WARN when a
single's head is planned against the side of the frame (S37 there: planned at 57 to 101 percent, 13 to 34 percent of her face cut off)."""
import glob, json, math, os, sys
EYE = {"standing": 1.58, "sitting": 1.18}      # as blender_set.py builds the people


def boxes(D, k, C=None):
    """[(name, x, y, width, height)] of each framed person's head in setup k, as fractions of its 9:16 picture"""
    import numpy as np
    s = D["setups"].get(k, {}); c = s if all(x in s for x in ("cam", "aim", "lens")) else (C or {}).get(k); out = []
    if not c or s.get("size", "").upper() == "INSERT": return out
    cam = np.array(c["cam"], float); f = np.array(c["aim"], float) - cam; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); u = np.cross(r, f)
    pos = {**D.get("positions", {}), **s.get("positions", {})}
    for n in s.get("frames", []):
        q = pos.get(n)
        if not q: continue
        post = (s.get("people") or {}).get(n) or D.get("people", {}).get(n, "standing"); d = np.array([q["x"], q["y"], EYE.get(post, 1.58) + q.get("z", 0) + .02]) - cam; z = float(d @ f)
        if z < .3: continue
        g = c["lens"] / 36 / z; out.append((n, .5 + float(d @ r) * g * 16 / 9, .5 - float(d @ u) * g, .19 * g * 16 / 9, .27 * g))
    return out


def edges(D, C=None, ks=None):
    """WARN lines for the singles whose planned head reaches the side of the frame: the clip puts it at least that far out, and the edge cuts the face (C20_NEIGHBOUR_EN S37)"""
    out = []
    for k in ks or D["setups"]:
        b = boxes(D, k, C); s = D["setups"].get(k, {})
        if len(b) != 1 or s.get("size", "").upper() not in ("CU", "MCU", "MS"): continue
        n, x, _, w, _ = b[0]; l, r = 100 * (x - w / 2), 100 * (x + w / 2)
        if (l < 5 or r > 95) and w < .8: out.append(f"WARN SETUP {k}: {n}'s head is planned at {l:.0f} to {r:.0f} percent of the width, against the side of the frame: turn the aim (or shift the camera) so that its middle lies at 35 to 65")
    return out


def draw(im, bx):
    """the outlines on a PIL picture (changed in place)"""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); W, H = im.size
    for n, x, y, w, h in bx:
        for up, t in ((0, max(2, W // 130)), (.1, 1)):
            if up and h < .12: continue                     # a wide: the small head lands where it is planned
            d.ellipse(((x - w / 2) * W, (y - h / 2 - up) * H, (x + w / 2) * W, (y + h / 2 - up) * H), outline=(255, 255, 255) if not up else (255, 214, 90), width=t)
        if h > .06: d.text((x * W - 3 * len(n), y * H - 5), n, fill=(255, 255, 255))
    return im


def load(loc):
    """(setups file, cameras) of a location, or (None, None)"""
    f = f"blocking/{loc}_setups.json"; c = f"blocking/{loc}_cameras.json"
    if not os.path.exists(f): return None, None
    return json.load(open(f, encoding="utf-8")), (json.load(open(c, encoding="utf-8")).get("setups", {}) if os.path.exists(c) else {})


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    a = sys.argv[1:]
    if not a or not a[0].endswith(".json"): sys.exit(__doc__)
    D = json.load(open(a[0], encoding="utf-8")); loc = D.get("location", os.path.basename(a[0]).split("_")[0]); _, C = load(loc); T = []
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    for k in D["setups"]:
        if only and k not in only: continue
        st = sorted(glob.glob(f"locations/{loc}*_set_{k}.png") + glob.glob(f"locations/{loc}*_set_{k}[0-9].png") + glob.glob(f"locations/{loc}*_set_{k}.jpg"), key=os.path.getmtime); b = boxes(D, k, C)
        if not st or not b: continue
        im = draw(Image.open(st[-1]).convert("RGB").resize((300, 533)), b); ImageDraw.Draw(im).text((5, 5), f"{k}  {os.path.basename(st[-1])}", fill=(255, 255, 0)); T.append(im)
    if not T: sys.exit(f"{loc}: no setup with a still and a framed person")
    n = min(7, len(T)); S = Image.new("RGB", (300 * n, 533 * math.ceil(len(T) / n)), (16, 20, 28))
    for i, im in enumerate(T): S.paste(im, (300 * (i % n), 533 * (i // n)))
    os.makedirs("tmp", exist_ok=True); S.save(f"tmp/{loc}_heads.jpg", quality=88); print(f"tmp/{loc}_heads.jpg: {len(T)} setups with their planned heads. LOOK: no light, bow, branch or roof right above or around an outline (L588)")
    print("\n".join(edges(D, C, only)) or "sides: every single has room on both sides")
