#!/bin/bash
# Finish one HappyWan clip the way the editor decided on 2026-12-15 (L322, L323, L329):
#   the clip's own voice (demucs voice stem), never the sound HappyWan adds around it; our own room tone under it;
#   the team's finish_clip.sh (TV sound treatment, trim, 4:5 check, speech check); TV-style subtitles retimed to the
#   spoken words and kept inside 1:1 (subs_tv.py); then voice, subtitle, 1:1 crop and speech checks.
# usage (from the ad folder):
#   finish_wan.sh <clip_id> <raw.mp4> <first_line> <last_line> <tail_s> <room_tone.mp3> [room_gain_dB, default 27]
# A clip without speech (first_line 0): only the room tone replaces the sound; no subtitles, no speech check.
# Reads scenes/<clip_id>.mp3 as the reference audio. Leaves raw/<clip_id>_clean.mp4, clips/<clip_id>.mp4, tmp/<clip_id>_tv.ass.
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$S/../../drama-ad/scripts"
c=$1; raw=$2; a=$3; b=$4; tail=$5; room=$6; gain=${7:-27}
mkdir -p tmp/stems clips logs
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw")
F='W0000\|I0000\|INFO\|WARNING\|Warning\|HF Hub\|Exception ignored\|Traceback\|File "\|TypeError\|AttributeError\|^ *\^'
if [ "$a" = "0" ]; then
  ffmpeg -nostdin -v error -y -i "$raw" -stream_loop -1 -i "$room" -filter_complex "[1:a]volume=${gain}dB,atrim=0:$D[a]" -map 0:v -map "[a]" -c:v libx264 -crf 17 -c:a aac -b:a 192k -t "$D" "clips/$c.mp4"
  echo "clips/$c.mp4: $D s, silent clip with our room tone"
  python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
  exit 0
fi
ffmpeg -nostdin -v error -y -i "$raw" -vn -ac 2 -ar 44100 "tmp/stems/${c}_raw.wav"
python3 -m demucs --two-stems vocals -n htdemucs -o tmp/stems "tmp/stems/${c}_raw.wav" > "logs/demucs_$c.log" 2>&1
voc="tmp/stems/htdemucs/${c}_raw/vocals.wav"; [ -f "tmp/stems/htdemucs/${c}_raw/vocals_fix.wav" ] && voc="tmp/stems/htdemucs/${c}_raw/vocals_fix.wav"
ffmpeg -nostdin -v error -y -i "$raw" -i "$voc" -stream_loop -1 -i "$room" \
  -filter_complex "[2:a]volume=${gain}dB,atrim=0:$D[room];[1:a][room]amix=inputs=2:normalize=0:duration=first[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t "$D" "raw/${c}_clean.mp4"
bash "$T/finish_clip.sh" "$c" "raw/${c}_clean.mp4" "scenes/$c.mp3" "$a" "$b" "$tail" < /dev/null 2>&1 | grep -E "clips/$c.mp4|SPEECH" || true
python3 "$S/subs_tv.py" "$c" --fresh < /dev/null 2>&1 | grep -v "$F"
echo "== subtitles in 1:1";  python3 "$S/subs_11_check.py" "$c" "tmp/${c}_tv.ass" < /dev/null 2>&1 | tail -3
echo "== voice";             python3 "$S/voice_check.py" "$c" < /dev/null 2>&1 | grep -v "$F" | tail -6
echo "== faces in 1:1";      python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
echo "== speech";            python3 "$T/qa_gate.py" "clips/$c.mp4" "scenes/$c.mp3" "$a" "$b" < /dev/null 2>&1 | grep -E "SPEECH|ERROR|BLUR|heard" || true
echo "== sound HappyWan added (non-voice stem, dB per 4 s; ours replaces it)"
python3 - "$c" <<'EOF' 2>/dev/null
import sys, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read(f"tmp/stems/htdemucs/{sys.argv[1]}_raw/no_vocals.wav"); x = x.astype(np.float32) / 32768; x = x.mean(axis=1) if x.ndim > 1 else x
print(" ".join(f"{20*np.log10(np.sqrt(np.mean(x[i:i+4*sr]**2))+1e-9):.0f}" for i in range(0, len(x), 4 * sr)))
EOF
