#!/usr/bin/env bash
# Chạy trên GPU >= 24GB (RunPod RTX 4090 / A5000), sau run.sh:  bash run_llm.sh <public_test_release> <sample_dataset>
set -euo pipefail; cd "$(dirname "$0")"; D=${1:-data/public_test_release}; T=${2:-data/sample_dataset}; M=${MODEL:-Qwen/Qwen2.5-Coder-7B-Instruct}
pip install -q -U torch transformers peft accelerate bitsandbytes numpy
C="--model $M --train_root $T --train_sig work/signals_train.json"
# A. Prompting: đánh giá leave-one-out trên 32 mẫu, rồi suy luận
python3 src/llm.py prompt $C --root "$T" --sig work/signals_train.json --out work/llm_prompt_train.json
python3 src/llm.py prompt $C --root "$D" --sig work/signals_test.json --out work/llm_prompt_test.json
# B. QLoRA: 4-fold CV, rồi train trên toàn bộ 32 mẫu
for f in 0 1 2 3; do python3 src/llm.py train $C --folds 4 --fold $f --out work/ad$f; python3 src/llm.py infer $C --root "$T" --sig work/signals_train.json --adapter work/ad$f --folds 4 --fold $f --out work/llm_ft_train_$f.json; done
python3 -c "import json;json.dump(sum([json.load(open(f'work/llm_ft_train_{f}.json')) for f in range(4)],[]),open('work/llm_ft_train.json','w'),ensure_ascii=False)"
python3 src/llm.py train $C --out work/ad_full
python3 src/llm.py infer $C --root "$D" --sig work/signals_test.json --adapter work/ad_full --out work/llm_ft_test.json
for m in prompt ft; do for tau in 0.4 0.6; do echo "== $m tau=$tau"; python3 src/fuse.py "$T" work/signals_train.json work/llm_${m}_train.json out/train_${m}_$tau --tau $tau; python3 src/evaluate.py "$T" out/train_${m}_$tau; python3 src/fuse.py "$D" work/signals_test.json work/llm_${m}_test.json out/public_${m}_$tau --tau $tau; python3 src/validate.py "$D" out/public_${m}_$tau; done; done
