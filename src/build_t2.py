"""Ứng viên Task 2 vòng 3: python src/build_t2.py ROOT SIG VOTES OUT
Đề một câu có lỗi dùng nhãn model (fuse2, tau 0.5 cố định); đề nhiều câu, bài sạch và bài lỗi biên dịch giữ nhãn luật."""
import json,pathlib,sys
from predict import predict
from fuse_rule import fuse2
def build(root,sig,votes,tau=.5):
    P=predict(root,sig); F=P[3]; Q={r['sample_id']:r for r in json.load(open(votes,encoding='utf-8'))}
    for p in P[1]:
        f=F[p['sample_id']]; o=p['output']
        if not f['multi']: o['taxonomy_error']=fuse2(o['taxonomy_error'],f,Q.get(p['sample_id'],{}),tau)
    return P[1]
if __name__=='__main__':
    root,sig,v,out=sys.argv[1:5]; d=pathlib.Path(out)/'task2'; d.mkdir(parents=True,exist_ok=True)
    json.dump(build(root,sig,v),open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
