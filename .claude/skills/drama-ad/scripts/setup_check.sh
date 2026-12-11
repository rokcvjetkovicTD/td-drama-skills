#!/bin/bash
# Run before the first step of every ad. Installs what is missing, downloads models, checks the keys and the comfy-router skill.
S="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$S")"; ok=1
for c in ffmpeg ffprobe curl python3; do command -v $c >/dev/null && echo "OK   $c" || { echo "FAIL $c missing (install it)"; ok=0; }; done
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " ass " && echo "OK   ffmpeg subtitles (libass)" || { echo "FAIL ffmpeg without libass"; ok=0; }
need=""
for m in numpy scipy faster_whisper demucs torch mediapipe cv2 num2words; do python3 -c "import $m" 2>/dev/null && echo "OK   python $m" || need="$need $m"; done
if [ -n "$need" ]; then
  pk=$(echo $need | sed 's/faster_whisper/faster-whisper/; s/cv2/opencv-python-headless/')
  echo "installing:$pk"; if python3 -c "import sys; sys.exit(sys.prefix == sys.base_prefix)"; then python3 -m pip install -q $pk; else python3 -m pip install --break-system-packages -q $pk; fi 2>&1 | tail -1
  for m in $need; do python3 -c "import $m" 2>/dev/null && echo "OK   python $m (installed)" || { echo "FAIL python $m"; ok=0; }; done
fi
[ -f "$ROOT/assets/fonts/Inter-Medium.otf" ] && echo "OK   subtitle font" || { echo "FAIL assets/fonts/Inter-Medium.otf"; ok=0; }
[ -f "$ROOT/assets/models/face_landmarker.task" ] && echo "OK   face model" || { echo "FAIL assets/models/face_landmarker.task"; ok=0; }
[ -n "$ELEVENLABS_API_KEY" ] && echo "OK   ElevenLabs key set" || { echo "FAIL ELEVENLABS_API_KEY not set (~/.claude/settings.json, env)"; ok=0; }
if [ -n "$ELEVENLABS_API_KEY" ]; then
  c=$(curl -s -o /dev/null -w "%{http_code}" -H "xi-api-key: $ELEVENLABS_API_KEY" https://api.elevenlabs.io/v1/user)
  [ "$c" = "200" ] && echo "OK   ElevenLabs key accepted" || { echo "FAIL ElevenLabs key rejected (HTTP $c)"; ok=0; }
fi
echo "warming speech models (first run downloads about 2 GB)..."
warm=$(python3 - <<'PY' 2>&1 | grep -v "W0000\|I0000\|INFO\|WARNING" | tail -3
import numpy as np, subprocess, tempfile, os
from faster_whisper import WhisperModel
for s in ('small', 'medium'): WhisperModel(s, device='cpu', compute_type='int8'); print('OK   whisper', s)
d = tempfile.mkdtemp(); f = os.path.join(d, 'x.wav')
subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','anoisesrc=d=2','-ar','44100','-ac','2',f])
r = subprocess.run(['python3','-m','demucs','--two-stems=vocals','-n','htdemucs','-o',d,f],capture_output=True)
print('OK   demucs htdemucs' if r.returncode == 0 else 'FAIL demucs: ' + r.stderr.decode()[-200:])
PY
)
echo "$warm"; echo "$warm" | grep -q "OK   whisper medium" || ok=0; echo "$warm" | grep -q "FAIL\|Error\|Traceback" && ok=0
R=""; for d in "$HOME/.claude/skills/comfy-router" "$(dirname "$ROOT")/comfy-router"; do [ -f "$d/scripts/router.py" ] && R="$d" && break; done
if [ -n "$R" ]; then echo "OK   comfy-router skill ($R)"; python3 "$R/scripts/router.py" setup | sed -n '/Comfy key\|comfy.py/p'; python3 "$R/scripts/router.py" setup | grep -q "SETUP PASS" || ok=0
else echo "FAIL comfy-router skill not found (install it next to this skill)"; ok=0; fi
[ $ok = 1 ] && echo "SETUP PASS" || echo "SETUP FAIL: fix the lines marked FAIL before step 1"
