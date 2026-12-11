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
pip=(python3 -m pip install -q -r "$req")
python3 -c "import sys; sys.exit(sys.prefix == sys.base_prefix)" || pip+=(--break-system-packages)
"${pip[@]}" 2>&1 | tail -2
python3 -c "import numpy, scipy, faster_whisper, cv2, num2words" && echo "setup OK" || echo "setup: some packages missing (see above)"
