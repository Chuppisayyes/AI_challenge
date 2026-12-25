"""So driver tự sinh với driver viết tay, theo từng câu và theo điểm Task 1 (độ khớp hệ thống, không phải điểm giảng viên)."""
import collections, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import f1s, qwk
from harness import read_code
from predict import feats, t1, t2
A, B = ({r['sample_id']: r for r in json.load(open(p, encoding='utf-8'))} for p in sys.argv[1:3])
tot = []
for e in sorted({r['exam'] for r in B.values()}):
    c, o = collections.Counter(), []
    for i, r in B.items():
        if r['exam'] != e: continue
        code = read_code(f"data/public_test_release/submissions/{e}/{i}.cpp")[0]; F = []
        for q in (A[i], r):
            f = feats(q, code); f['exam'] = e; F.append(f)
        if r['compile']:
            c['P1', F[0]['p1'], F[1]['p1']] += 1
            for k in ('P2', 'P3', 'P4'): c[k, F[0]['ok'][k], F[1]['ok'][k]] += 1
        o.append([(sum(t1(f).values()), t2(f)) for f in F])
    tot += o
    print(e, len(o), 'QWK khớp %.4f' % qwk([x[0][0] for x in o], [x[1][0] for x in o]), '| (câu, viết tay, tự sinh):', dict(sorted(c.items(), key=str)))
print('TẤT CẢ QWK khớp %.4f' % qwk([x[0][0] for x in tot], [x[1][0] for x in tot]), 'macro nhãn khớp %.3f' % f1s([x[0][1] for x in tot], [x[1][1] for x in tot])[0], 'điểm lệch', sum(x[0][0] != x[1][0] for x in tot), '/', len(tot))
