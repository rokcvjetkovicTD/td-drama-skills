#!/bin/bash
# One-time setup of a machine or cloud environment: ffmpeg and the Python packages. Needs no keys.
# claude.ai/code: the environment's setup script runs from the folder above the repos, so add (before its "exit"):
#   [ -f td-drama-skills/scripts/setup.sh ] && bash td-drama-skills/scripts/setup.sh || true
# The keys are checked per ad by drama-ad's scripts/setup_check.sh (stage 0), not here.
set -u
cd "$(dirname "$0")/.."
if ! command -v ffmpeg >/dev/null; then
  (command -v apt-get >/dev/null && { sudo -n apt-get update -qq && sudo -n apt-get install -y -qq ffmpeg || apt-get install -y -qq ffmpeg; }) \
    || (command -v brew >/dev/null && brew install ffmpeg) || echo "FAIL: install ffmpeg (with libass)"
fi
req=.claude/skills/drama-ad/requirements.txt
pip=(python3 -m pip install -q)
python3 -c "import sys; sys.exit(sys.prefix == sys.base_prefix)" || pip+=(--break-system-packages)
# num2words needs docopt, which does not build with Debian's setuptools (install_layout error) and then stops the
# whole install. So: everything else from requirements.txt, then docopt-ng (same `docopt` module, a ready wheel) and
# num2words without its dependencies.
grep -vE '^[[:space:]]*(#|$)|^num2words' "$req" | "${pip[@]}" -r /dev/stdin 2>&1 | tail -2
python3 -c "import docopt" 2>/dev/null || "${pip[@]}" docopt-ng 2>&1 | tail -2
python3 -c "import num2words" 2>/dev/null || "${pip[@]}" --no-deps num2words 2>&1 | tail -2
# librosa: drama-lessons' take_pitch.py and voice_continuity.py (pitch per speaker across takes) need it.
python3 -c "import librosa" 2>/dev/null || "${pip[@]}" librosa 2>&1 | tail -2
# nara_wpe: drama-lessons' close_mic.py (dereverb for the close-microphone voice treatment).
python3 -c "import nara_wpe" 2>/dev/null || "${pip[@]}" nara_wpe 2>&1 | tail -2
# praat-parselmouth: drama-lessons' speech_natural.py (shimmer and HNR of each line against its take).
python3 -c "import parselmouth" 2>/dev/null || "${pip[@]}" praat-parselmouth 2>&1 | tail -2
# transformers, safetensors, onnxruntime: drama-lessons' voice_restore.py and voice_score.py, the voice chain of every ad (R45,
# 2026-12-28), and their two models (1.4 GB from huggingface.co into ~/.cache/td_voice, once per environment). A download that
# fails or takes too long stops nothing: each script fetches what is missing on its first run.
python3 -c "import transformers, safetensors, onnxruntime" 2>/dev/null || "${pip[@]}" transformers safetensors onnxruntime 2>&1 | tail -2
for m in voice_restore voice_score; do
  timeout 150 python3 ".claude/skills/drama-lessons/scripts/$m.py" --fetch >/dev/null 2>&1 || echo "note: the model of $m.py is fetched on its first run"
done
# Blender for drama-lessons' blender_set.py, and libEGL for mediapipe (finish_clip.sh's face check). A Mac uses /Applications/Blender.app. A Linux cloud session has no display:
# install Blender with a virtual display and put a wrapper named `blender` first on PATH (blender_set.py finds it).
if [ "$(uname)" = Linux ] && { ! grep -qs xvfb-run /usr/local/bin/blender || ! ldconfig -p | grep -q libEGL.so.1 || ! fc-list | grep -q 'Montserrat Black'; }; then
  (apt-get install -y -qq blender xvfb libegl1 libgles2 libgl1 fonts-montserrat >/dev/null 2>&1 || sudo -n apt-get install -y -qq blender xvfb libegl1 libgles2 libgl1 fonts-montserrat >/dev/null 2>&1) \
    && printf '#!/bin/bash\nexec xvfb-run -a -s "-screen 0 1920x1080x24" /usr/bin/blender "$@"\n' > /usr/local/bin/blender \
    && chmod +x /usr/local/bin/blender || echo "FAIL: Blender (blender_set.py) not installed"
fi
python3 -c "import numpy, scipy, faster_whisper, cv2, num2words" && echo "setup OK" || echo "setup: some packages missing (see above)"
