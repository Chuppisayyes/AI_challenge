"""Kiểm thử cho đề MỚI (tập private có 7 đề mà harness.py chưa có lời giải tham chiếu).

Đề một câu: đọc ví dụ trong đề -> biến đổi thành nhiều input -> đáp án = output chiếm đa số của cả lớp.
Không dùng nhãn, không cần người viết lời giải cho từng bài. Đề nhiều câu vẫn cần driver riêng cho mỗi đề.
Chạy: python -X utf8 src/generic.py   (kiểm chứng trên tín hiệu đã lưu, không thực thi code sinh viên)
"""
import collections, json, pathlib, random, re


def examples(statement):
    """Các cặp (input, output) trong bảng ví dụ; ghép dòng "n" với dòng n phần tử theo sau."""
    rows, on = [], False
    for line in statement.replace('`', '').splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')] if line.strip().startswith('|') else []
        if len(cells) != 2: on = False; continue
        if cells[0].lower() == 'input': on = True; continue
        if on and not set(cells[0]) <= set('-: '): rows.append(cells)
    out, i = [], 0
    while i < len(rows):
        a, b = rows[i]
        if re.fullmatch(r'\d+', a) and i + 1 < len(rows) and len(rows[i + 1][0].split()) == int(a) and int(a) > 1:
            a, b = a + '\n' + rows[i + 1][0], b + '\n' + rows[i + 1][1]; i += 1
        out.append((a, b)); i += 1
    return out


def mutate(inputs, n=60, seed=42):
    """Sinh input cùng cấu trúc với ví dụ: số, chuỗi chữ, hoặc n + dãy n phần tử."""
    rng = random.Random(seed); seen = list(dict.fromkeys(inputs)); tries = 0
    def token(t):
        if re.fullmatch(r'-?\d+', t): return str(rng.randint(1, 10 ** rng.randint(1, max(2, len(t)))))
        if t.isalpha(): return ''.join(rng.choice('abcdefgh') for _ in range(rng.randint(1, 8)))
        return t
    while len(seen) < n and tries < n * 50:
        tries += 1
        lines = rng.choice(inputs).split('\n')
        if len(lines) == 2 and lines[0].isdigit() and len(lines[1].split()) == int(lines[0]):
            pool = lines[1].split(); k = rng.randint(1, 25); hi = rng.choice([3, 12, 1000])
            new = f"{k}\n" + ' '.join(str(rng.randint(-hi if rng.random() < .2 else 1, hi)) if pool[0].lstrip('-').isdigit() else token(pool[0]) for _ in range(k))
        else:
            new = '\n'.join(' '.join(token(t) for t in l.split()) for l in lines)
        if new not in seen: seen.append(new)
    return seen


def edges(inputs):
    """Input biên cùng cấu trúc: nhỏ nhất, lớn nhất, mọi phần tử bằng nhau."""
    a = inputs[0]; L = a.split('\n')
    if len(L) == 2 and L[0].isdigit() and len(L[1].split()) == int(L[0]) and re.fullmatch(r'-?\d+', L[1].split()[0]):
        big = random.Random(1); xs = [str(big.randint(-10 ** 9, 10 ** 9)) for _ in range(1000)]
        return ['1\n7', '4\n0 0 0 0', '5\n-1 -1 0 0 -5', '3\n1000000000 -1000000000 1000000000', '1000\n' + ' '.join(xs)]
    f = lambda i, s: '\n'.join(' '.join(i if re.fullmatch(r'-?\d+', t) else s if t.isalpha() else t for t in l.split()) for l in L)
    return list(dict.fromkeys([f('1', 'a'), f('9', 'zz'), f('999999999', 'aaaaaaaaaa'), f('1000000000', 'abcdefghij')]))


