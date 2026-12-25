#!/usr/bin/env bash
# Run in an existing CUDA PyTorch environment, after data/signals are available.
set -euo pipefail
cd "$(dirname "$0")"
export HF_HUB_ENABLE_HF_TRANSFER=0
python3 -m pip install -r requirements-gpu.txt
exec python3 -u src/gpu_run.py --hours "${HOURS:-2.5}" --model "${MODEL:-Qwen/Qwen2.5-Coder-7B-Instruct}" "$@"
