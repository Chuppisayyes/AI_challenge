"""Các biến thể ghép nhãn Task 2 cho đề một câu có lỗi (đề nhiều câu, lỗi biên dịch, bài sạch luôn giữ luật).
a: nhãn model (đa số phiếu)  b: đồng thuận (nhãn luật có >= 20% phiếu, hoặc nhãn model >= 80%)  c: hợp luật và model >= 80%
d: luật bỏ hai nhãn không có căn cứ trong mẫu (mảng/chuỗi, edge case).
e: luật giữ nguyên biên dịch, nhập/xuất, hard-code, logic, hàm, vòng lặp; mảng/chuỗi, edge case, thuật toán chỉ giữ khi model có >= 20% phiếu; thêm nhãn model >= 80%.
g: như e nhưng chỉ giữ tối đa 2 nhãn, ưu tiên nhãn cố định của luật rồi tới số phiếu model.   python src/build_t2v.py ROOT SIG VOTES OUT MODE"""
import json,pathlib,sys
from predict import predict,LAB,CE,IO,HC,AR,ED,AL
from fuse_rule import fuse2
FIX=(CE,IO,HC)
def build(root,sig,votes,mode):
    P=predict(root,sig);F=P[3];Q={r['sample_id']:r for r in json.load(open(votes,encoding='utf-8'))}
    for p in P[1]:
        i=p['sample_id'];f=F[i];o=p['output'];R=o['taxonomy_error'];v=(Q.get(i) or {}).get('votes')
        if mode=='rule' or f['multi'] or not v or f['ce'] or f.get('commented') or not R: continue
        new=lambda l:l not in FIX and v[l]>=.8
        L={'g':(e:=lambda:[l for l in LAB if (l in R and (l not in(AR,ED,AL) or v[l]>=.2)) or new(l)]),'a':lambda:fuse2(R,f,Q[i],.5),'b':lambda:[l for l in LAB if (l in R and (l in FIX or v[l]>=.2)) or new(l)],'c':lambda:[l for l in LAB if l in R or new(l)],'e':e,'d':lambda:[l for l in R if l not in(AR,ED)]}[mode]()
        L=L or R
        if mode=='g': k=sorted(L,key=lambda l:(l not in FIX,-v[l]))[:2]; L=[l for l in LAB if l in k]
        o['taxonomy_error']=L
    return P[1]
if __name__=='__main__':
    root,sig,v,out,mode=sys.argv[1:6]; d=pathlib.Path(out)/'task2'; d.mkdir(parents=True,exist_ok=True)
    json.dump(build(root,sig,v,mode),open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
