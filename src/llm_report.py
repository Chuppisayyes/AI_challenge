"""So sánh nhãn luật và nhãn LLM trên 32 mẫu: python src/llm_report.py work/gpu/v3_train.json
Bài mẫu đã dùng để viết luật nên phía luật có lợi thế; ngưỡng tau báo cả dải, không chọn điểm cao nhất."""
import json,sys,random
from predict import predict,LAB
from evaluate import f1s
from fuse_rule import fuse2,fuse3
J=lambda p:json.load(open(p,encoding='utf-8'))
R='data/sample_dataset';P1,P2,P3,F=predict(R,'work/signals_train.json');Q={r['sample_id']:r for r in J(sys.argv[1])}
G={s['sample_id']:s['output']['taxonomy_error'] for s in J(R+'/task2_error_taxonomy.json')['samples']};I=list(G)
jac=lambda a,b:len(set(a)&set(b))/len(set(a)|set(b)) if a or b else 1
use=[i for i in I if Q[i]['votes']];b2={p['sample_id']:p['output']['taxonomy_error'] for p in P2};b3={p['sample_id']:p['output']['taxonomy_error'] for p in P3}
def show(n,L): m=f1s([G[i] for i in I],[L[i] for i in I]);print(f"{n:22s} macro {m[0]:.4f} micro {m[1]:.4f} jaccard {sum(jac(G[i],L[i]) for i in I)/len(I):.4f} | {len(use)} bài khó: {sum(jac(G[i],L[i]) for i in use)/len(use):.4f}")
show('luật task2',b2);show('luật task3',b3)
for t in(.3,.4,.5,.6,.8): show(f'LLM votes tau {t}',{i:fuse2(b2[i],F[i],Q[i],t) for i in I})
show('LLM task3',{i:fuse3(b3[i],F[i],Q[i]) for i in I})
show('hợp luật3+LLM3',{i:[l for l in LAB if l in set(b3[i])|set(fuse3(b3[i],F[i],Q[i]))] for i in I})
d=[jac(G[i],fuse3(b3[i],F[i],Q[i]))-jac(G[i],b3[i]) for i in I];r=random.Random(0);B=sorted(sum(r.choices(d,k=len(d)))/len(d) for _ in range(2000));print('LLM3 - luật3: %.4f, CI90 [%.4f, %.4f]'%(sum(d)/len(d),B[100],B[1900]))
