#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get -y install --no-install-recommends python3-onnxruntime python3-numpy python3-scipy python3-requests python3-tqdm python3-venv python3-sklearn python3-evdev
cd /opt/voice
python3 -m venv --system-site-packages env
env/bin/pip install --no-deps openwakeword==0.6.0 webrtcvad-wheels==2.0.14
mkdir -p models
for file in embedding_model melspectrogram hey_jarvis_v0.1; do
  curl -fLsS --retry 3 "https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/$file.onnx" -o "models/$file.onnx"
done
apt-get clean
