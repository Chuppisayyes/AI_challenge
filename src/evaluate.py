import json,sys,pathlib,collections
import numpy as np
from predict import LAB,D
def qwk(a,b,n=11):
    O=np.zeros((n,n)); 
    for x,y in zip(a,b): O[x,y]+=1
    W=np.array([[(i-j)**2 for j in range(n)] for i in range(n)])/(n-1)**2; E=np.outer(O.sum(1),O.sum(0))/O.sum()
    return 1-(W*O).sum()/(W*E).sum()
def f1s(G,P):
    r={}; T=[0,0,0]
    for l in LAB:
        tp=sum(l in g and l in p for g,p in zip(G,P)); fp=sum(l not in g and l in p for g,p in zip(G,P)); fn=sum(l in g and l not in p for g,p in zip(G,P))
        r[l]=(2*tp/max(1,2*tp+fp+fn),tp,fp,fn); T=[T[0]+tp,T[1]+fp,T[2]+fn]
    return sum(v[0] for v in r.values())/len(LAB),2*T[0]/max(1,2*T[0]+T[1]+T[2]),r
if __name__=='__main__':
    root,pd=map(pathlib.Path,sys.argv[1:3]); g=lambda n:{s['sample_id']:s['output'] for s in json.load(open(root/n,encoding='utf-8'))['samples']}; p=lambda n:{s['sample_id']:s['output'] for s in json.load(open(pd/f'task{n}/predictions.json',encoding='utf-8'))}
    G,Q=g('task1_grading.json'),p(1); a=[G[i]['total_score'] for i in G]; b=[Q[i]['total_score'] for i in G]
    print('T1 QWK',round(qwk(a,b),4),'MAE',np.mean(np.abs(np.array(a)-b)),{d:round(np.mean([G[i]['rubric'][d]==Q[i]['rubric'][d] for i in G]),3) for d in D}); print([(i,x,y) for i,x,y in zip(G,a,b) if x!=y])
    G,Q=g('task2_error_taxonomy.json'),p(2); m=f1s([G[i]['taxonomy_error'] for i in G],[Q[i]['taxonomy_error'] for i in G]); print('T2 macro %.4f micro %.4f'%m[:2]); print(m[2])
    Q=p(3); Z=g('task3_feedback.json'); J=[len(set(G[i]['taxonomy_error'])&set(Q[i]['taxonomy_error']))/len(set(G[i]['taxonomy_error'])|set(Q[i]['taxonomy_error'])) if G[i]['taxonomy_error'] or Q[i]['taxonomy_error'] else 1 for i in G]; print('T3 Jaccard nhãn',np.mean(J))
    if len(sys.argv)>3:
        for i in G: print(i,G[i]['taxonomy_error'],'|',Q[i]['taxonomy_error'],'\n   GV:',Z[i]['feedback'][:160],'\n   MÁY:',Q[i]['feedback'][:220])
