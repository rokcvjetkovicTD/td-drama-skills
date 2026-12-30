#!/bin/bash
# Finish one HappyWan clip the way the editor decided (rule R45; lessons on the HappyWan voice, TV subtitles and sound order):
#   1. the clip's own voice, brought back to studio quality from its raw sound (voice_restore.py, free);
#   2. the team's finish_clip.sh on that voice alone (trim, 4:5 check, speech check; its TV dialogue treatment stays only in tmp/);
#   3. headroom on the shots listed in tmp/<clip_id>_headroom.json, if that file exists ([[first_frame, end_frame, px], ...]);
#   4. TV-style subtitles retimed to the spoken words, inside 1:1 (subs_tv.py); voice, subtitle, 1:1 and speech checks;
#   5. ambience is NEVER mixed in before the treatment (its compressor pumps it up into a hiss): clips/<clip_id>.mp4
#      stays voice only for the edit, and with an ambience file a review copy out/<clip_id>_review.mp4 is made with the
#      ambience laid clean under the finished sound, <under> dB below the voice.
# One voice chain per ad (R45), plan.json "voice_chain":
#   "restore"  the default for every ad (editor, 2026-12-28: 'Potrdi glas B'): voice_restore.py from the clip's raw sound, no isolation;
#   "raw"      the sound HappyWan made, voice, room and events together, with one gain (raw_sound.py): no restoration, no bed and no own-sound
#              layer, clips/<clip_id>.mp4 and the review copy carry the same sound. Only where the ear chose it on the pilot's two files
#              (C20_JACKET_EN, 2026-12-30: 'Surova različica iz Wana je zelo dobra, bravo! Nadaljujemo v tej smeri.');
#   "clean"    voice isolation, then clean_voice.py (the model's hiss out, the tone of the studio take): only where the ear chose it
#              for the ad (C20_OMA_DE, L611);
#   "close"    voice isolation, then close_mic.py;   "tv"  voice isolation, then the team's TV dialogue treatment (older ads).
# Only one of them runs. clips/<clip_id>.mp4 carries that voice, tmp/<clip_id>_close.wav is the same voice alone, and the TV version
# stays as tmp/<clip_id>_tvchain.mp4. When the restoration cannot run (no model), the clip falls back to "close" with a WARN at the
# end: finish it again before the editor hears it. The checks below run on the voice that goes out; voice_score.py rates it.
# <tail_s> "full" keeps the whole generated clip, so an end beat after the last word (a hit reaction, a walk away)
# stays (R41); a number cuts that many seconds after the last word. Without an ambience argument the scene's bed comes
# from plan.json "sound" {"<loc>": {"bed": "sfx/<file>", "under": 22}} (<loc> from plan.json "clips", or the location the
# clip sits under in locations[].clips[]): no clip is reviewed as dry voice (R45).
# The run ends with scene_check.py clip: length and end beat, first and last shot, speech naturalness, dead air.
# usage (from the ad folder):
#   finish_wan.sh <clip_id> <raw.mp4> <first_line> <last_line> <tail_s|full> [<ambience.mp3> [under_dB, default 22]] [-- --mute a-b ... --raw a-b ...]
# A clip without speech (first_line 0): the picture with the ambience alone (or silence) as clips/<clip_id>.mp4, at
# 48 kHz and with its sound timestamps rebuilt after loudnorm (asetpts): loudnorm left a 58 ms jump in the time stamps
# at about 3.2 s, and scene_check.py seq then played every later clip 58 ms ahead of its picture (C20_GIFTTAG_EN
# L05a, 2026-12-21); without aresample, loudnorm's 192 kHz also made a 96 kHz AAC.
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$S/../../drama-ad/scripts"
c=$1; raw=$2; a=$3; b=$4; tail=$5; shift 5
amb=""; under=22; iso_args=()
while [ $# -gt 0 ]; do
  if [ "$1" = "--" ]; then shift; iso_args=("$@"); break; fi
  if [ -z "$amb" ]; then amb=$1; else under=$1; fi; shift
done
mkdir -p tmp clips logs out
[ "$tail" = "full" ] && tail=99
chain=$(python3 - <<'PY' 2>/dev/null || echo restore
import glob, json, os
p = json.load(open("plan.json")).get("voice_chain") if os.path.exists("plan.json") else None
# no entry: a new ad starts on "restore"; an ad whose clips went through the isolation before that stays on "tv", the old default
print(p or ("tv" if glob.glob("tmp/iso/*_iso.*") and not glob.glob("tmp/voice_new/*.wav") else "restore"))
PY
)
warn=""
[ "$chain" = "tv" ] && warn="WARN voice $c: this ad is on the older chain \"tv\"; the whole ad on \"restore\": voice_restore.py <clips>, voice_swap.py --lay <clips>, plan.json \"voice_chain\": \"restore\" (free)"
if [ "$chain" = "raw" ]; then
  amb=""      # the clip's own sound holds its room: nothing is laid under it
elif [ -z "$amb" ]; then
  read amb under < <(python3 - "$c" <<'PY' 2>/dev/null
import json, sys
p = json.load(open("plan.json"))
cl = p.get("clips") or [dict(c, loc=c.get("loc") or L.get("id")) for L in p.get("locations", []) for c in L.get("clips", [])]
loc = next((x.get("loc") for x in cl if x.get("id") == sys.argv[1]), "")
s = p.get("sound", {}).get(loc, {}) if loc else {}; s = s if isinstance(s, dict) else {}
print(s.get("bed") or "-", s.get("under", 22))   # "-" keeps the fields apart when there is no bed
PY
)
  under=${under:-22}; [ "$amb" = "-" ] && amb=""
  [ -n "$amb" ] && [ ! -f "$amb" ] && { echo "WARN plan.json sound bed $amb does not exist"; amb=""; }
  [ -z "$amb" ] && echo "WARN no ambience bed for $c (plan.json sound): the review copy would be dry voice (R45)"
fi
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw")
# the once-a-second double step still in the picture (standing step 7): named here, because a session's own wave script can leave
# skip_smooth.py out and nothing else says so (C20_DUBAI_DE, 2026-12-29: two waves finished and cut with it, 3 of 5 clips of the scene had it)
jumps=$(python3 "$S/skip_smooth.py" --check "$raw" < /dev/null 2>/dev/null | grep "^WARN jumps" || true)
# a slow turn that stands still on every 4th frame (C20_NEIGHBOUR_EN S29jF: seen in no still and not by the line above)
turn=$(python3 "$S/even_turn.py" --check "$raw" < /dev/null 2>/dev/null | grep "^WARN turn" || true); [ -z "$turn" ] || jumps="${jumps:+$jumps
}$turn"
[ -z "$jumps" ] || echo "$jumps"
F='W0000\|I0000\|INFO\|WARNING\|Warning\|HF Hub\|Exception ignored\|Traceback\|File "\|TypeError\|AttributeError\|^ *\^'
if [ "$a" = "0" ] && [ "$chain" = "raw" ]; then
  python3 "$S/raw_sound.py" "$c" "$raw" --silent < /dev/null || exit 1
  ffmpeg -nostdin -v error -y -i "raw/${c}_clean.mp4" -c:v libx264 -crf 17 -c:a aac -b:a 256k -ar 48000 "clips/$c.mp4" && cp "clips/$c.mp4" "out/${c}_review.mp4"
  echo "clips/$c.mp4: $D s, silent clip, HappyWan's own sound as made (voice chain raw)"
  python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
  exit 0
