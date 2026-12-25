"""Phân tích lệch nhãn Task 2 trên 32 bài mẫu (LLM luôn chấm kiểu bỏ chính nó). python src/label_errors.py"""
import json,collections as C
from predict import predict,LAB
J=lambda p:json.load(open(p,encoding='utf-8')); S='data/sample_dataset'
def data():
    P=predict(S,'work/signals_train.json'); G={s['sample_id']:set(s['output']['taxonomy_error']) for s in J(S+'/task2_error_taxonomy.json')['samples']}
    V={'27B':{o['sample_id']:o['votes'] for o in J('work/gpu/v3_train.json') if o.get('votes')},'284B':{o['sample_id']:o['votes'] for o in J('work/gpu/v8/mau.json') if o['task']=='t2' and o['votes']}}
    X={'luật':{p['sample_id']:set(p['output']['taxonomy_error']) for p in P[1]}}
    for n,v in V.items(): X[n]={i:{l for l in LAB if v[i][l]>=.5} if i in v else X['luật'][i] for i in G}
    return G,X,V,P[3]
if __name__=='__main__':
    G,X,V,F=data(); sh=lambda l:l[4:]
    H=[i for i in G if i in V['27B'] and i in V['284B']]; print('bài có phiếu cả hai model:',len(H),'| nhãn/bài GV %.2f'%(sum(len(G[i]) for i in H)/len(H)),{n:round(sum(len(x[i]) for i in H)/len(H),2) for n,x in X.items()})
    print('nhãn'.ljust(12),'GV','| '.join(f' {n}: đúng/thừa/sót' for n in X))
    for l in LAB: print(sh(l).ljust(12),sum(l in G[i] for i in H),' | '.join('%7d/%d/%d'%(sum(l in x[i] and l in G[i] for i in H),sum(l in x[i] and l not in G[i] for i in H),sum(l not in x[i] and l in G[i] for i in H)) for x in X.values()))
    for n,x in X.items():
        c=C.Counter((sh(a),sh(b)) for i in H for a in G[i]-x[i] for b in x[i]-G[i]); print('\n',n,'GV gán A mà mình gán B:',c.most_common(8))
    print('\nnhãn cả luật và 2 model cùng thừa:',C.Counter(sh(l) for i in H for l in LAB if l not in G[i] and all(l in x[i] for x in X.values())).most_common(),'| cùng sót:',C.Counter(sh(l) for i in H for l in G[i] if all(l not in x[i] for x in X.values())).most_common())
    for i in H: print(i,'GV',sorted(map(sh,G[i])),*[f'| {n} {sorted(map(sh,x[i]))}' for n,x in X.items()])
