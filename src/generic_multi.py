"""Kiểm thử tự động cho đề NHIỀU CÂU chưa từng thấy (không cần driver viết tay).

1. Đọc struct và prototype trong đề, sinh driver C++ in/nạp dữ liệu theo từng trường.
2. P1: cả lớp đọc file dữ liệu; kết quả nhiều bài trùng nhau nhất là bản ghi chuẩn.
3. P2 chạy trên bản ghi chuẩn, P3/P4 chạy trên danh sách/cây chuẩn, nên câu trước sai không kéo theo câu sau.
   Nếu có refs/<mã đề>.cpp (lời giải viết từ đề, trước khi xem bài làm) thì dùng nó thay cho số đông.
4. Tham số của P3/P4 lấy từ chính giá trị trong file dữ liệu. Không dùng nhãn hay phản hồi.
Tín hiệu trả về cùng dạng với harness.run_multi. Đáp án số đông có thể sai khi cả lớp hiểu nhầm đề.
"""
import collections, difflib, json, os, pathlib, random, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import harness as H

FS, LS = '\x1f', '\x1e'
RT = r'''
#include <set>
static std::string CL(std::string s){std::string r;for(char c:s)if(c!='\r'&&c!='\n'&&c!='\x1f'&&c!='\x1e')r+=c;while(r.size()&&r.back()==' ')r.pop_back();size_t i=0;while(i<r.size()&&r[i]==' ')i++;return r.substr(i);}
#define EMIT(x) do{std::cout<<"\n@@"<<x<<std::endl;}while(0)
static std::vector<std::string> SPL(const std::string&s,char d){std::vector<std::string> r;std::string c;for(char x:s){if(x==d){r.push_back(c);c="";}else c+=x;}r.push_back(c);return r;}
static std::vector<std::string> LINES(const char*p){std::ifstream f(p);std::string l;std::vector<std::string> r;while(std::getline(f,l))if(l.size())r.push_back(l);return r;}
'''


def split_fields(body):
    out = []
    for st in H.strip_comments(body).split(';'):
        m = re.match(r'\s*(?:std::)?([\w:]+(?:\s*<[^>]*>)?)\s*(.*)$', st.strip(), re.S)
        if not m or not m.group(2): continue
        t = re.sub(r'\s|std::', '', m.group(1))
        for v in m.group(2).split(','):
            v = v.strip(); p = v.count('*'); n = re.sub(r'[*\s&]', '', v)
            if re.fullmatch(r'\w+', n): out.append((t + '*' * p, n))
    return out


