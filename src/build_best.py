"""Ghép bản tốt nhất của cả ba task từ tín hiệu harness và đầu ra model đã lưu. Tất định, chạy CPU vài giây.
Task 1: đề một câu có lỗi = trung bình luật và trung vị điểm model lớn. Task 2: luật + nhãn cả hai model >= 60% phiếu (đề một câu).
Task 3: nhãn luật, lời của model cho đề một câu mức >= 2. Thiếu file model nào thì phần đó giữ luật và in cảnh báo.
python src/build_best.py ROOT SIG OUT [--grades F] [--votes F F] [--feedback F] [--feedback2 F] [--feedback3 F]"""
import argparse,json,pathlib
from predict import predict,LAB
from build_t1 import build as build1
from build_t3 import build as build3
from llm import leaks
J=lambda p:json.load(open(p,encoding='utf-8'))
def best(root,sig,grades=None,votes=(),feedback=None,feedback2=None,feedback3=None,tau=.6,w=.5):
    P1,P2,P3,F=predict(root,sig)
    if grades: P1=build1(root,sig,grades,w)
    if len(votes)==2:
        A,B=({r['sample_id']:r.get('votes') for r in J(v)} for v in votes)
        for p in P2:
            i,o=p['sample_id'],p['output']; a,b=A.get(i),B.get(i)
            if not F[i]['multi'] and (a or b):
                R=set(o['taxonomy_error']); a=a or {l:float(l in R) for l in LAB}; b=b or {l:float(l in R) for l in LAB}
                o['taxonomy_error']=[l for l in LAB if l in R or min(a[l],b[l])>=tau]
    if feedback: P3=build3(root,sig,feedback,None,'rule')
    if feedback2:   # lời của model cho đề nhiều câu biên dịch được, có lỗi (public 0.5396 -> 0.5625)
        Q={r['sample_id']:r['feedback'] for r in J(feedback2)}
        for p in P3:
            q=Q.get(p['sample_id'])
            if q and F[p['sample_id']]['multi'] and not leaks(q): p['output']['feedback']=q.replace('`','').strip()
    if feedback3:   # lời viết theo đúng nhãn sẽ nộp, bài biên dịch được mức >= 2 (public 0.5686 -> 0.5762)
        Q={r['sample_id']:r for r in J(feedback3)}
        for p in P3:
            q=Q.get(p['sample_id']); v=[t for t in(x.replace('`','').strip() for x in q['feedbacks']) if q['lv']>=3 or not leaks(t)] if q else []
            if v: p['output']['feedback']=v[0]
    return P1,P2,P3
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('root'); a.add_argument('sig'); a.add_argument('out'); a.add_argument('--grades'); a.add_argument('--votes',nargs=2,default=[]); a.add_argument('--feedback'); a.add_argument('--feedback2'); a.add_argument('--feedback3'); A=a.parse_args()
    ok=lambda p,t:p if p and pathlib.Path(p).is_file() else print(f'CẢNH BÁO: thiếu {p or t}, {t} giữ nguyên luật')
    g=ok(A.grades,'điểm Task 1'); v=[x for x in(ok(p,'phiếu Task 2') for p in A.votes) if x]; f=ok(A.feedback,'lời Task 3'); f2=ok(A.feedback2,'lời Task 3 đề nhiều câu'); f3=ok(A.feedback3,'lời Task 3 theo nhãn')
    if len(A.votes)!=2: print('CẢNH BÁO: không có phiếu Task 2, Task 2 giữ nguyên luật')
    for t,P in zip('123',best(A.root,A.sig,g,v,f,f2,f3)):
        d=pathlib.Path(A.out)/f'task{t}'; d.mkdir(parents=True,exist_ok=True); json.dump(P,open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
