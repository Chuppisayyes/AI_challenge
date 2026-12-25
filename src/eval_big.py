"""So phiếu 27B, 284B và trung bình hai model trên 32 bài mẫu theo tiêu chí ghi trước ở COMPETITION_REVIEW.md (vòng 5).
python src/eval_big.py work/gpu/v8/mau.json"""
import json,statistics,sys,pathlib,tempfile
from predict import predict,LAB
from build_t2v import build
from build_t1 import build as bt1
from evaluate import f1s,qwk
from t3_labels import opts
J=lambda p:json.load(open(p,encoding='utf-8')); S='data/sample_dataset'; SIG='work/signals_train.json'
def avg(a,b):
    A={o['sample_id']:o for o in a}; B={o['sample_id']:o for o in b if o.get('votes')}
    return [dict(o,votes={l:(o['votes'][l]+B[i]['votes'][l])/2 for l in LAB} if o.get('votes') and i in B else (B[i]['votes'] if i in B else o.get('votes'))) for i,o in A.items()]
def tmp(rows): p=pathlib.Path(tempfile.mkdtemp())/'v.json'; p.write_text(json.dumps(rows),encoding='utf-8'); return str(p)
if __name__=='__main__':
    big=J(sys.argv[1]); t2=[o for o in big if o['task']=='t2']; old=J('work/gpu/v3_train.json')
    ids=[o['sample_id'] for o in old]; full={o['sample_id']:o for o in t2}; new=[full.get(i,dict(sample_id=i,votes=None)) for i in ids]
    G={s['sample_id']:s['output']['taxonomy_error'] for s in J(S+'/task2_error_taxonomy.json')['samples']}; A={s['sample_id']:s['output']['total_score'] for s in J(S+'/task1_grading.json')['samples']}
    H=[i for i in G if i in full]; E2=[i for i in H if i.startswith('EX02')]; print('bài khó',len(H),'EX02',len(E2))
    j=lambda a,b:len(set(a)&set(b))/len(set(a)|set(b)) if a or b else 1
    for n,V in(('27B',old),('284B',new),('TB hai model',avg(old,new))):
        p=tmp(V); Q={o['sample_id']:o['votes'] for o in V}; raw={i:[l for l in LAB if Q[i] and Q[i][l]>=.5] for i in H}
        print(f'\n{n}: riêng model tau .5 (21 bài khó) macro %.3f micro %.3f'%f1s([G[i] for i in H],[raw[i] for i in H])[:2],'| EX01 %.3f/%.3f'%f1s([G[i] for i in H if i not in E2],[raw[i] for i in H if i not in E2])[:2],'| EX02 %.3f/%.3f'%f1s([G[i] for i in E2],[raw[i] for i in E2])[:2])
        for m in 'abeg':
            X={x['sample_id']:x['output']['taxonomy_error'] for x in build(S,SIG,p,m)}; print('  T2',m,'32 mẫu %.3f/%.3f'%f1s([G[i] for i in G],[X[i] for i in G])[:2],'| EX02 khó %.3f/%.3f'%f1s([G[i] for i in E2],[X[i] for i in E2])[:2])
        O,_=opts(S,SIG,p); print('  T3 Jaccard 32 mẫu',{k:round(sum(j(G[i],X[i]) for i in G)/len(G),3) for k,X in O.items()})
    for n,f in(('27B','work/gpu/v6/mau.json'),('284B',sys.argv[1])):
        g=J(f); M={o['sample_id']:statistics.median(x['total_score'] for x in o['grades']) for o in g if o['task']=='t1' and o['grades']}; I=[i for i in M if i.startswith('EX02')]
        for w in(0,.5,1):
            t={x['sample_id']:x['output']['total_score'] for x in bt1(S,SIG,f,w)}; I2=[i for i in A if i.startswith('EX02')]; print('T1',n,'w',w,'EX02 QWK %.4f'%qwk([A[i] for i in I2],[t[i] for i in I2]))
        print('   GV/model',[(i[-4:],A[i],M[i]) for i in I])
