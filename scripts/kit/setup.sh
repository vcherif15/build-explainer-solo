#!/bin/bash
# setup.sh          tools for pictures and sound (a few seconds if they are already there)
# setup.sh --timing word timing model (480 MB)      setup.sh --voice  free narrator + word timing (about 800 MB)
K=$(cd "$(dirname "$0")" && pwd); M=${MODELS:-$K/models}; set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg) || { echo "ffmpeg is missing"; exit 1; }
P="python3 -m pip install -q --break-system-packages"; python3 -c "import playwright,numpy,PIL" 2>/dev/null || $P playwright numpy pillow
python3 - <<'P' || python3 -m playwright install --with-deps chromium
from playwright.sync_api import sync_playwright as s
with s() as p:
    for k in({},{'channel':'chromium'},{'channel':'chrome'}):
        try: p.chromium.launch(**k).close(); break
        except Exception: pass
    else: raise SystemExit(1)
P
if [ -n "$1" ]; then mkdir -p "$M"; python3 -c "import sherpa_onnx,soundfile" 2>/dev/null || $P sherpa-onnx soundfile; R=https://github.com/k2-fsa/sherpa-onnx/releases/download
get(){ ls -d "$M"/$1 >/dev/null 2>&1 || { curl -fsSL --retry 3 -o "$M/x.tar.bz2" "$2" && tar xjf "$M/x.tar.bz2" -C "$M" && rm "$M/x.tar.bz2"; }; }
get '*parakeet*' $R/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2; if [ "$1" = --voice ]; then python3 -c "import kokoro_onnx" 2>/dev/null || $P kokoro-onnx; mkdir -p "$M/kokoro-v1"; for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s "$M/kokoro-v1/$f" ] || { curl -fsSL --retry 3 -o "$M/kokoro-v1/$f.part" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f && mv "$M/kokoro-v1/$f.part" "$M/kokoro-v1/$f"; }; done; fi; fi; echo ready
