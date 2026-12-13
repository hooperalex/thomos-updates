#!/bin/bash
set -euo pipefail
cd /opt/voice
env/bin/python -m pip install --no-cache-dir --no-deps --only-binary=:all: opencv-python-headless==4.12.0.88
mkdir -p models
fetch(){
  curl -fsSL --retry 3 "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/$1/$2.onnx" -o "models/$3.download"
  echo "$4  models/$3.download" | sha256sum -c -
  mv "models/$3.download" "models/$3.onnx"
  curl -fsSL --retry 3 "https://raw.githubusercontent.com/opencv/opencv_zoo/main/models/$1/LICENSE" -o "models/$3.LICENSE"
}
fetch face_detection_yunet face_detection_yunet_2023mar yunet 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4
fetch face_recognition_sface face_recognition_sface_2021dec sface 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79
