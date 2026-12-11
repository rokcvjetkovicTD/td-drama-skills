"""Location references for every camera setup, cut from one 16:9 master still (standing step 4,
reference/process.md section 3, the fallback without a Blender set). Every view of the room comes from the same picture, so the room stays the same.
Run from the ad folder:
    python3 ref_crops.py blocking/<Lxx>_setups.json locations/<Lxx>_master.png
Per setup in the setups file, optional "crop": {"x": 0.30, "y": 0.55, "h": 1.0}: the crop centre as fractions of the
master's width and height, and the crop height as a fraction of the master height (1.0 = full height, 0.5 = a closer
view). Defaults by size: WS and MWS h 1.0, MS h 0.75, MCU and CU h 0.55, centred. INSERT setups get no crop (make the
insert reference as its own image).
Writes locations/<Lxx>_<setup>.png (9:16) and locations/<Lxx>_crops.png (all crops side by side to check), and warns
when a crop is under 900 px tall (below the 480p video's own height: too soft: make that view as a Seedream edit of the crop instead)."""
import json, os, subprocess, sys

setups_file, master = sys.argv[1], sys.argv[2]
D = json.load(open(setups_file, encoding="utf-8")); loc = D.get("location", "Lxx")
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
