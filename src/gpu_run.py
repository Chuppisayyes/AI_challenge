"""Run prompting + grouped QLoRA CV, then generate validated candidates.

Uses cached harness signals; does not execute student C++ on the training pod.
All outputs live below work/gpu and out/gpu. Submissions are a separate step.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='Qwen/Qwen2.5-Coder-7B-Instruct')
    parser.add_argument('--revision')
    parser.add_argument('--hours', type=float, default=2.5)
    parser.add_argument('--epochs', type=int, default=2)
    parser.add_argument('--folds', type=int, default=2)
    parser.add_argument('--reuse_prompt_validation', action='store_true', help='Use an already completed 32-sample prompting validation; do not rerun public prompting')
    args = parser.parse_args()
    os.chdir(pathlib.Path(__file__).resolve().parent.parent)
    os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'
    work = pathlib.Path('work/gpu'); work.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + args.hours * 3600
    common = ['--model', args.model, '--train_root', 'data/sample_dataset', '--train_sig', 'work/signals_train.json', '--max_input', '8192', '--with_grading', '--n', '1']
    if args.revision:
        common += ['--revision', args.revision]
    status = {'model': args.model, 'revision': args.revision, 'started_at': time.time(), 'stages': [], 'finished': False}

    def run(name, command):
        remaining = deadline - time.monotonic()
        if remaining < 120:
            raise TimeoutError('Budget time exhausted before stage ' + name)
        print('STAGE', name, flush=True)
        start = time.time()
        with (work / (name + '.log')).open('w', encoding='utf-8') as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=remaining, env={**os.environ, 'PYTHONUTF8': '1'})
        status['stages'].append({'name': name, 'seconds': time.time() - start, 'exit_code': result.returncode})
        (work / 'status.json').write_text(json.dumps(status, indent=2), encoding='utf-8')
        if result.returncode:
            raise RuntimeError(f'{name} failed; see {work / (name + ".log")}')

    def llm(name, mode, extra):
        run(name, [sys.executable, '-u', 'src/llm.py', mode, *common, *extra])

    # Resolve once so all stages use the same base-model revision.
    if not args.revision:
        from huggingface_hub import model_info
        args.revision = model_info(args.model).sha
        common += ['--revision', args.revision]
        status['revision'] = args.revision
    prompt_splits = [] if args.reuse_prompt_validation else [('train', 'sample_dataset')]
    if args.reuse_prompt_validation:
        rows = json.loads((work / 'prompt_train.json').read_text(encoding='utf-8'))
        expected = {s['sample_id'] for s in json.loads(pathlib.Path('data/sample_dataset/task1_grading.json').read_text(encoding='utf-8'))['samples']}
        if len(rows) != len(expected) or {r['sample_id'] for r in rows} != expected:
            raise ValueError('Prompt validation is incomplete')
        saved = json.loads((work / 'prompt_train.json.meta.json').read_text(encoding='utf-8'))
        if saved['resolved_revision'] != args.revision:
            raise ValueError('Prompt validation uses a different model revision')
    for split, root in prompt_splits:
        llm('prompt_' + split, 'prompt', ['--root', 'data/' + root, '--sig', f'work/signals_{split}.json', '--out', f'work/gpu/prompt_{split}.json', '--k', '3', '--resume'])
    for fold in range(args.folds):
        adapter = f'work/gpu/adapter_{fold}'
        llm('train_' + str(fold), 'train', ['--folds', str(args.folds), '--fold', str(fold), '--epochs', str(args.epochs), '--out', adapter])
        llm('cv_' + str(fold), 'infer', ['--root', 'data/sample_dataset', '--sig', 'work/signals_train.json', '--adapter', adapter, '--folds', str(args.folds), '--fold', str(fold), '--out', f'work/gpu/cv_{fold}.json', '--resume'])
    cv = [row for fold in range(args.folds) for row in json.loads((work / f'cv_{fold}.json').read_text(encoding='utf-8'))]
    (work / 'ft_train.json').write_text(json.dumps(cv, ensure_ascii=False), encoding='utf-8')
    llm('train_full', 'train', ['--epochs', str(args.epochs), '--out', 'work/gpu/adapter_full'])
    llm('ft_test', 'infer', ['--root', 'data/public_test_release', '--sig', 'work/signals_test.json', '--adapter', 'work/gpu/adapter_full', '--out', 'work/gpu/ft_test_selective.json', '--only_uncertain', '--resume'])
    for method in ('prompt', 'ft'):
        for grading in ('baseline', 'llm', 'blend'):
            splits = [('train', 'sample_dataset')] if method == 'prompt' else [('train', 'sample_dataset'), ('test', 'public_test_release')]
            for split, root in splits:
                out = f'out/gpu/{method}_{grading}/{split}'
                llm_path = 'work/gpu/ft_test_selective.json' if method == 'ft' and split == 'test' else f'work/gpu/{method}_{split}.json'
                run(f'fuse_{method}_{grading}_{split}', [sys.executable, 'src/fuse.py', 'data/' + root, f'work/signals_{split}.json', llm_path, out, '--tau', '.5', '--grading', grading])
                run(f'validate_{method}_{grading}_{split}', [sys.executable, 'src/validate.py', 'data/' + root, out])
            run(f'evaluate_{method}_{grading}', [sys.executable, 'src/evaluate.py', 'data/sample_dataset', f'out/gpu/{method}_{grading}/train'])
    status['finished'] = True
    (work / 'status.json').write_text(json.dumps(status, indent=2), encoding='utf-8')
    print('GPU_RUN_FINISHED', flush=True)


if __name__ == '__main__':
    main()
