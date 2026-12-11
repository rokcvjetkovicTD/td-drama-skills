"""Continuity between clips (standing step 8, reference/process.md section 6): for every pair of consecutive
clips of a location, the last frame of the first next to the first frame of the second, so outfit, hair, props, fill
levels, positions, light direction and screen sides can be compared at a glance.
Run from the ad folder after a batch:
    python3 continuity_pair.py [Lxx ...]
Uses clips/<id>.mp4 when it exists (finished), otherwise the newest raw/<id>_t<k>.mp4. Writes tmp/continuity_<Lxx>.png,
one row per pair (left: end of the earlier clip, right: start of the next), and prints the pairs."""
import glob, json, os, subprocess, sys

plan = json.load(open("plan.json", encoding="utf-8"))
want = set(sys.argv[1:])
os.makedirs("tmp", exist_ok=True)


def clip_file(cid):
    if os.path.exists(f"clips/{cid}.mp4"): return f"clips/{cid}.mp4"
    raws = sorted(glob.glob(f"raw/{cid}_t*.mp4"), key=os.path.getmtime)
    return raws[-1] if raws else None


def frame(f, last, out):
    args = ["-ss", "0.05"]
    if last:      # -sseof gave no frame on clips whose audio runs past the last video frame: seek from the duration
        d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                                  "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip() or 0)
        args = ["-ss", f"{max(0, d - 0.25):.2f}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-i", f, "-frames:v", "1", "-vf", "scale=-2:640", out], check=True)


for loc in plan["locations"]:
    if want and loc["id"] not in want: continue
    ids = [c["id"] for c in loc.get("clips", [])]
    rows = []
    for a, b in zip(ids, ids[1:]):
        fa, fb = clip_file(a), clip_file(b)
        if not fa or not fb: print(f"{loc['id']}: {a} -> {b} skipped (no file yet)"); continue
        pa, pb, row = f"tmp/_cp_{a}_end.png", f"tmp/_cp_{b}_start.png", f"tmp/_cp_{a}_{b}.png"
        frame(fa, True, pa); frame(fb, False, pb)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pa, "-i", pb, "-filter_complex",
                        "[0][1]hstack=2,pad=iw+0:ih+6:0:0:white", "-frames:v", "1", row], check=True)
        rows.append(row); print(f"{loc['id']}: end of {a} ({fa})  |  start of {b} ({fb})")
    if rows:
        out = f"tmp/continuity_{loc['id']}.png"
        ins = sum((["-i", r] for r in rows), [])
        fc = "".join(f"[{i}]" for i in range(len(rows))) + f"vstack={len(rows)}" if len(rows) > 1 else "null"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-frames:v", "1", out], check=True)
        print(f"{loc['id']}: {len(rows)} pair(s) -> {out}  (compare outfit, hair, props, fill level, positions, light, screen sides)")
