"""Cut one scene's audio out of a location take, for Seedance's audio reference.
  python3 scene_cut.py takes/<id>.mp3 <first_line> <last_line> <lead_s> <tail_s> scenes/<scene_id>.mp3
Starts up to 0.9 s before the first line (keeps the breath or sigh before it), ends 0.4 s after the last line,
adds <lead_s> silence in front (0.3 to 0.6) and <tail_s> silence after (room for behaviour beats, 1.5 to 6),
pads to whole seconds (Seedance duration). Prints every line's time inside the scene for the storyboard.
Needs takes/<id>.mp3.align.json from take_align.py."""
import json, sys, math, subprocess
from common import lines, duration
take, a, b, lead, tail, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
A = {int(k): v for k, v in json.load(open(take + '.align.json')).items()}; L = lines(); D = duration(take)
prev_end = max([A[n][1] for n in A if n < a and A[n][1] is not None], default=0.0)
nxt = min([A[n][0] for n in A if n > b and A[n][0] is not None], default=D)
if A[a][0] is None or A[b][1] is None: raise SystemExit("first/last line not aligned; check take_align output")
s = max(prev_end + 0.05, A[a][0] - 0.9, 0.0); e = min(nxt - 0.05, A[b][1] + 0.4, D)
total = math.ceil(lead + (e - s) + tail)
if total > 30: raise SystemExit(f"{total} s is over Seedance's 30 s limit: end this clip at an earlier line or shorten the tail")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-to', f'{e:.3f}', '-i', take, '-af',
                f"afade=t=in:d=0.04,afade=t=out:st={max(0, e - s - 0.05):.3f}:d=0.05,adelay={int(lead*1000)}|{int(lead*1000)},apad=whole_dur={total}",
                '-t', str(total), '-c:a', 'libmp3lame', '-b:a', '192k', out], check=True)
print(f"{out}: {total} s (Seedance duration {total})")
for n in range(a, b + 1):
    if A[n][0] is None: print(f"  line {n}: NOT ALIGNED"); continue
    print(f"  {A[n][0] - s + lead:05.2f}-{A[n][1] - s + lead:05.2f}  {L[n]['name']}: {L[n]['text']}")
