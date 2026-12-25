import sys,json;sys.path.insert(0,'src')
from build_t2v import build;from predict import *;from evaluate import qwk
J=lambda p:json.load(open(p,encoding='utf-8'));S='data/sample_dataset';T='data/public_test_release'
G={s['sample_id']:s['output']['taxonomy_error'] for s in J(S+'/task2_error_taxonomy.json')['samples']}
A={s['sample_id']:s['output']['total_score'] for s in J(S+'/task1_grading.json')['samples']}
def opts(root,sig,votes):
    P=predict(root,sig);F=P[3];V={r['sample_id']:r['votes'] for r in J(votes)};T3={p['sample_id']:p['output']['taxonomy_error'] for p in P[2]};O={'rule':T3}
    B={m:{p['sample_id']:p['output']['taxonomy_error'] for p in build(root,sig,votes,m)} for m in 'aeg'}
    use=lambda i:not F[i]['multi'] and not F[i]['ce'] and not F[i].get('commented') and V.get(i) and T3[i] and T3[i]!=[IO]
    def cap(L,v,k): r=sorted(L,key=lambda l:-v[l])[:k]; return [l for l in LAB if l in r]
    O['g']={i:B['g'][i] if use(i) else T3[i] for i in T3}
    O['giao']={i:([l for l in T3[i] if V[i][l]>=.5 or l==IO] or T3[i]) if use(i) else T3[i] for i in T3}
    O['rule+top1']={i:[l for l in LAB if l in T3[i] or l==max(LAB,key=lambda x:V[i][x])] if use(i) else T3[i] for i in T3}
    O['model>=.5']={i:([l for l in LAB if V[i][l]>=.5] or T3[i]) if use(i) else T3[i] for i in T3}
    O['model top2']={i:(cap([l for l in LAB if V[i][l]>=.4],V[i],2) or T3[i]) if use(i) else T3[i] for i in T3}
    return O,P
if __name__=='__main__':
    O,P=opts(S,'work/signals_train.json','work/gpu/v3_train.json');Q,_=opts(T,'work/signals_test.json','work/gpu/v6_t2_sach_luat.json')
    p={x['sample_id']:x['output']['total_score'] for x in P[0]};print('Task 1 mẫu QWK %.4f'%qwk([A[i] for i in A],[p[i] for i in A]))
    j=lambda a,b:len(set(a)&set(b))/len(set(a)|set(b)) if a or b else 1
    f=lambda a,b:2*len(set(a)&set(b))/(len(a)+len(b)) if a or b else 1
    for n,X in O.items():
        I=[i for i in G if i[:4]=='EX02'];print(n.ljust(11),'EX02 Jaccard %.3f F1 %.3f trùng khít %d/17 | 32 mẫu J %.3f'%(sum(j(G[i],X[i]) for i in I)/17,sum(f(G[i],X[i]) for i in I)/17,sum(set(G[i])==set(X[i]) for i in I),sum(j(G[i],X[i]) for i in G)/32),'| public đổi',sum(Q[n][i]!=Q['rule'][i] for i in Q[n]),'TB nhãn %.2f'%(sum(map(len,Q[n].values()))/328))
