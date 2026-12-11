#!/bin/bash
# Finish one generated clip after its speech gate has passed (or after word swaps).
# usage: finish_clip.sh <clip_id> <src.mp4: Seedance raw or word-swapped> <reference.mp3: the scene audio sent to Seedance> <first_line> <last_line> <tail_s>
# steps: TV dialogue treatment (approved values) -> subtitles from the script, just under the mouth -> trim to last word + tail
#        -> 4:5 crop check -> final speech check -> contact sheet.  Run from the ad folder (or set DRAMA_PROJECT).
set -e
S="$(cd "$(dirname "$0")" && pwd)"
export DRAMA_PROJECT="${DRAMA_PROJECT:-$(pwd)}"
cd "$DRAMA_PROJECT"; mkdir -p clips logs
n=$1; src=$2; ref=$3; a=$4; b=$5; tail=$6
F='W0000\|I0000\|INFO\|WARNING\|HF Hub\|Exception ignored\|Traceback (most recent call last)\|File "\|TypeError\|^ *\^'
python3 "$S/tvdialog.py" "$src" "tmp/${n}_TV.mp4" -26
python3 "$S/subs.py" "tmp/${n}_TV.mp4" $a $b "tmp/${n}_subs_full.mp4" > "logs/${n}_subs.log" 2>&1 || { cat "logs/${n}_subs.log"; exit 1; }
end=$(grep -E "^ *[0-9.]+- *[0-9.]+" "logs/${n}_subs.log" | sed -E 's/^ *[0-9.]+- *([0-9.]+).*/\1/' | sort -n | tail -1)
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "tmp/${n}_subs_full.mp4")
cut=$(python3 -c "print(round(min($dur, $end - 0.35 + $tail), 2))")
ffmpeg -v error -y -i "tmp/${n}_subs_full.mp4" -t $cut -af "afade=t=out:st=$(python3 -c "print($cut-0.15)"):d=0.15" -c:v libx264 -crf 17 -c:a aac -b:a 192k "clips/${n}.mp4"
echo "clips/${n}.mp4: $cut s (last word ends ~$(python3 -c "print(round($end-0.35,2))") s)"
grep -E "^ *[0-9.]+-" "logs/${n}_subs.log"
echo "== 4:5 crop check"; python3 "$S/crop_check.py" "clips/${n}.mp4" 4:5 2>&1 | grep -v "$F" || true
echo "== final speech check"; python3 "$S/qa_gate.py" "clips/${n}.mp4" "$ref" $a $b 2>&1 | grep -v "$F" || true
mkdir -p tmp/sheet_$n; rm -f tmp/sheet_$n/*.png
for i in $(seq 0 9); do t=$(python3 -c "print(round(0.4+$i*($cut-0.8)/9,1))"); ffmpeg -v error -y -ss $t -i "clips/${n}.mp4" -frames:v 1 -vf "scale=150:-1,drawtext=text='$n $t':fontcolor=yellow:fontsize=13:x=3:y=3" tmp/sheet_$n/$(printf %02d $i).png; done
ffmpeg -v error -y -pattern_type glob -i "tmp/sheet_$n/*.png" -vf tile=10x1 "clips/${n}_sheet.png"
echo "contact sheet: clips/${n}_sheet.png"