fi
if [ "$a" = "0" ]; then
  if [ -n "$amb" ]; then
    # the bed of a silent clip lies where it lies under the voices of the scene, "under" dB under a voice at -16 LUFS (until 2026-12-29 a
    # fixed -30 LUFS: 8 to 18 dB over the bed of the spoken clips beside it, and its speech band read as static under the voice-over)
    ffmpeg -nostdin -v error -y -i "$raw" -stream_loop -1 -i "$amb" -filter_complex "[1:a]atrim=0:$D,highpass=f=80,highpass=f=80,loudnorm=I=$(python3 -c "print(round(max(-16-$under,-69),1))"):TP=-3:LRA=7,asetpts=N/SR/TB,afade=t=in:d=0.3,aresample=48000[a]" -map 0:v -map "[a]" -c:v libx264 -crf 17 -c:a aac -b:a 256k -t "$D" "clips/$c.mp4"
    python3 "$S/air_bed.py" --check "clips/$c.mp4" - "$amb" "$under" < /dev/null 2>&1 | tail -1
  else
    ffmpeg -nostdin -v error -y -i "$raw" -f lavfi -i "anoisesrc=color=white:amplitude=0.00003:sample_rate=48000" -map 0:v -map 1:a -c:v libx264 -crf 17 -c:a aac -b:a 128k -t "$D" "clips/$c.mp4"
  fi
  echo "clips/$c.mp4: $D s, silent clip (ambience: ${amb:-none})"
  # the clip already carries its bed: the same file is its review copy, so scene_check.py seq does not play it as dry
  [ -n "$amb" ] && cp "clips/$c.mp4" "out/${c}_review.mp4"
  # and its own sound under it (L368; a silent clip holds no speech, so its raw sound goes in as it is)
  python3 "$S/own_sound.py" "$c" --raw "$raw" --fresh < /dev/null 2>&1 | grep -E "^WARN|review" | tail -3
  python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
  exit 0
