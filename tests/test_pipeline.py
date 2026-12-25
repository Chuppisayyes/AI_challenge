import copy
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'src'))
from llm import LAB, messages, parse, parse_grade, grading_messages, holdout
from validate import validate_task


class SubmissionValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.sample = {'sample_id': 'synthetic-1', 'input': {'target_feedback_level': 'Level 1 - Gợi ý nhẹ'}}
        for name in ('task1_grading.json', 'task2_error_taxonomy.json', 'task3_feedback.json'):
            (self.root / name).write_text(json.dumps({'samples': [self.sample]}, ensure_ascii=False), encoding='utf-8')
        self.path = self.root / 'predictions.json'

    def check(self, output, task, **row_changes):
        row = {'sample_id': 'synthetic-1', 'output': output}
        row.update(row_changes)
        self.path.write_text(json.dumps([row], ensure_ascii=False), encoding='utf-8')
        return validate_task(self.root, self.path, task)

    def test_utf8_and_empty_labels_are_valid(self):
        self.assertEqual(self.check({'taxonomy_error': [], 'feedback': 'Bài làm tốt.'}, 3), 1)

    def test_total_must_be_integer(self):
        rubric = dict(compilable=1, io_format=1, logic=4, edge_case=2, complexity=1, code_quality=1)
        for total in (10., True, 9):
            with self.subTest(total=total), self.assertRaises(ValueError):
                self.check({'rubric': rubric, 'total_score': total}, 1)

    def test_unknown_id_unknown_labels_and_extra_fields_are_rejected(self):
        with self.assertRaises(ValueError):
            self.check({'taxonomy_error': []}, 2, sample_id='not-in-release')
        for labels in ('Lỗi logic', ['unknown'], [LAB[0], LAB[0]]):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                self.check({'taxonomy_error': labels}, 2)
        with self.assertRaises(ValueError):
            self.check({'taxonomy_error': [], 'feedback': 'unexpected'}, 2)

    def test_low_level_code_is_rejected(self):
        with self.assertRaises(ValueError):
            self.check({'taxonomy_error': [LAB[2]], 'feedback': '```cpp\nreturn 0;\n```'}, 3)

    def test_missing_and_duplicate_samples_are_rejected(self):
        for rows in ([], [{'sample_id': 'synthetic-1', 'output': {'taxonomy_error': []}}] * 2):
            self.path.write_text(json.dumps(rows), encoding='utf-8')
            with self.assertRaises(ValueError):
                validate_task(self.root, self.path, 2)


class PromptIsolationTests(unittest.TestCase):
    def example(self, sid, level):
        return dict(id=sid, type='single_problem', rule=[LAB[2]], lv=level,
                    stm='synthetic statement', pol='synthetic policy', code=f'int main(){{int {sid}=1;}}', f={'ce':False},
                    ev='LEVEL_DEPENDENT_EVIDENCE', ev2='LEVEL_INDEPENDENT_EVIDENCE',
                    gold=dict(taxonomy_error=[LAB[2]], feedback='PRIVATE_GOLD_FEEDBACK'),
                    gold_grade=dict(rubric=dict(compilable=1,io_format=1,logic=4,edge_case=2,complexity=1,code_quality=1),total_score=10))

    def test_task2_prompt_and_retrieval_do_not_depend_on_feedback_or_level(self):
        examples = [self.example('a', 1), self.example('b', 2), self.example('c', 3)]
        original = messages(examples[0], examples, 1, False)
        modified = copy.deepcopy(examples)
        for example in modified:
            example.update(lv=4, ev='CHANGED_LEVEL_EVIDENCE')
            example['gold']['feedback'] = 'CHANGED_PRIVATE_FEEDBACK'
        self.assertEqual(original, messages(modified[0], modified, 1, False))
        text = json.dumps(original)
        self.assertNotIn('PRIVATE_GOLD_FEEDBACK', text)
        self.assertNotIn('LEVEL_DEPENDENT_EVIDENCE', text)

    def test_malformed_model_output_does_not_become_a_clean_prediction(self):
        for text in ('{}', '{"taxonomy_error":"Lỗi logic"}', '{"taxonomy_error":["unknown"]}', '{"taxonomy_error":[],"feedback":null}'):
            with self.subTest(text=text):
                self.assertIsNone(parse(text))
        self.assertEqual(parse('{"taxonomy_error":[],"feedback":"Tốt."}'), ([], 'Tốt.'))

    def test_task1_does_not_use_feedback_or_requested_level(self):
        examples = [self.example('a', 1), self.example('b', 2)]
        original = grading_messages(examples[0], examples, 1)
        modified = copy.deepcopy(examples)
        for example in modified:
            example.update(lv=4, ev='CHANGED_LEVEL_EVIDENCE')
            example['gold']['feedback'] = 'CHANGED_PRIVATE_FEEDBACK'
        self.assertEqual(original, grading_messages(modified[0], modified, 1))
        self.assertNotIn('PRIVATE_GOLD_FEEDBACK', json.dumps(original))

    def test_duplicate_source_is_in_same_cv_fold_and_not_fewshot(self):
        examples = [self.example('a', 1), self.example('b', 2), self.example('c', 3)]
        examples[1]['code'] = examples[0]['code']
        self.assertEqual(len(messages(examples[0], examples[:2], 4, False)), 2)
        seen = set()
        for fold in range(2):
            selected = holdout(examples, 2, fold, 42)
            self.assertEqual('a' in selected, 'b' in selected)
            self.assertFalse(selected & seen)
            seen.update(selected)
        self.assertEqual(seen, {'a', 'b', 'c'})

    def test_grading_parser_rejects_invalid_or_inconsistent_scores(self):
        grade = self.example('a', 1)['gold_grade']
        self.assertEqual(parse_grade(json.dumps(grade)), grade)
        for wrong in (True, 10., 9):
            bad = copy.deepcopy(grade)
            bad['total_score'] = wrong
            self.assertIsNone(parse_grade(json.dumps(bad)))


if __name__ == '__main__':
    unittest.main()
