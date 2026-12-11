"""Music as the last layer (standing step 9, reference/process.md section 7). The ad is cut and mixed without
music; then one commercially licensed track goes under the whole ad: normalised, set to a quiet bed, shaped by cues,
ducked under the ad's own sound (the voices) by a sidechain, faded out at the end, and the result is set to the
team's -16 LUFS with a true peak at or below -1 dBTP. The picture is copied unchanged.
    python3 music_mix.py <video.mp4> <music.mp3|wav> <out.mp4> [cues.json] [--bed -16]
--bed: the music level in dB under the dialogue level (the music is first normalised to -16 LUFS, like the ad).
cues.json (optional): [{"start": 0.0, "end": 2.5, "db": 6}, {"start": 2.5, "end": 18.0, "db": -4}, ...]
  extra gain in dB on top of the bed for each stretch (a lift under the hook or the CTA, lower under dense dialogue).
Music shorter than the video is looped; it always ends with a 1.5 s fade out at the video's end."""
import json, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
bed = float(sys.argv[sys.argv.index("--bed") + 1]) if "--bed" in sys.argv else -16.0
if "--bed" in sys.argv: args.remove(sys.argv[sys.argv.index("--bed") + 1])
video, music, out = args[0], args[1], args[2]
cues = json.load(open(args[3])) if len(args) > 3 else []
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True, check=True).stdout.strip())
expr = "1"
for c in reversed(cues):
    expr = f"if(between(t,{c['start']},{c['end']}),{10 ** (c['db'] / 20):.4f},{expr})"
fade_st = max(0.0, dur - 1.5)
fc = (f"[1:a]aresample=48000,loudnorm=I=-16:TP=-2,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,volume={bed}dB,"
      f"volume='{expr}':eval=frame,afade=t=out:st={fade_st:.3f}:d=1.5[m];"
      f"[0:a]aresample=48000,asplit=2[orig][key];"
      f"[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=400[duck];"
      f"[orig][duck]amix=inputs=2:duration=first:dropout_transition=0:weights=1 1,volume=2,"
      f"loudnorm=I=-16:TP=-1:LRA=11,aresample=48000[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", out], check=True)
m = subprocess.run(["ffmpeg", "-v", "info", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summary = m[m.rfind("Summary:"):] if "Summary:" in m else ""
I = next((l.split()[1] for l in summary.splitlines() if l.strip().startswith("I:")), "?")
TP = next((l.split()[1] for l in summary.splitlines() if l.strip().startswith("Peak:")), "?")
print(f"{out}: music bed {bed:g} dB, {len(cues)} cue(s), loudness {I} LUFS, true peak {TP} dBTP (target -16 LUFS, <= -1 dBTP)")
