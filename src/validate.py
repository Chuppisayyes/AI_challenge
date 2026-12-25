"""Validate all task files locally before spending a submission attempt."""
import argparse
import json
import pathlib
import re

from predict import LAB, D
from llm import leaks

LIMITS = dict(zip(D, (1, 1, 4, 2, 1, 1)))
TASK_FILES = {1: 'task1_grading.json', 2: 'task2_error_taxonomy.json', 3: 'task3_feedback.json'}


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding='utf-8-sig'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_task(root, predictions, task):
    samples = read_json(pathlib.Path(root) / TASK_FILES[task])['samples']
    expected = {s['sample_id']: s for s in samples}
    rows = read_json(predictions)
    require(isinstance(rows, list), f'Task {task}: top-level must be a JSON array')
    seen = set()
    for index, row in enumerate(rows):
        context = f'Task {task}, row {index}'
        require(isinstance(row, dict) and set(row) == {'sample_id', 'output'}, f'{context}: invalid fields')
        sid = row['sample_id']
        require(isinstance(sid, str) and sid in expected, f'{context}: unknown sample_id {sid!r}')
        require(sid not in seen, f'{context}: duplicate sample_id {sid}')
        seen.add(sid)
        output = row['output']
        fields = {'rubric', 'total_score'} if task == 1 else {'taxonomy_error', 'feedback'} if task == 3 else {'taxonomy_error'}
        require(isinstance(output, dict) and set(output) == fields, f'{context}: invalid output fields')
        if task == 1:
            rubric = output['rubric']
            require(isinstance(rubric, dict) and set(rubric) == set(D), f'{context}: invalid rubric dimensions')
            require(all(type(v) is int and 0 <= v <= LIMITS[k] for k, v in rubric.items()), f'{context}: rubric values out of range')
            require(type(output['total_score']) is int and output['total_score'] == sum(rubric.values()), f'{context}: inconsistent total_score')
        else:
            labels = output['taxonomy_error']
            require(isinstance(labels, list) and all(isinstance(v, str) and v in LAB for v in labels), f'{context}: invalid taxonomy labels')
            require(len(labels) == len(set(labels)), f'{context}: duplicate taxonomy labels')
        if task == 3:
            feedback = output['feedback']
            require(isinstance(feedback, str) and bool(feedback.strip()), f'{context}: empty feedback')
            match = re.match(r'Level ([1-4])\b', expected[sid]['input']['target_feedback_level'])
            require(match is not None, f'{context}: unknown feedback level')
            require(int(match[1]) > 2 or not leaks(feedback), f'{context}: possible code disclosure at Level 1/2')
    require(seen == set(expected), f'Task {task}: missing {len(set(expected) - seen)} samples')
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root')
    parser.add_argument('out')
    args = parser.parse_args()
    for task in TASK_FILES:
        count = validate_task(args.root, pathlib.Path(args.out) / f'task{task}/predictions.json', task)
        print(f'Task {task}: valid, {count} samples (schema/IDs/ranges/code-disclosure heuristic)')
    print('Feedback semantics and official server scoring are not verified by this validator.')


if __name__ == '__main__':
    main()
