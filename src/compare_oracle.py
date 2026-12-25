"""Giấu lời giải tham chiếu: điểm Task 1/2 suy từ bộ test tự sinh có khớp với bộ test viết riêng cho đề không?
Đây là độ khớp giữa hai hệ thống, KHÔNG phải điểm so với giảng viên (public không có nhãn).
Chạy: python -X utf8 src/compare_oracle.py work/signals_test.json work/v2/generic_test.json"""
import collections, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import f1s, qwk
from harness import read_code
from predict import feats, t1, t2
A, B = ({r['sample_id']: r for r in json.load(open(p, encoding='utf-8'))} for p in sys.argv[1:3])
D = collections.defaultdict(list)
for i, r in B.items():
    code = read_code(f"data/public_test_release/submissions/{r['exam']}/{i}.cpp")[0]
    o = []
    for q in (A[i], r):
        f = feats(q, code); f['exam'] = q['exam']; o.append((sum(t1(f).values()), t2(f)))
    D[r['exam']].append((i, o))
for e, x in list(D.items()) + [('TẤT CẢ', sum(D.values(), []))]:
    a, b = [o[0][0] for _, o in x], [o[1][0] for _, o in x]
    print(e, len(x), 'QWK khớp %.4f' % qwk(a, b), 'điểm lệch', sum(p != q for p, q in zip(a, b)), 'macro nhãn khớp %.3f' % f1s([o[0][1] for _, o in x], [o[1][1] for _, o in x])[0], collections.Counter((p, q) for p, q in zip(a, b) if p != q).most_common(6))
