"""Kiểm tiêu chí của bước đổi nhãn trên 32 mẫu: python src/map_report.py MAP.json"""
import json,sys
from build_t3 import build
from evaluate import f1s
R='data/sample_dataset';J=lambda p:json.load(open(p,encoding='utf-8'))
G={s['sample_id']:s['output']['taxonomy_error'] for s in J(R+'/task2_error_taxonomy.json')['samples']};M={r['sample_id']:r['votes'] for r in J(sys.argv[1])}
jac=lambda a,b:len(set(a)&set(b))/len(set(a)|set(b)) if a or b else 1
H=list(M);X={}
for n,m,t in(('luật','rule',.5),('map .4','map',.4),('map .5','map',.5),('map .6','map',.6)):
    X[n]={p['sample_id']:p['output']['taxonomy_error'] for p in build(R,'work/signals_train.json','work/gpu/v3_train.json',sys.argv[1],m,t)}
    f=f1s([G[i] for i in G],[X[n][i] for i in G]);print(f'{n:8s} macro {f[0]:.4f} micro {f[1]:.4f} jaccard {sum(jac(G[i],X[n][i]) for i in G)/len(G):.4f} | {len(H)} bài khó {sum(jac(G[i],X[n][i]) for i in H)/len(H):.4f}',{e:round(sum(jac(G[i],X[n][i]) for i in H if i.startswith(e))/sum(i.startswith(e) for i in H),3) for e in('EX01','EX02')})
for i in H: print(i,G[i],'|',X['luật'][i],'|',X['map .5'][i],{k[4:]:round(v,1) for k,v in M[i].items() if v})
