"""Task 2: chọn nhãn tối ưu macro-F1 kỳ vọng thay vì chỉ lấy nhãn "chắc nhất".

Với F1, nhãn nên được dự đoán khi p > F*/2 (Lipton et al., 2014), nên nhãn hiếm cần ngưỡng thấp.
p(nhãn | nhóm tín hiệu) = tần suất trên mẫu có nhãn, làm trơn về tần suất của cả nhóm "bài sai".
Không dùng feedback, mức phản hồi hay điểm public. Kiểm định: bỏ từng bài ra (LOO), so ghép cặp với luật cũ.
Chạy: python -X utf8 src/calibrate.py
"""
import collections, json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluate import f1s
from harness import read_code
from predict import AR, CE, ED, HC, IO, LAB, ST, feats, t2

FIX = {CE, IO, HC, ST, ED, AR}   # nhãn có bằng chứng trực tiếp từ harness: giữ nguyên luật


def group(f):
    """Nhóm tín hiệu; None = không can thiệp (biên dịch lỗi, đúng hết, chỉ sai định dạng, nộp nhầm)."""
    if f['ce'] or f.get('commented'):
        return None
    if f['multi']:
        if f['tle']: return 'multi_tle'
        if f['p1']: return None if sum(f['ok'].values()) == 3 else 'multi_p1ok'
        if f['hc_file'] or f['hc_size']: return None
        c = f['crash'].get('p1main') or f['crash'].get('p1preset') or ''
        return 'multi_p1sto' if c.startswith('sto') else 'multi_p1sai'
    if f['tle'] >= 5: return 'single_tle'
    return None if f['rate'] == 1 else 'single_sai'


def fit(rows, m=2.0):
    """rows: [(group, gold labels)]. Trả về hàm p(nhãn | nhóm) đã làm trơn."""
    rows = [(g, y) for g, y in rows if g]
    prior = {l: (sum(l in y for _, y in rows) + .1) / (len(rows) + 1) for l in LAB}
    n = collections.Counter(g for g, _ in rows)
    return lambda g, l: (sum(l in y for h, y in rows if h == g) + m * prior[l]) / (n[g] + m)


def decide(rule, g, p, tau):
    if g is None:
        return set(rule)
    keep = set(rule) & FIX
    free = [l for l in LAB if l not in FIX]
    add = {l for l in free if p(g, l) >= tau}
    return keep | (add or {max(free, key=lambda l: p(g, l))})


def rows_of(root, sig):
    root = pathlib.Path(root)
    J = lambda q: json.load(open(q, encoding='utf-8'))
    R = {r['sample_id']: r for r in J(sig)}
    out = []
    for s in J(root / 'task2_error_taxonomy.json')['samples']:
        r = R[s['sample_id']]
        f = feats(r, read_code(root / s['input']['code_file'])[0]); f['exam'] = r['exam']
        out.append((s['sample_id'], group(f), t2(f), s.get('output', {}).get('taxonomy_error')))
    return out


if __name__ == '__main__':
    X = rows_of('data/sample_dataset', 'work/signals_train.json')
    Z = rows_of('data/public_test_release', 'work/signals_test.json')
    G = [set(x[3]) for x in X]
    old = [set(x[2]) for x in X]
    print('luật cũ (in-sample)   macro %.4f micro %.4f' % f1s(G, old)[:2])
    best = None
    for tau in (.15, .2, .25, .3, .35, .4, .5):
        P = []
        for k, x in enumerate(X):
            p = fit([(y[1], y[3]) for j, y in enumerate(X) if j != k])
            P.append(decide(x[2], x[1], p, tau))
        a = f1s(G, P)
        rng = random.Random(42); d = []
        for _ in range(1000):
            I = [rng.randrange(len(X)) for _ in X]
            d.append(f1s([G[i] for i in I], [P[i] for i in I])[0] - f1s([G[i] for i in I], [old[i] for i in I])[0])
        d.sort()
        print(f'tau={tau:<4} LOO macro {a[0]:.4f} micro {a[1]:.4f} | chênh với luật cũ, 90% CI [{d[50]:+.3f},{d[950]:+.3f}]')
    p = fit([(x[1], x[3]) for x in X])
    for g in sorted({x[1] for x in X if x[1]}):
        print(g, 'mẫu', sum(x[1] == g for x in X), 'public', sum(z[1] == g for z in Z), {l: round(p(g, l), 2) for l in LAB if p(g, l) > .08})
    # Ứng viên Task 2; Task 1/3 giữ nguyên bản tốt nhất
    out = pathlib.Path('out/calibrated/task2'); out.mkdir(parents=True, exist_ok=True)
    P = [{'sample_id': z[0], 'output': {'taxonomy_error': [l for l in LAB if l in decide(z[2], z[1], p, .2)]}} for z in Z]
    json.dump(P, open(out / 'predictions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('đổi so với luật cũ:', sum(set(q['output']['taxonomy_error']) != set(z[2]) for q, z in zip(P, Z)), '/', len(Z))
