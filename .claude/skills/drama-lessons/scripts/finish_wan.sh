#!/bin/bash
# Finish one HappyWan clip the way the editor decided (rule R45; lessons on the HappyWan voice, TV subtitles and sound order):
#   1. the clip's own voice, cleaned with ElevenLabs voice isolation (voice_iso.py): nothing between the words;
#   2. the team's finish_clip.sh on that voice alone (TV dialogue treatment, trim, 4:5 check, speech check);
#   3. headroom on the shots listed in tmp/<clip_id>_headroom.json, if that file exists ([[first_frame, end_frame, px], ...]);
#   4. TV-style subtitles retimed to the spoken words, inside 1:1 (subs_tv.py); voice, subtitle, 1:1 and speech checks;
#   5. ambience is NEVER mixed in before the treatment (its compressor pumps it up into a hiss): clips/<clip_id>.mp4
#      stays voice only for the edit, and with an ambience file a review copy out/<clip_id>_review.mp4 is made with the
#      ambience laid clean under the finished sound, <under> dB below the voice.
# usage (from the ad folder):
#   finish_wan.sh <clip_id> <raw.mp4> <first_line> <last_line> <tail_s> [<ambience.mp3> [under_dB, default 22]] [-- --mute a-b ...]
# A clip without speech (first_line 0): the picture with the ambience alone (or silence) as clips/<clip_id>.mp4.
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$S/../../drama-ad/scripts"
c=$1; raw=$2; a=$3; b=$4; tail=$5; shift 5
amb=""; under=22; iso_args=()
while [ $# -gt 0 ]; do
  if [ "$1" = "--" ]; then shift; iso_args=("$@"); break; fi
  if [ -z "$amb" ]; then amb=$1; else under=$1; fi; shift
done
mkdir -p tmp clips logs out
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw")
F='W0000\|I0000\|INFO\|WARNING\|Warning\|HF Hub\|Exception ignored\|Traceback\|File "\|TypeError\|AttributeError\|^ *\^'
if [ "$a" = "0" ]; then
  if [ -n "$amb" ]; then
    ffmpeg -nostdin -v error -y -i "$raw" -stream_loop -1 -i "$amb" -filter_complex "[1:a]atrim=0:$D,loudnorm=I=-30:TP=-3:LRA=7,afade=t=in:d=0.3[a]" -map 0:v -map "[a]" -c:v libx264 -crf 17 -c:a aac -b:a 256k -t "$D" "clips/$c.mp4"
  else
    ffmpeg -nostdin -v error -y -i "$raw" -f lavfi -i "anoisesrc=color=white:amplitude=0.00003:sample_rate=48000" -map 0:v -map 1:a -c:v libx264 -crf 17 -c:a aac -b:a 128k -t "$D" "clips/$c.mp4"
  fi
  echo "clips/$c.mp4: $D s, silent clip (ambience: ${amb:-none})"
  python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
  exit 0
fi
python3 "$S/voice_iso.py" "$c" "$raw" "${iso_args[@]}" < /dev/null
bash "$T/finish_clip.sh" "$c" "raw/${c}_clean.mp4" "scenes/$c.mp3" "$a" "$b" "$tail" < /dev/null 2>&1 | grep -E "clips/$c.mp4|SPEECH" || true
if [ -f "tmp/${c}_headroom.json" ]; then python3 "$S/headroom_spans.py" "$c" < /dev/null; fi
python3 "$S/subs_tv.py" "$c" --fresh < /dev/null 2>&1 | grep -v "$F"
echo "== subtitles in 1:1";  python3 "$S/subs_11_check.py" "$c" "tmp/${c}_tv.ass" < /dev/null 2>&1 | tail -3
echo "== voice";             python3 "$S/voice_check.py" "$c" < /dev/null 2>&1 | grep -v "$F" | tail -6
echo "== faces in 1:1";      python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
echo "== speech";            python3 "$T/qa_gate.py" "clips/$c.mp4" "scenes/$c.mp3" "$a" "$b" < /dev/null 2>&1 | grep -E "SPEECH|ERROR|BLUR|heard" || true
if [ -n "$amb" ]; then
  L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "clips/$c.mp4")
  V=$(ffmpeg -nostdin -i "clips/$c.mp4" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
  ffmpeg -nostdin -v error -y -i "clips/$c.mp4" -stream_loop -1 -i "$amb" -filter_complex "[1:a]atrim=0:$L,loudnorm=I=$(python3 -c "print(round($V-$under,1))"):TP=-3:LRA=7[r];[0:a][r]amix=inputs=2:normalize=0:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k "out/${c}_review.mp4"
  echo "out/${c}_review.mp4: review copy with the ambience $under dB under the voice (the edit adds it; clips/$c.mp4 stays voice only)"
fi
