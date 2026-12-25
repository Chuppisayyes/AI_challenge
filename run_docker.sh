#!/usr/bin/env bash
# Chạy lệnh trong container cách ly (không mạng, repo chỉ đọc, chỉ ghi work/v2): bash run_docker.sh python3 src/harness.py ...
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p work/v2; H=$(pwd -W 2>/dev/null || pwd)
MSYS_NO_PATHCONV=1 exec docker run --rm --init --network none --cpus "${CPUS:-6}" --memory "${MEM:-3g}" --pids-limit 512 --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /tmp:exec,size=1500m -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONUTF8=1 -v "$H:/repo:ro" -v "$H/work/v2:/repo/work/v2" -w /repo gcc:14-bookworm "$@"
