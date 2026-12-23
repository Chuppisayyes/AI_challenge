#!/usr/bin/env bash
# Tái lập kết quả harness (CPU, cần g++ >= 12): bash run.sh <public_test_release> <sample_dataset>
set -euo pipefail; cd "$(dirname "$0")"; D=${1:-data/public_test_release}; T=${2:-data/sample_dataset}; mkdir -p work out
python3 src/harness.py "$T" "$D/data_files" work/signals_train.json
python3 src/harness.py "$D" "$D/data_files" work/signals_test.json
python3 src/predict.py "$T" work/signals_train.json out/train; python3 src/evaluate.py "$T" out/train
python3 src/predict.py "$D" work/signals_test.json out/public; python3 src/validate.py "$D" out/public
