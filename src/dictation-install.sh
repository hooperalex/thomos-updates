#!/bin/bash
set -euo pipefail
cd /opt/voice
env/bin/pip install 'vosk==0.3.45'
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fsSL --retry 3 https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip -o "$tmp"
python3 -m zipfile -e "$tmp" models/
