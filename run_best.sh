#!/usr/bin/env bash
# Một lệnh tạo lại hệ thống tốt nhất cho cả ba task:
#   bash run_best.sh [DỮ_LIỆU] [TÊN] [TÍN_HIỆU]
# Bước nào đã có file đầu ra thì bỏ qua, nên có thể chạy harness ở máy có Docker rồi chép work/ sang máy GPU và gọi lại đúng lệnh này.
#   1. harness  : Docker (code sinh viên chỉ chạy trong container cách ly). Đề mới: chạy run_private.sh trước rồi truyền TÍN_HIỆU.
#   2. model 27B: GPU >= 80 GB, vllm==0.35.0   3. model 284B: GPU >= 288 GB   4. ghép + kiểm định dạng: CPU
# Không có GPU: phần thiếu giữ nguyên luật và có cảnh báo; đặt STRICT=1 để dừng thay vì cảnh báo.
set -euo pipefail; cd "$(dirname "$0")"; export PYTHONUTF8=1
D=${1:-data/public_test_release}; N=${2:-public}; T=data/sample_dataset; PY=${PY:-$(command -v python3 >/dev/null && python3 -c '' 2>/dev/null && echo python3 || echo python)}
M=work/best_$N; mkdir -p "$M" out; TR=work/signals_train.json; SIG=${3:-work/signals_test.json}
if [ "$N" != public ] && [ $# -lt 3 ]; then echo "Bộ dữ liệu mới cần TÍN_HIỆU: chạy run_private.sh trước, rồi truyền work/v2/${N}_signals.json"; exit 1; fi
harness(){ bash run_docker.sh python3 src/harness.py "$1" data/public_test_release/data_files "work/v2/$(basename "$2")"; cp "work/v2/$(basename "$2")" "$2"; }
[ -s "$TR" ] || harness "$T" "$TR"
[ -s "$SIG" ] || harness "$D" "$SIG"
grep -q compile_log1 "$SIG" || { cp "$SIG" "work/v2/_sig.json"; bash run_docker.sh python3 src/add_log.py "$D" work/v2/_sig.json; cp work/v2/_sig.json "$SIG"; }   # tín hiệu cũ chưa có dòng log g++
gpu(){ command -v nvidia-smi >/dev/null && $PY -c 'import vllm' 2>/dev/null; }
if gpu; then
  [ -s "$M/t2_27b.json" ] || $PY src/vllm_run.py --root "$D" --sig "$SIG" --only_t2 --n2 5 --out "$M/t2_27b.json"
  [ -s "$M/fb_27b.json" ] || $PY src/vllm_run.py --root "$D" --sig "$SIG" --only_feedback --n3 3 --out "$M/fb_27b.json"
  [ -s "$M/fb2_27b.json" ] || $PY src/vllm_run.py --root "$D" --sig "$SIG" --only_feedback --them --n3 3 --out "$M/fb2_27b.json"
  [ -s "$M/nhan.json" ] || $PY src/vllm_v10.py --root "$D" --sig "$SIG" --only nhan --n 2 --out "$M"
  [ -s "$M/t1_motcau.json" ] && [ -s "$M/t2_motcau.json" ] || $PY src/vllm_big.py --root "$D" --sig "$SIG" --only t2_motcau t1_motcau --out "$M"
fi
if [ "${STRICT:-0}" = 1 ]; then for f in t2_27b fb_27b fb2_27b nhan t1_motcau t2_motcau; do [ -s "$M/$f.json" ] || { echo "Thiếu $M/$f.json"; exit 1; }; done; fi
$PY src/build_best.py "$D" "$SIG" "out/best_$N" --grades "$M/t1_motcau.json" --votes "$M/t2_27b.json" "$M/t2_motcau.json" --feedback "$M/fb_27b.json" --feedback2 "$M/fb2_27b.json" --feedback3 "$M/nhan.json"
$PY src/validate.py "$D" "out/best_$N"
