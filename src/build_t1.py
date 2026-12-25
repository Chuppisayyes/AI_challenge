"""Ứng viên Task 1 vòng 4: gộp điểm luật và điểm model (trung vị 3 lần chấm) cho đề một câu; phần khác giữ luật.
python src/build_t1.py ROOT SIG GRADES.json OUT --w 0.5   (w = trọng số của model; w=1 là lấy hẳn model)"""
import argparse,json,math,pathlib,statistics
from predict import predict,D
CAP=dict(zip(D,(1,1,4,2,1,1)))
def fit(total,base):
    """Chỉnh rubric cho khớp tổng: ưu tiên logic, edge_case rồi các chiều nhị phân; không bao giờ đụng compilable."""
    r=dict(base)
    for d in('logic','edge_case','io_format','complexity','code_quality'):
        x=total-sum(r.values()); r[d]=max(0,min(CAP[d],r[d]+x))
    assert sum(r.values())==total,(total,base); return r
def build(root,sig,grades,w):
    P=predict(root,sig); M={o['sample_id']:o['grades'] for o in json.load(open(grades,encoding='utf-8')) if o['task']=='t1' and o['grades']}
    for p in P[0]:
        i,o=p['sample_id'],p['output']
        if P[3][i]['multi'] or i not in M: continue
        m=statistics.median(g['total_score'] for g in M[i]); t=max(1,math.floor(w*m+(1-w)*o['total_score']+.5))
        if t==o['total_score']: continue
        near=min([o['rubric']]+[g['rubric'] for g in M[i] if g['rubric']['compilable']],key=lambda r:abs(sum(r.values())-t)); o['rubric']=fit(t,near); o['total_score']=t
    return P[0]
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in('root','sig','grades','out'): a.add_argument(x)
    a.add_argument('--w',type=float,default=.5); A=a.parse_args(); d=pathlib.Path(A.out)/'task1'; d.mkdir(parents=True,exist_ok=True)
    json.dump(build(A.root,A.sig,A.grades,A.w),open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