class Spec:
    """Những gì cần biết về đề, đọc tự động từ statement + prototype."""
    def __init__(self, exam):
        s = exam['statement']; self.structs = {}
        for m in re.finditer(r'struct\s+(\w+)\s*\{(.*?)\}\s*;', s, re.S): self.structs.setdefault(m.group(1), split_fields(m.group(2)))
        self.text = {n: 'struct %s{%s};\n' % (n, ''.join(f'{t} {v};' for t, v in f)) for n, f in self.structs.items()}
        self.node = next((n for n, f in self.structs.items() if any(t == n + '*' for t, _ in f)), None)
        self.payload = next(((t, v) for t, v in self.structs.get(self.node, []) if t in self.structs), None)
        self.links = [v for t, v in self.structs.get(self.node, []) if t == str(self.node) + '*']
        self.protos = {}
        for p in exam['problems']:
            m = re.match(r'\s*(.+?)\s*(\w+)\s*\((.*?)\)\s*;', p.get('prototype', ''), re.S)
            if m: self.protos[p['pid']] = (re.sub(r'\s|std::', '', m.group(1)) + ('*' if False else ''), m.group(2),
                                           [self.param(a) for a in m.group(3).split(',') if a.strip()])
        ret = self.protos['P1'][0]; self.rec = re.sub(r'vector<|>|\*', '', ret); self.vec = 'vector' in ret
        if self.rec not in self.structs or not self.payload or self.payload[0] != self.rec: raise ValueError('đề ngoài khuôn mẫu: ' + exam['exam_id'])
        self.leaves = self.walk(self.rec)

    @staticmethod
    def param(a):
        m = re.match(r'\s*(?:const\s+)?(.+?)\s*([*&]*)\s*(\w+)\s*$', a.strip(), re.S)
        return re.sub(r'\s|std::', '', m.group(1)) + m.group(2), m.group(3)

    def walk(self, t, pre=''):
        out = []; prev = None
        for ty, n in self.structs[t]:
            if ty in self.structs: out += self.walk(ty, pre + n + '.')
            else: out.append((ty, pre + n, prev if ty.endswith('*') else None))
            if ty == 'int': prev = pre + n                     # số lượng phần tử đứng ngay trước con trỏ mảng
        return out

    def runtime(self):
        core = '<<"\\x1f"<<'.join((f'CL(g.{n})' if t == 'string' else f'g.{n}') if not self.islist(t) else '"~"' for t, n, _ in self.leaves)
        c = f'typedef {self.rec} REC;\nstatic std::string CORE(REC&g){{std::ostringstream o;o<<{core};return o.str();}}\n'
        c += 'static std::string LISTS(REC&g){std::ostringstream o;'
        for t, n, cnt in self.leaves:
            if t == 'string*' and cnt: c += f'for(int k=0;k<g.{cnt}&&k<40;k++)o<<(k?"\\x1e":"")<<CL(g.{n}[k]);o<<"\\x1f";'
            elif t == 'vector<string>': c += f'for(size_t k=0;k<g.{n}.size()&&k<40;k++)o<<(k?"\\x1e":"")<<CL(g.{n}[k]);o<<"\\x1f";'
        c += 'return o.str();}\nstatic REC MK(const std::string&l){auto v=SPL(l,\'\\x1f\');REC g;'
        for i, (t, n, cnt) in enumerate(self.leaves):
            if t == 'string': c += f'g.{n}=v[{i}];'
            elif t == 'vector<string>': c += f'if(v[{i}].size())g.{n}=SPL(v[{i}],\'\\x1e\');'
            elif t == 'string*': c += f'{{auto b=SPL(v[{i}],\'\\x1e\');g.{n}=new std::string[b.size()+1];for(size_t j=0;j<b.size();j++)g.{n}[j]=b[j];}}'
            elif t in ('int', 'long', 'longlong', 'float', 'double'): c += f'g.{n}=atof(v[{i}].c_str());'
        c += 'return g;}\nstatic std::vector<REC> ALL(){std::vector<REC> r;for(auto&l:LINES("ref.txt"))r.push_back(MK(l));return r;}\n'
        c += 'static REC* ARR(int&n){auto v=ALL();n=v.size();REC*a=new REC[n+1];for(int i=0;i<n;i++)a[i]=v[i];return a;}\n'
        return c

    def key(self): return next(n for t, n, _ in self.leaves if t == 'string')

    def noderun(self):
        N, (_, pv) = self.node, self.payload
        show = ''.join(f'WALK(h->{l},o,S,c);' for l in self.links)
        build = ''.join(f'p->{l}=BLD(T,i,R,p);' for l in self.links)
        return (f'static void WALK({N}*h,std::string&o,std::set<void*>&S,int&c){{if(c++>400)return;if(!h){{o+="#|";return;}}if(!S.insert(h).second){{o+="^|";return;}}o+=CL(h->{pv}.{self.key()})+"|";{show}}}\n'
                f'static void SHOW({N}*h){{std::string o;std::set<void*> S;int c=0;WALK(h,o,S,c);EMIT("s="<<o);}}\n'
                f'static {N}* BLD(std::vector<std::string>&T,size_t&i,std::vector<REC>&R,{N}*par){{if(i>=T.size()||T[i]=="#"||T[i]==""){{i++;return 0;}}if(T[i]=="^"){{i++;return par;}}'
                f'{N}*p=({N}*)calloc(1,sizeof({N})+64);bool f=false;for(auto&r:R)if(CL(r.{self.key()})==T[i]){{new(&p->{pv})REC(r);f=true;break;}}if(!f)new(&p->{pv})REC();i++;{build}return p;}}\n'
                f'static {N}* REF(){{auto R=ALL();auto T=SPL(LINES("struct.txt")[0],\'|\');size_t i=0;return BLD(T,i,R,0);}}\n')

    def isstr(self, t): return t.rstrip('&') == 'string'
    @staticmethod
    def islist(t): return t.endswith('*') or t.startswith('vector')

    def call(self, pid):
        """Thân main của driver cho P2..P4; tham số tự do đọc từ argv."""
        ret, fn, ps = self.protos[pid]; pre, args, free, node = '', [], [], None
        for k, (t, n) in enumerate(ps):
            b = t.rstrip('&')
            if b == self.node + '*': pre += f'{b} x{k}=REF();'; args.append(f'x{k}'); node = node or f'x{k}'
            elif b == self.rec + '*': pre += f'int n{k};REC*x{k}=ARR(n{k});'; args.append(f'x{k}'); cnt = f'n{k}'
            elif b == f'vector<{self.rec}>': pre += f'std::vector<REC> x{k}=ALL();'; args.append(f'x{k}')
            elif b == 'int' and args and ps[k - 1][0].rstrip('&') == self.rec + '*': args.append(f'n{k - 1}')
            elif b in ('string', 'int', 'char*'):
                j = len(free) + 1; free.append((b, n))
                pre += f'std::string x{k}=v[{j}];' if b == 'string' else f'int x{k}=atoi(v[{j}]);' if b == 'int' else f'char*x{k}=v[{j}];'
                args.append(f'x{k}')
            else: raise ValueError(f'{pid}: tham số lạ {t}')
        e = f'{fn}({",".join(args)})'
        if ret == self.node + '*': body = f'{self.node}*r={e};SHOW(r);'
        elif ret == self.rec: body = f'REC r={e};EMIT("s="<<CORE(r));'
        elif ret == self.rec + '*': body = f'REC*r={e};EMIT("s="<<(r?CORE(*r):"null"));'
        elif ret == 'void': body = f'{e};' + (f'SHOW({node});' if node else '')
        else: body = f'auto r={e};EMIT("s="<<r);'
        return pre + body, free


