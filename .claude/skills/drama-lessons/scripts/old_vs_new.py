#!/usr/bin/env python3
"""Old vs new comparison of a fixed clip, for the editor (asked for on C20_NEIGHBOUR_EN S20, 2026-12-22).

    python3 old_vs_new.py <old.mp4> <new.mp4> <out_prefix> [--labels OLD NEW]

Writes two files:
  <out_prefix>_old_vs_new.mp4       the old one, 0.6 s of black, the new one; each with its own sound and its label
  <out_prefix>_old_vs_new_side.mp4  side by side (old left, new right), the shorter one held on its last frame until
                                    the longer one ends; the sound is the new one's (labelled "(sound)")
Both inputs are review copies of the same frame size (9:16 480x854 here), with sound. Keep the old review copy before
re-finishing a clip: finish_wan.sh overwrites clips/<id>.mp4 and out/<id>_review.mp4.
"""
import subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 3:
    sys.exit(__doc__)
old, new, prefix = args[:3]
lo, ln = ("OLD", "NEW")
if "--labels" in sys.argv:
    i = sys.argv.index("--labels"); lo, ln = sys.argv[i + 1], sys.argv[i + 2]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def probe(p, entry):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entry, "-of", "csv=p=0", p],
                          capture_output=True, text=True).stdout.strip().strip(",")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def label(t):
    t = t.replace(":", "\\:").replace("'", "")
    return f"drawtext=fontfile={FONT}:text='{t}':x=16:y=16:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8"


w, h = (int(x) for x in probe(new, "stream=width,height").split(","))
do, dn = dur(old), dur(new)
enc = ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k"]
st = "aresample=48000,aformat=channel_layouts=stereo"
fc = (f"[0:v]scale={w}:{h},{label(lo)},setsar=1,fps=24[a];[1:v]{label(ln)},setsar=1,fps=24[b];"
      f"color=c=black:s={w}x{h}:r=24:d=0.6,setsar=1[k];anullsrc=r=48000:cl=stereo,atrim=0:0.6[ks];"
      f"[0:a]{st}[aa];[1:a]{st}[ba];[a][aa][k][ks][b][ba]concat=n=3:v=1:a=1[v][au]")
seq = f"{prefix}_old_vs_new.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", old, "-i", new, "-filter_complex", fc, "-map", "[v]", "-map", "[au]", *enc, seq], check=True)
L = max(do, dn)
fc = (f"[0:v]scale={w}:{h},{label(lo)},tpad=stop_mode=clone:stop_duration={L - do + 0.1:.2f},setsar=1[a];"
      f"[1:v]{label(ln + ' (sound)')},tpad=stop_mode=clone:stop_duration={L - dn + 0.1:.2f},setsar=1[b];"
      f"[a][b]hstack=inputs=2,trim=duration={L:.3f}[v];[1:a]{st},apad=whole_dur={L:.3f}[au]")
side = f"{prefix}_old_vs_new_side.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", old, "-i", new, "-filter_complex", fc, "-map", "[v]", "-map", "[au]", *enc, side], check=True)
print(f"{seq}: {dur(seq):.2f} s ({lo} {do:.2f} s, then {ln} {dn:.2f} s)")
print(f"{side}: {dur(side):.2f} s, side by side, {ln}'s sound")
