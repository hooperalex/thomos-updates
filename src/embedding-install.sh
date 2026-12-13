#!/bin/bash
# Install a pinned, local CPU MiniLM encoder into the existing kiosk environment.
set -euo pipefail
root=/opt/voice/models/minilm
python=/opt/voice/env/bin/python
install -d -m755 "$root"
rev=1110a243fdf4706b3f48f1d95db1a4f5529b4d41
base="https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/$rev"
case "$(uname -m)" in
  aarch64|arm64) weight=onnx/model_qint8_arm64.onnx; hash=4278337fd0ff3c68bfb6291042cad8ab363e1d9fbc43dcb499fe91c871902474 ;;
  x86_64|amd64) weight=onnx/model_quint8_avx2.onnx; hash=b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21 ;;
  *) echo "Unsupported MiniLM CPU architecture." >&2; exit 1 ;;
esac
stage=$(mktemp -d "$root/installer.XXXXXX")
trap 'find "$stage" -type f -delete; rmdir "$stage"' EXIT
fetch_asset(){
  local remote=$1 file=$2 digest=$3
  if [ -s "$root/$file" ] && echo "$digest  $root/$file" | sha256sum --check --status; then return; fi
  curl -fsSL --retry 3 --max-time 180 "$base/$remote" -o "$stage/$file"
  echo "$digest  $stage/$file" | sha256sum --check
  chmod 644 "$stage/$file"
  mv "$stage/$file" "$root/$file"
}
fetch_asset tokenizer.json tokenizer.json be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037
fetch_asset "$weight" model.onnx "$hash"
# Local files only. No transformer hub client or network inference.
"$python" -m pip install --disable-pip-version-check --only-binary=:all: --no-deps tokenizers==0.21.4
"$python" - 2> >(grep -v -E "^Schema error: Trying to register schema|^$" >&2) <<'PY'
import onnxruntime as ort
from tokenizers import Tokenizer
path = "/opt/voice/models/minilm/"
tok=Tokenizer.from_file(path+"tokenizer.json")
opts=ort.SessionOptions()
opts.intra_op_num_threads=opts.inter_op_num_threads=1
model=ort.InferenceSession(path+"model.onnx",sess_options=opts,providers=["CPUExecutionProvider"])
assert tok.encode("This is a local model test.").ids
assert model.get_outputs()[0].shape[-1] == 384
print("Ready for local transcript indexing.")
PY
