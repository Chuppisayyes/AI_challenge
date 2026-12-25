"""Rank complete candidates on labeled samples; never select using leaderboard labels.

Task 3 is ranked only by a label proxy and requires separate feedback review.
Writes a review manifest; it does not submit any files.
"""
import argparse
import json
import pathlib

from evaluate import qwk, f1s
from validate import read_json, validate_task


def score(root, predictions):
    result = {}
    for task, filename in ((1, 'task1_grading.json'), (2, 'task2_error_taxonomy.json'), (3, 'task3_feedback.json')):
        path = predictions / f'task{task}/predictions.json'
        validate_task(root, path, task)
        samples = read_json(root / filename)['samples']
        pred = {p['sample_id']: p['output'] for p in read_json(path)}
        if task == 1:
            a = [s['output']['total_score'] for s in samples]
            b = [pred[s['sample_id']]['total_score'] for s in samples]
            result['task1_qwk'] = qwk(a, b)
            result['task1_mae'] = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
        else:
            gold = [s['output'].get('taxonomy_error', s['input'].get('taxonomy_error', [])) for s in samples]
            labels = [pred[s['sample_id']]['taxonomy_error'] for s in samples]
            macro, micro, details = f1s(gold, labels)
            result[f'task{task}_macro_f1' + ('_proxy' if task == 3 else '')] = macro
            result[f'task{task}_micro_f1' + ('_proxy' if task == 3 else '')] = micro
            if task == 2:
                result['per_label'] = {k: dict(f1=v[0], tp=v[1], fp=v[2], fn=v[3], support=v[1]+v[3]) for k, v in details.items()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='data/sample_dataset')
    parser.add_argument('--baseline', default='out/baseline_train')
    parser.add_argument('--candidates', default='out/gpu')
    parser.add_argument('--out', default='work/candidate_selection.json')
    args = parser.parse_args()
    root = pathlib.Path(args.root)
    candidates = [('baseline', pathlib.Path(args.baseline))]
    candidates += [(p.parent.name, p) for p in sorted(pathlib.Path(args.candidates).glob('*/train'))]
    scores, rejected = {}, {}
    for name, path in candidates:
        try:
            scores[name] = score(root, path)
        except (ValueError, KeyError, OSError, TypeError) as error:
            rejected[name] = str(error)
    report = dict(scores=scores, rejected=rejected,
                  warning='Baseline rules used all 32 labels. LLM CV does not make hybrid metrics independent. Task 3 labels are a proxy; feedback quality/compliance require separate review.')
    if scores:
        report['recommended_for_review'] = {
            'task1': max(scores, key=lambda k: (scores[k]['task1_qwk'], -scores[k]['task1_mae'])),
            'task2': max(scores, key=lambda k: scores[k]['task2_macro_f1']),
            'task3_labels_only': max(scores, key=lambda k: scores[k]['task3_macro_f1_proxy']),
        }
    path = pathlib.Path(args.out); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps(report.get('recommended_for_review', {}), indent=2))


if __name__ == '__main__':
    main()
