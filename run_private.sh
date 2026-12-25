#!/usr/bin/env bash
# Một lệnh cho bộ dữ liệu có đề mới (cần Docker): bash run_private.sh data/<bộ dữ liệu> <tên đầu ra>
# Có thể thêm refs/<mã đề>.cpp (lời giải viết từ đề) trước khi chạy để đáp án chắc hơn số đông của lớp.
set -euo pipefail; cd "$(dirname "$0")"; D=${1:?thư mục dữ liệu}; N=${2:-private}
bash run_docker.sh python3 src/generic.py "$D" "work/v2/${N}_single.json"
MEM=4g CPUS=8 bash run_docker.sh python3 src/generic_multi.py "$D" "work/v2/${N}_multi.json"
python -X utf8 -c "import json,sys; json.dump(sum((json.load(open(p,encoding='utf-8')) for p in sys.argv[2:]),[]),open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)" "work/v2/${N}_signals.json" "work/v2/${N}_single.json" "work/v2/${N}_multi.json"
python -X utf8 src/predict.py "$D" "work/v2/${N}_signals.json" "out/$N"
python -X utf8 src/validate.py "$D" "out/$N"
