#!/usr/bin/env bash
set -euo pipefail
W=$(cd "$(dirname "$0")" && pwd)
cd "$W"
mkdir -p "$W/home" "$W/tmp" "$W/results"
clean() {
 env -i PATH="$W/venv/bin:/usr/local/bin:/usr/bin:/bin" HOME="$W/home" \
 XDG_CONFIG_HOME="$W/home/.config" XDG_CACHE_HOME="$W/home/.cache" XDG_DATA_HOME="$W/home/.local/share" \
 TMPDIR="$W/tmp" LANG=C.UTF-8 HF_HOME="$W/home/hf" HF_HUB_DISABLE_TELEMETRY=1 \
 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 DO_NOT_TRACK=1 TOKENIZERS_PARALLELISM=false \
 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 CUDA_VISIBLE_DEVICES= "$@"
}
sha256sum -c frozen.sha256
clean git clone -q https://github.com/NandhaKishorM/laya "$W/repo"
clean git -C "$W/repo" checkout -q e61e9238bb45e4b75543104b429bff61e9ef8170
clean /usr/bin/python3 -m venv "$W/venv"
clean "$W/venv/bin/python" -m pip install -q --upgrade pip
clean "$W/venv/bin/python" -m pip install -q torch --index-url https://download.pytorch.org/whl/cpu
clean "$W/venv/bin/python" -m pip install -q torch transformers safetensors huggingface_hub numpy
clean "$W/venv/bin/python" -m pip install -q --no-deps "$W/repo"
clean "$W/venv/bin/python" - <<'PY'
from huggingface_hub import snapshot_download
from pathlib import Path
w=Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
snapshot_download("convaiinnovations/laya",revision="ed6524f5ce8961e6b8dbd25004fa9b8ac8e80ec5",
 local_dir=str(w/"model"),token=False,
 allow_patterns=["config.json","encoder/*","model.safetensors","rl_agent_config.json","tokenizer/*"])
PY
clean env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 "$W/venv/bin/python" "$W/run_laya.py"
