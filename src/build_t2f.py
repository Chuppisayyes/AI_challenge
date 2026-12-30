"""Task 2 vòng 7: lọc nhãn của bản tốt nhất. python src/build_t2f.py BASE.json OUT.json --parts A B C [--votes F F]
A: đề nhiều câu không gán mảng/chuỗi chỉ vì crash. B: đề một câu bỏ vòng lặp/thuật toán/logic khi không model nào >= 40% phiếu. C: như B cho mảng/chuỗi."""
import argparse,json,pathlib
from predict import predict,LG,LP,AR,AL
J=lambda p:json.load(open(p,encoding='utf-8'))
def filt(P,F,votes,parts,tau=.4):
    V=[{r['sample_id']:r.get('votes') for r in J(v)} for v in votes]; n=0
    drop=({LP,AL,LG} if 'B' in parts else set())|({AR} if 'C' in parts else set())
    for p in P:
        i=p['sample_id']; L=p['output']['taxonomy_error']; v=[x[i] for x in V if x.get(i)]
        if F[i]['multi']: K=[l for l in L if not('A' in parts and l==AR and len(L)>1)]
        else: K=[l for l in L if l not in drop or len(v)<2 or max(x[l] for x in v)>=tau]
        n+=K!=L; p['output']['taxonomy_error']=K or L
    return P,n
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('base'); a.add_argument('out'); a.add_argument('--parts',nargs='+',required=True); a.add_argument('--votes',nargs=2,default=['work/best_public/t2_27b.json','work/best_public/t2_motcau.json']); a.add_argument('--root',default='data/public_test_release'); a.add_argument('--sig',default='work/signals_test.json'); A=a.parse_args()
    P,n=filt(J(A.base),predict(A.root,A.sig)[3],A.votes,A.parts); pathlib.Path(A.out).parent.mkdir(parents=True,exist_ok=True); json.dump(P,open(A.out,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print(A.parts,'đổi',n,'bài')