def pool(spec, recs, name, typ, k=8, seed=42):
    """Giá trị thử cho một tham số tự do, lấy từ dữ liệu; ưu tiên trường có tên gần với tên tham số."""
    rng = random.Random(seed); vals = []
    rows = [r.split(FS) for r in recs]; names = [n for _, n, _ in spec.leaves]
    if 'year' in name.lower():
        for i, (t, n, _) in enumerate(spec.leaves):
            if n.endswith('year'):
                era = names.index(n[:-4] + 'era') if n[:-4] + 'era' in names else None
                vals += [r[i] + (' ' + r[era] if era is not None and typ == 'string' else '') for r in rows]
            elif t == 'string': vals += [m.group(1) for r in rows if (m := re.search(r'\d+-\d+-(\d{3,4})$', r[i]))]
    else:
        def close(n):
            n = n.split('.')[-1].lower(); q = name.lower()
            return 1 if q in n or n in q else difflib.SequenceMatcher(None, q, n).ratio()
        cand = [i for i, (t, n, _) in enumerate(spec.leaves) if (t == 'string' or spec.islist(t)) == (typ != 'int') and not n.endswith('era')]
        best = max((close(names[i]) for i in cand), default=0)
        for i in cand:
            if close(names[i]) >= max(.5, best - 1e-9) or best < .5: vals += [x for r in rows for x in r[i].split(LS) if x]
    c = collections.Counter(vals); common = [v for v, _ in c.most_common(k // 2)]
    rest = [v for v in dict.fromkeys(vals) if v not in common]; rng.shuffle(rest)
    return common + rest[:k - len(common) - 1] + ['Nowhere' if typ != 'int' and 'year' not in name.lower() else '1']


def plural(outs, votes=2):
    """Kết quả nhiều bài trùng nhau nhất; cần >= votes bài và hơn hẳn kết quả thứ hai."""
    c = collections.Counter(o for o in outs if o).most_common(2)
    return c[0][0] if c and c[0][1] >= votes and (len(c) < 2 or c[0][1] > c[1][1]) else None


def run_exam(root, exam, samples, data, log=print):
    sp = Spec(exam); fname = exam['data_file']; raw = (pathlib.Path(data) / fname).read_text(encoding='utf-8-sig').replace('\r', '').strip()
    nrow = len(raw.split('\n')) - 1; T = {}
    tmp = tempfile.TemporaryDirectory(); base = pathlib.Path(tmp.name); (base / fname).write_text(raw + '\n')

    rf = pathlib.Path(__file__).resolve().parent.parent / 'refs' / (exam['exam_id'] + '.cpp'); hasref = rf.exists()
    if hasref: samples = [dict(sample_id='_REF', input=dict(code_file=str(rf)))] + list(samples)

    def prep(s):
        code, com = H.read_code(pathlib.Path(root) / s['input']['code_file']); c = H.strip_comments(code); d = base / s['sample_id']; d.mkdir()
        r = dict(sample_id=s['sample_id'], exam=exam['exam_id'], type='multi_problem', all_commented=com, oracle='consensus', crash={}, probs={})
        ok, err = H.gpp(code, 's', str(d), True); r.update(strict_compile=ok, compile_err=H.first_err(err), compile_log1=H.log1(err))
        if not ok:
            miss = ''.join(t for n, t in sp.text.items() if not re.search(r'\b(struct|class)\s+%s\b' % n, c))
            for k, p in (('include', H.INC), ('struct', H.INC + miss)):
                fx = p + re.sub(r'\bvoid\s+main\s*\(', 'int main(', code)
                if H.gpp(fx, 's', str(d), True)[0]: ok, code, r['lenient'] = True, fx, k; break
        r['compile'] = ok; r['body'] = {p: H.body_len(c, f[1]) for p, f in sp.protos.items()}
        miss = ''.join(t for n, t in sp.text.items() if not re.search(r'\b(struct|class)\s+%s\b' % n, H.strip_comments(code)))
        return r, '#include <bits/stdc++.h>\n#define main student_main_\n' + code + '\n#undef main\n' + (miss if ok else ''), d

    fields = lambda src: {v for m in re.finditer(r'struct\s+\w+\s*\{([^}]*)\}', H.strip_comments(src)) for _, v in split_fields(m.group(1))}

    def build(x, tag, body, node):
        r, src, d = x; alias = {}
        for _ in range(5):
            al = ''.join(f'#define {a} {b}\n' for a, b in alias.items())
            ok, e = H.gpp(src + al + RT + sp.runtime() + (sp.noderun() if node else '') + 'int main(int c,char**v){' + body + 'return 0;}\n', tag, str(d))
            m = None if ok else re.search(r'has no member named ‘(\w+)’', e)
            if not m or m.group(1) in alias: break
            near = difflib.get_close_matches(m.group(1), fields(src) - {m.group(1)}, 1, .6)
            if not near: break
            alias[m.group(1)] = near[0]
        return ok, ('undef' if 'undefined reference' in e or 'was not declared' in e else 'build')

    def go(x, tag, argv=()):
        r, _, d = x; rc, out, er = H.sh([str(d / tag), *argv], b'', 5, str(base))
        m = re.search(r'what\(\):\s*(\S+)', er)
        if rc not in (0, 'TLE'): r['crash'].setdefault(tag, m.group(1) if m else 'segfault' if rc in (-11, 139) else 'abort')
        return [l[2:] for l in out.split('\n') if l.startswith('@@')], 'tle' if rc == 'TLE' else 'ok' if rc == 0 else 're'

    with ThreadPoolExecutor(int(os.environ.get('JOBS', 8))) as ex:
        X = list(ex.map(prep, samples)); G = [x for x in X if x[0]['compile']]; log(exam['exam_id'], 'biên dịch được', len(G), '/', len(X))
        # --- P1 ---
        ret, fn, ps = sp.protos['P1']; hasn = len(ps) > 1; loop = f'for(int i=0;i<{nrow}&&i<L;i++)'

        def p1(x):
            r = x[0]; res = {}
            get = (f'int n=atoi(v[1]);REC*g={fn}("{fname}"' + (',n' if hasn else '') + ');int L=1<<30;if(!g)return 0;') if not sp.vec else f'std::vector<REC> g={fn}("{fname}");int n=g.size(),L=n;'
            ok, why = build(x, 'p1main', get + 'EMIT("n="<<n);' + loop + 'EMIT("r="<<CORE(g[i]));EMIT("core");' + loop + 'EMIT("b="<<LISTS(g[i]));', False)
            for tag, n0 in (('main', 0), ('preset', nrow)):
                if sp.vec and tag == 'preset': continue
                L, st = go(x, 'p1main', [str(n0)]) if ok else ([], why)
                res[tag] = (L, st)
            return res
        O1 = list(ex.map(p1, G))
        pick = lambda L, k: [l[2:] for l in L if l.startswith(k)]
        # Bản ghi chuẩn: bỏ phiếu theo từng ô, vì ít bài đọc đúng mọi trường nhưng mỗi trường luôn có nhiều bài đúng
        cells = collections.defaultdict(collections.Counter); lpos = [i for i, (t, n, _) in enumerate(sp.leaves) if sp.islist(t)]
        for t in (O1[:1] if hasref else O1):
            vote = set()
            for L, _ in t.values():
                g, b = pick(L, 'r='), pick(L, 'b=')
                for i, l in enumerate(g):
                    vote |= {(i, j, v) for j, v in enumerate(l.split(FS)) if j not in lpos}
                for i, l in enumerate(b): vote |= {(i, j, v) for j, v in zip(lpos, l.split(FS))}
            for i, j, v in vote:
                if v not in ('', '0'): cells[i, j][v] += 1
        recs = [FS.join(cells[i, j].most_common(1)[0][0] if cells[i, j] else '' for j in range(len(sp.leaves))) for i in range(nrow)]
        ref = min(sum(cells[i, 0].values()) for i in range(nrow)) >= (1 if hasref else 2)
        if not ref: log('  P1: không đủ bài đọc được file; không chấm được P2-P4')
        core = [FS.join('~' if j in lpos else v for j, v in enumerate(r.split(FS))) for r in recs]
        log('  bản ghi chuẩn, dòng 1:', recs[0].replace(FS, ' ; ').replace(LS, ' + ')[:200])
        ki = [n for _, n, _ in sp.leaves].index(sp.key())
        for x, o in zip(G, O1):
            for tag, (L, st) in o.items():
                e = {'st': st}
                if L:
                    g = pick(L, 'r='); m = sum(p == q for p, q in zip(g, core)) / max(1, nrow)
                    nm = sum(p.split(FS)[ki] == q.split(FS)[ki] for p, q in zip(g, core)) / max(1, nrow)
                    e.update(n_ok='n=%d' % nrow in L[:1], match=m, name=nm, battles=0)
                x[0]['probs']['P1_' + tag] = e
        for x in X: x[0]['probs'] = x[0]['probs'] if x[0]['compile'] else {}
        if ref:
            (base / 'ref.txt').write_text('\n'.join(recs) + '\n')
            for pid in [p for p in sp.protos if p != 'P1']:
                needs = any(t.rstrip('&') == sp.node + '*' for t, _ in sp.protos[pid][2])
                if needs and not (base / 'struct.txt').exists(): log(' ', pid, 'bỏ qua: chưa có cấu trúc chuẩn'); continue
                try: body, free = sp.call(pid)
                except ValueError as err: log(' ', err); continue
                P = [pool(sp, recs, n, t, 9) for t, n in free]; rng = random.Random(42)
                tests = [()] if not P else [(a,) for a in P[0]] if len(P) == 1 else [tuple(sorted(rng.choice(p) for p in P)) if all('year' in n.lower() for _, n in free) else tuple(rng.choice(p) for p in P) for _ in range(10)]
                def one(x):
                    ok, why = build(x, pid.lower(), body, True)
                    if not ok: return why
                    R = []
                    for a in tests:
                        L, st = go(x, pid.lower(), a); R.append((next((l[2:] for l in L if l.startswith('s=')), None), st))
                        if st == 'tle': break
                    return R
                O = list(ex.map(one, G)); want = [o[0] for o in O[0]] if hasref else [plural([o[k][0] for x, o in zip(G, O) if isinstance(o, list) and len(o) > k and x[0]['body'].get(pid, -1) > 12]) for k in range(len(tests))]
                if not free and want[0] and sp.protos[pid][0] == sp.node + '*': (base / 'struct.txt').write_text(want[0] + '\n')
                log('   ', pid, 'phiếu:', [c for _, c in collections.Counter(o[0][0] for o in O if isinstance(o, list)).most_common(4)], collections.Counter(o for o in O if isinstance(o, str)))
                used = [k for k, w in enumerate(want) if w is not None]; log(' ', pid, 'test có đáp án', len(used), '/', len(tests)); T[pid] = [(tests[k], want[k][:60]) for k in used]
                for x, o in zip(G, O):
                    if isinstance(o, str): x[0]['probs'][pid] = {'st': o, 'ok': False, 'part': 0}; continue
                    good = [len(o) > k and o[k] == (want[k], 'ok') for k in used]
                    x[0]['probs'][pid] = {'st': 'tle' if any(s == 'tle' for _, s in o) else 're' if any(s == 're' for _, s in o) else 'ok', 'ok': bool(good) and all(good), 'part': sum(good) / max(1, len(good)), 'empty': set((o[0][0] or '?').split('|')) <= {'#', ''}}
    tmp.cleanup()
    return [x[0] for x in X if x[0]['sample_id'] != '_REF'], T


if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1]); J = lambda f: json.load(open(root / f, encoding='utf-8')); S = J('task1_grading.json')['samples']; R = []
    for e in J('exams.json')['exams']:
        if e['exam_type'] != 'multi_problem' or (sys.argv[3:] and e['exam_id'] not in sys.argv[3:]): continue
        r, t = run_exam(root, e, [s for s in S if s['input']['exam_id'] == e['exam_id']], root / 'data_files'); R += r
        for k, v in t.items(): print('   ', k, v[:3], flush=True)
    json.dump(R, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
