"""Ghép bản tốt nhất của cả ba task từ tín hiệu harness và đầu ra model đã lưu. Tất định, chạy CPU vài giây.
Task 1: đề một câu có lỗi = trung bình luật và trung vị điểm model lớn. Task 2: luật + nhãn cả hai model >= 60% phiếu (đề một câu).
Task 3: nhãn luật, lời của model cho đề một câu mức >= 2. Thiếu file model nào thì phần đó giữ luật và in cảnh báo.
python src/build_best.py ROOT SIG OUT [--grades F] [--votes F F] [--feedback F]"""
import argparse,json,pathlib
from predict import predict,LAB
from build_t1 import build as build1
from build_t3 import build as build3
J=lambda p:json.load(open(p,encoding='utf-8'))
def best(root,sig,grades=None,votes=(),feedback=None,tau=.6,w=.5):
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
    return P1,P2,P3
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('root'); a.add_argument('sig'); a.add_argument('out'); a.add_argument('--grades'); a.add_argument('--votes',nargs=2,default=[]); a.add_argument('--feedback'); A=a.parse_args()
    ok=lambda p,t:p if p and pathlib.Path(p).is_file() else print(f'CẢNH BÁO: thiếu {p or t}, {t} giữ nguyên luật')
    g=ok(A.grades,'điểm Task 1'); v=[x for x in(ok(p,'phiếu Task 2') for p in A.votes) if x]; f=ok(A.feedback,'lời Task 3')
    if len(A.votes)!=2: print('CẢNH BÁO: không có phiếu Task 2, Task 2 giữ nguyên luật')
    for t,P in zip('123',best(A.root,A.sig,g,v,f)):
        d=pathlib.Path(A.out)/f'task{t}'; d.mkdir(parents=True,exist_ok=True); json.dump(P,open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