def run_class(root, exam, samples, n=40, keep=26, seed=42):
    """Biên dịch và chạy cả lớp trên một đề một câu; trả về tín hiệu cùng dạng với harness.run_single."""
    import os, tempfile
    from concurrent.futures import ThreadPoolExecutor
    import harness as H
    ex = examples(exam['statement'])
    if not ex: raise ValueError('không đọc được ví dụ trong đề ' + exam['exam_id'])
    core = mutate([a for a, _ in ex], n, seed); edge = [e for e in edges([a for a, _ in ex]) if e not in core]
    known = {a: b for a, b in ex}; inputs = core + edge

    def work(s):
        code, com = H.read_code(pathlib.Path(root) / s['input']['code_file'])
        res = dict(sample_id=s['sample_id'], exam=exam['exam_id'], type='single_problem', all_commented=com, oracle='consensus')
        outs = {}
        with tempfile.TemporaryDirectory() as d:
            ok, err = H.gpp(code, 's', d); res.update(strict_compile=ok, compile_err=H.first_err(err), compile_log1=H.log1(err))
            if not ok:
                ok, _ = H.gpp(H.INC + re.sub(r'\bvoid\s+main\s*\(', 'int main(', code), 's', d); res['lenient'] = ok
            res['compile'] = ok
            if ok:
                for i in inputs:
                    rc, out, _ = H.sh([os.path.join(d, 's')], (i + '\n').encode(), 3, d)
                    outs[i] = (rc, out)
                    if sum(v[0] == 'TLE' for v in outs.values()) >= 5: break
        return res, outs
    with ThreadPoolExecutor(os.cpu_count()) as pool: done = list(pool.map(work, samples))
    oracle = {}
    for i in inputs:
        texts = collections.defaultdict(collections.Counter)
        for _, o in done:
            if i in o and o[i][0] != 'TLE': texts[norm(o[i][1])][o[i][1].strip()] += 1
        c = consensus([t for t, k in texts.items() for _ in range(sum(k.values()))])
        if i in known: oracle[i] = known[i]                     # ví dụ trong đề là đáp án chắc chắn
        elif c is not None: oracle[i] = '\n'.join(l.rstrip() for l in texts[c].most_common(1)[0][0].split('\n'))
    # giữ các test phân biệt được bài làm: một nửa là input mà lớp bất đồng nhiều
    spread = lambda i: -sum(i in o and norm(o[i][1]) != norm(oracle[i]) for _, o in done)
    c2 = [i for i in core if i in oracle]; ks = [i for i in c2 if i in known]; rest = [i for i in c2 if i not in known]
    hard = sorted(rest, key=spread)[:(keep - len(ks)) // 2]; c2 = ks + hard + [i for i in rest if i not in hard]   # nửa phân biệt, nửa ngẫu nhiên
    chosen = [(i, 'core') for i in c2[:keep]] + [(i, 'edge') for i in edge if i in oracle]
    for res, o in done:
        if not res['compile']: continue
        res['tests'] = []
        for i, kind in chosen:
            if i not in o: continue
            rc, out = o[i]; v = 'tle' if rc == 'TLE' else H.judge(oracle[i], out)
            if v == 'wa' and isinstance(rc, int) and rc not in (0, 1) and (rc < 0 or rc >= 128): v = 're'
            res['tests'].append((kind, v, i[:60], oracle[i][:60], out[:80]))
    return [r for r, _ in done]


def norm(s): return re.sub(r'\s+', ' ', s).strip()


def consensus(outputs, min_share=.4, min_votes=5):
    """Output đa số của lớp cho một input; None nếu lớp không đủ đồng thuận (bỏ test đó)."""
    c = collections.Counter(norm(o) for o in outputs if o is not None and norm(o))
    if not c: return None
    v, k = c.most_common(1)[0]
    return v if k >= min_votes and k / sum(c.values()) >= min_share else None


def main_run(root, out, only=None):
    root = pathlib.Path(root); J = lambda f: json.load(open(root / f, encoding='utf-8'))
    S = J('task1_grading.json')['samples']; R = []
    for e in J('exams.json')['exams']:
        if e['exam_type'] != 'single_problem' or (only and e['exam_id'] not in only): continue
        R += run_class(root, e, [s for s in S if s['input']['exam_id'] == e['exam_id']])
    json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(R), 'bài')


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2: main_run(sys.argv[1], sys.argv[2], sys.argv[3:]); sys.exit()
    for split, root in (('train', 'sample_dataset'), ('test', 'public_test_release')):
        R = json.load(open(f'work/signals_{split}.json', encoding='utf-8'))
        for e in json.load(open(f'data/{root}/exams.json', encoding='utf-8'))['exams']:
            if e['exam_type'] != 'single_problem': continue
            ex = examples(e['statement']); gen = mutate([a for a, _ in ex])
            O, T = collections.defaultdict(list), {}
            for r in R:
                if r['exam'] != e['exam_id']: continue
                for _, v, i, want, got in r.get('tests', []):
                    if v != 'tle': O[i].append(got[:55]); T[i] = norm(want[:55])
            res = {i: consensus(o) for i, o in O.items()}
            right = sum(res[i] == T[i] for i in T); skip = sum(v is None for v in res.values())
            print(f"{e['exam_id']}: {len(ex)} ví dụ, sinh {len(gen)} input; đa số khớp đáp án {right}/{len(T)}, bỏ qua {skip}, SAI {len(T) - right - skip}")
            print('   ', [g.replace('\n', '/')[:32] for g in gen[2:6]])