fi
if [ "$chain" = "raw" ]; then python3 "$S/raw_sound.py" "$c" "$raw" < /dev/null || exit 1; fi
if [ "$chain" = "restore" ]; then
  if ! python3 "$S/voice_restore.py" "$c" "$raw" "${iso_args[@]}" --finish < /dev/null; then
    warn="WARN voice $c: the restoration did not run (its message is at the top); this clip has the older chain (isolation, close_mic.py) for now: finish it again before the editor hears it"
    chain=close; echo "$warn"
  fi
fi
[ "$chain" = "restore" ] || [ "$chain" = "raw" ] || python3 "$S/voice_iso.py" "$c" "$raw" "${iso_args[@]}" < /dev/null
bash "$T/finish_clip.sh" "$c" "raw/${c}_clean.mp4" "scenes/$c.mp3" "$a" "$b" "$tail" < /dev/null 2>&1 | grep -E "clips/$c.mp4|SPEECH" || true
if [ -f "tmp/${c}_headroom.json" ]; then python3 "$S/headroom_spans.py" "$c" < /dev/null; fi
python3 "$S/subs_tv.py" "$c" --fresh < /dev/null 2>&1 | grep -v "$F"
if [ "$chain" != "tv" ]; then
  cp "clips/$c.mp4" "tmp/${c}_tvchain.mp4"
  if [ "$chain" = "restore" ]; then
    cp "tmp/voice_new/$c.wav" "tmp/${c}_close.wav"
    # an ad whose editor chose the dialogue polish by ear (plan.json "voice_polish"; C20_OMA_DE 2026-12-30: 'B ostane'): every clip gets it right after its restoration
    if python3 -c "import json,sys; sys.exit(0 if json.load(open('plan.json')).get('voice_polish') else 1)" 2>/dev/null; then
      python3 "$S/voice_polish.py" "$c" < /dev/null 2>&1 | tail -1 | cut -c1-200 && [ -f "tmp/voice_polish/$c.wav" ] && cp "tmp/voice_polish/$c.wav" "tmp/${c}_close.wav"
    fi
  elif [ "$chain" = "raw" ]; then cp "tmp/voice_new/$c.wav" "tmp/${c}_close.wav"
  elif [ "$chain" = "clean" ]; then python3 "$S/clean_voice.py" --wav "$c" < /dev/null 2>&1 | grep -v "$F" | tail -4
  else python3 "$S/close_mic.py" "tmp/iso/${c}_voice.wav" "tmp/${c}_close.wav" < /dev/null 2>&1 | tail -1; fi
  Lc=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "tmp/${c}_tvchain.mp4")
  ffmpeg -nostdin -v error -y -i "tmp/${c}_tvchain.mp4" -i "tmp/${c}_close.wav" -filter_complex "[1:a]atrim=0:$Lc,afade=t=out:st=$(python3 -c "print(round($Lc-0.3,2))"):d=0.3[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -t "$Lc" "clips/$c.mp4" \
    && echo "clips/$c.mp4: voice chain $chain (the TV version is tmp/${c}_tvchain.mp4)"
