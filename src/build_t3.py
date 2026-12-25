"""Ghép Task 3 vòng 2. python src/build_t3.py ROOT SIG DIAG MAP OUT --labels rule|map
Phản hồi: đề một câu mức >= 2 dùng lời của model; đề nhiều câu, mức 1 và bài lỗi biên dịch giữ lời của luật.
Nhãn 'map' chỉ được dùng nếu qua tiêu chí đặt trước trên 32 mẫu (Jaccard 21 bài khó >= 0.6548 của luật)."""
import argparse,json,pathlib
from predict import predict,LAB
from fuse_rule import fuse3
from llm import leaks
J=lambda p:json.load(open(p,encoding='utf-8'))
def build(root,sig,diag,mp,labels,tau=.5):
    P1,P2,P3,F=predict(root,sig); Q={r['sample_id']:r for r in J(diag)}; M={r['sample_id']:r['votes'] for r in J(mp)} if mp else {}
    lv={s['sample_id']:int(s['input']['target_feedback_level'][6]) for s in J(pathlib.Path(root)/'task3_feedback.json')['samples']}
    for p in P3:
        i,o,f=p['sample_id'],p['output'],F[p['sample_id']]; q=Q.get(i,{})
        if labels=='map' and M.get(i) and o['taxonomy_error']:
            L=[l for l in LAB if M[i][l]>=tau]; o['taxonomy_error']=fuse3(o['taxonomy_error'],f,{'t3_labels':L}) if L else o['taxonomy_error']
        if not f['multi'] and lv[i]>=2 and q.get('feedback') and (lv[i]>=3 or not leaks(q['feedback'])): o['feedback']=q['feedback'].replace('`','').strip()
    return P3
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in('root','sig','diag','map','out'): a.add_argument(x)
    a.add_argument('--labels',choices=['rule','map'],default='rule'); A=a.parse_args(); P=build(A.root,A.sig,A.diag,A.map if A.labels=='map' else None,A.labels)
    d=pathlib.Path(A.out)/'task3'; d.mkdir(parents=True,exist_ok=True); json.dump(P,open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
