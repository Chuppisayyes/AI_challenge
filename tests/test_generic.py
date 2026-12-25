import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'src'))
from calibrate import decide, fit
from generic import consensus, examples, mutate


class GenericTests(unittest.TestCase):
    def test_examples_join_array_rows(self):
        s = '| Input | Output |\n|---|---|\n| 3 | 2 |\n| 1 1 2 | 1 2 |\n| 2 | 1 |\n| 5 5 | 5 |'
        self.assertEqual(examples(s), [('3\n1 1 2', '2\n1 2'), ('2\n5 5', '1\n5')])

    def test_mutate_is_seeded_and_well_formed(self):
        a = mutate(['3\n1 1 2']); self.assertEqual(a, mutate(['3\n1 1 2']))
        for x in a: n, r = x.split('\n'); self.assertEqual(int(n), len(r.split()))

    def test_consensus_abstains_when_class_is_split(self):
        self.assertEqual(consensus(['1 2'] * 6 + ['3'] * 2), '1 2')
        self.assertIsNone(consensus(['1'] * 4))

    def test_decide_keeps_direct_evidence_and_untouched_groups(self):
        p = fit([('single_sai', ['Lỗi logic', 'Lỗi vòng lặp'])] * 5)
        self.assertEqual(decide({'Lỗi biên dịch'}, None, p, .2), {'Lỗi biên dịch'})
        self.assertEqual(decide({'Lỗi nhập/xuất', 'Lỗi hàm'}, 'single_sai', p, .2), {'Lỗi nhập/xuất', 'Lỗi logic', 'Lỗi vòng lặp'})


if __name__ == '__main__': unittest.main()
