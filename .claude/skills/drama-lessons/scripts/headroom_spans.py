"""Headroom on some shots of a clip's un-subtitled file, before the subtitles are burned (R25: every face inside 1:1).
usage (from the ad folder): headroom_spans.py <clip_id>
Reads tmp/<clip_id>_headroom.json: [[first_frame, end_frame, px], ...] (end exclusive, frames of tmp/<clip_id>_TV.mp4;
end_frame -1 = to the end). Each span goes through headroom.py; the sound is copied unchanged. Keeps the untouched
file as tmp/<clip_id>_TV_orig.mp4, so running it again starts from the original."""
import json, os, shutil, subprocess, sys
c = sys.argv[1]; S = os.path.dirname(os.path.abspath(__file__))
tv, orig = f"tmp/{c}_TV.mp4", f"tmp/{c}_TV_orig.mp4"
spans = sorted(json.load(open(f"tmp/{c}_headroom.json")))
shutil.copy(tv, orig)
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", orig], capture_output=True, text=True).stdout)
cuts, pos = [], 0
for a, b, px in spans:
    b = n if b < 0 else min(b, n)
    if a > pos: cuts.append((pos, a, 0))
    cuts.append((a, b, px)); pos = b
if pos < n: cuts.append((pos, n, 0))
files = []
for i, (a, b, px) in enumerate(cuts):
    f = f"tmp/{c}_hseg_{i}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", orig, "-vf", f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS", "-an", "-c:v", "libx264", "-crf", "12", "-bf", "0", f], check=True)
    if px:
        g = f"tmp/{c}_hseg_{i}h.mp4"
        subprocess.run([sys.executable, os.path.join(S, "headroom.py"), f, g, str(px)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); f = g
    files.append(f)
args = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
for f in files: args += ["-i", f]
args += ["-i", orig, "-filter_complex", "".join(f"[{i}:v]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=0[v]", "-map", "[v]", "-map", f"{len(files)}:a", "-c:v", "libx264", "-crf", "14", "-c:a", "copy", tv]
subprocess.run(args, check=True)
print(f"{tv}: headroom on {len(spans)} span(s): {spans}")