fi
echo "== subtitles in 1:1";  python3 "$S/subs_11_check.py" "$c" "tmp/${c}_tv.ass" < /dev/null 2>&1 | tail -3
echo "== voice";             python3 "$S/voice_check.py" "$c" < /dev/null 2>&1 | grep -v "$F" | tail -6
echo "== faces in 1:1";      python3 "$T/crop_check.py" "clips/$c.mp4" 1:1 < /dev/null 2>&1 | grep -E "PASS|FAIL|OUTSIDE" || true
echo "== speech";            python3 "$T/qa_gate.py" "clips/$c.mp4" "scenes/$c.mp3" "$a" "$b" < /dev/null 2>&1 | grep -E "SPEECH|ERROR|BLUR|heard" || true
# a word the model said twice: the recognizer writes it once (C20_NEIGHBOUR_EN S32 'belong-belongs', L516)
python3 "$S/said_twice.py" "$raw" < /dev/null 2>/dev/null | grep "^WARN" || true
# the lips on the closed sounds m, b, p (L448): decides on short lines, where lip_offset.py finds no clear match
if [ -f "tmp/words/$c.json" ] && [ -f "tmp/iso/${c}_voice.wav" ]; then
  echo "== lips";              python3 "$S/lip_closures.py" "clips/$c.mp4" "tmp/iso/${c}_voice.wav" "tmp/words/$c.json" --quiet < /dev/null 2>/dev/null | tail -1 || true
fi
if [ -n "$amb" ]; then
  L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "clips/$c.mp4")
  V=$(ffmpeg -nostdin -i "clips/$c.mp4" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
  # the bed is high-passed at 80 Hz (4 poles) before levelling (tools.md, Room tone); loudnorm gates out everything
  # under -70 LUFS, so a bed that quiet after the high-pass stays silent in the review copy (C20 S20: a 'quiet kitchen'
  # at -72 dBFS, 78 % of it a 50 Hz hum, left 53 % dead air)
  Ib=$(ffmpeg -nostdin -i "$amb" -af "highpass=f=80,highpass=f=80,ebur128" -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
  python3 -c "import sys; sys.exit(0 if float('${Ib:--99}') > -60 else 1)" 2>/dev/null \
    || echo "WARN bed $amb: ${Ib:-?} LUFS after the 80 Hz high-pass, too quiet to level (loudnorm gates under -70 LUFS): make a bed with audible room sound, or lay the clip's own background under the voice (tools.md, Room tone)"
  ffmpeg -nostdin -v error -y -i "clips/$c.mp4" -stream_loop -1 -i "$amb" -filter_complex "[1:a]atrim=0:$L,highpass=f=80,highpass=f=80,loudnorm=I=$(python3 -c "print(round($V-$under,1))"):TP=-3:LRA=7[r];[0:a][r]amix=inputs=2:normalize=0:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k "out/${c}_review.mp4"
  echo "out/${c}_review.mp4: review copy with the ambience $under dB under the voice (the edit adds it; clips/$c.mp4 stays voice only)"
  # the bed's speech band against the voice, before the clip's own sound goes in (2026-12-29: a murmur 25 dB under lay 35 dB under the
  # speech at 1 to 4 kHz in every review copy of three scenes, and the editor heard voices 'recorded from far away')
  python3 "$S/air_bed.py" --check "out/${c}_review.mp4" "clips/$c.mp4" "$amb" "$under" < /dev/null 2>&1 | tail -1
fi
# the clip's own sound (steps, chairs, the room) under the voice of the review copy: the isolation keeps only the words
# (L368; editor 2026-12-22: 'kaj si zakril vse ostale glasove prostorov in pustil samo glas?')
# its WARN lines stand above its last line (until 2026-12-29 'tail -1' hid WARN own, the echo of a voice in the own-sound layer)
if [ "$chain" = "raw" ]; then
  cp "clips/$c.mp4" "out/${c}_review.mp4"; echo "out/${c}_review.mp4: the clip as it is, HappyWan's own sound with one gain (voice chain raw: no bed, no own-sound layer)"
else
  python3 "$S/own_sound.py" "$c" --fresh < /dev/null 2>&1 | grep -E "^WARN|review" | tail -3
fi
# how good the voice sounds, before the editor hears it: under 7.0 or worse than the raw one is a WARN (R45)
echo "== voice quality";     python3 "$S/voice_score.py" "$c" --stages guide,raw,finished < /dev/null 2>&1 | grep -v "$F" || true
echo "== scene check";        python3 "$S/scene_check.py" clip "$c" "$raw" "clips/$c.mp4" < /dev/null 2>&1 | grep -v "$F"
[ -z "$jumps" ] || echo "$jumps"
[ -z "$warn" ] || echo "$warn"
