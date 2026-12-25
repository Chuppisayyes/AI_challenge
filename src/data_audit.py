"""Recompute aggregate data-quality evidence without exposing student source."""
import collections
import json
import pathlib

from validate import read_json


def main():
    report = {}
    for split in ('sample_dataset', 'public_test_release'):
        root = pathlib.Path('data') / split
        grading = read_json(root / 'task1_grading.json')['samples']
        taxonomy = read_json(root / 'task2_error_taxonomy.json')['samples']
        feedback = read_json(root / 'task3_feedback.json')['samples']
        item = dict(samples=len(grading), exams=dict(collections.Counter(s['input']['exam_id'] for s in grading)),
                    feedback_levels=dict(collections.Counter(s['input']['target_feedback_level'] for s in feedback)),
                    empty_compile_logs=sum(not s['input'].get('compile_log') for s in grading),
                    null_test_reports=sum(s['input'].get('test_report') is None for s in grading),
                    has_score_labels=sum('output' in s for s in grading),
                    has_taxonomy_labels=sum('output' in s for s in taxonomy))
        if item['has_score_labels'] == len(grading):
            item['score_distribution'] = dict(collections.Counter(s['output']['total_score'] for s in grading))
        if item['has_taxonomy_labels'] == len(taxonomy):
            item['taxonomy_support'] = dict(collections.Counter(label for s in taxonomy for label in s['output']['taxonomy_error']))
        report[split] = item
    root = pathlib.Path('data/public_test_release')
    samples = read_json(root / 'task3_feedback.json')['samples']
    requested = read_json('data/original/task3_requested_levels_current.json')
    lookup = {s['sample_id']: s['requested_level'] for s in requested}
    public_ids = {s['sample_id'] for s in samples}
    report['requested_levels'] = dict(count=len(requested), unique=len(lookup), public=len(public_ids),
                                    extra_ids=len(set(lookup)-public_ids), missing_ids=len(public_ids-set(lookup)),
                                    mismatched=sum(lookup.get(s['sample_id']) != int(s['input']['target_feedback_level'][6]) for s in samples))
    target = pathlib.Path('work/data_audit.json'); target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
