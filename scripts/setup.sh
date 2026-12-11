#!/bin/bash
# One-time setup of a machine or cloud environment: Python packages and ffmpeg, then the team's own check.
# claude.ai/code: put "bash scripts/setup.sh" in the environment's setup script.
set -u
cd "$(git rev-parse --show-toplevel 2>/dev/null || dirname "$(dirname "$0")")"
if ! command -v ffmpeg >/dev/null; then
  (command -v apt-get >/dev/null && { sudo -n apt-get update -qq && sudo -n apt-get install -y -qq ffmpeg || apt-get install -y -qq ffmpeg; }) \
    || (command -v brew >/dev/null && brew install ffmpeg) || echo "FAIL: install ffmpeg (with libass)"
fi
req=.claude/skills/drama-ad/requirements.txt
pip=(python3 -m pip install -q -r "$req")
python3 -c "import sys; sys.exit(sys.prefix == sys.base_prefix)" || pip+=(--break-system-packages)
"${pip[@]}" 2>&1 | tail -2
bash .claude/skills/drama-ad/scripts/setup_check.sh
