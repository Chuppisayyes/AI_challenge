"""Ước lượng điểm public của các bản chờ nộp bằng mô phỏng có điều kiện (ABC).
Nhãn thật giả định = trộn ý kiến luật / 27B / 284B + nhiễu, chỉ giữ mô phỏng tái tạo được điểm THẬT của 3 bản đã nộp mỗi task.
Không dùng nhãn thật nào của public. python src/estimate.py t1|t2 [seed]"""
import sys,json,time,numpy as np
from predict import LAB,predict
J=lambda p:json.load(open(p,encoding='utf-8')); T='data/public_test_release'; Q='submissions/queue_20261226/'
def run(kind,seed=0,sec=45):
    R=np.random.default_rng(seed); F=predict(T,'work/signals_test.json')[3]; I=list(F); N=len(I); ix={i:k for k,i in enumerate(I)}
    if kind=='t1':
        rd=lambda p:np.array([{x['sample_id']:x['output']['total_score'] for x in J(p)}[i] for i in I])
        known=[('out/t1_old/task1/predictions.json',.9074),('out/t1_wa7/task1/predictions.json',.8776),('out/t1_low/task1/predictions.json',.9174)]; cand=['task1_1_trungbinh284b','task1_2_gop2model','task1_3_trungbinh27b','task1_4_model27b_duphong']
        opin=[{o['sample_id']:[g['total_score'] for g in o['grades']] for o in J(p) if o['grades']} for p in('work/gpu/v6/t1_motcau.json','work/gpu/v8/t1_motcau.json')]
        P=np.array([rd(p) for p,_ in known]+[rd(Q+c+'.json') for c in cand]); base=P[2]; m=np.array([F[i]['multi'] for i in I]); pool=[base[m==v] for v in(False,True)]
        Z=[np.array([o.get(i,[base[k]]) [0:3]+[o.get(i,[base[k]])[-1]]*(3-len(o.get(i,[base[k]])[0:3])) for k,i in enumerate(I)]) for o in opin]
        def score(y):
            v=((P-y)**2).mean(1); return 1-v/(P.var(1)+y.var()+(P.mean(1)-y.mean())**2)
        def truth():
            w=R.dirichlet([1,1,1]); s=R.choice(3,N,p=w); c=R.integers(0,3,N); y=np.where(s==0,base,np.where(s==1,Z[0][np.arange(N),c],Z[1][np.arange(N),c]))
            e=R.uniform(0,.12); j=R.uniform(0,.5); z=R.random(N)<e; y=np.where(z,np.where(m,R.choice(pool[1],N),R.choice(pool[0],N)),y); return np.clip(y+(R.random(N)<j)*R.integers(-1,2,N),0,10),w
        tol=.006
    else:
        def rd(p): 
            d={x['sample_id']:x['output']['taxonomy_error'] for x in J(p)}; return np.array([[l in d[i] for l in LAB] for i in I])
        known=[('submissions/baseline_20261225/task2/predictions.json',.3409),('submissions/ft_trial_20261225/predictions.json',.2826),('submissions/calibrated_20261225/task2_predictions.json',.3151)]
        cand=['task2_1_luatloc','task2_2_toida2nhan','task2_3_dongthuan','task2_4_model_duphong','task2_5_luatgon_duphong']; P=np.array([rd(p) for p,_ in known]+[rd(Q+c+'.json') for c in cand]); base=P[0]
        Z=[base.astype(float).copy() for _ in range(2)]
        for z,p in zip(Z,('work/gpu/v6_t2_sach_luat.json','work/gpu/v8/t2_motcau.json')):
            for o in J(p):
                if o.get('votes'): z[ix[o['sample_id']]]=[o['votes'][l] for l in LAB]
        G=[s['output']['taxonomy_error'] for s in J('data/sample_dataset/task2_error_taxonomy.json')['samples']]; prior=np.array([sum(l in g for g in G)+.5 for l in LAB])/len(G); err=base.any(1); ce=base[:,0]
        def score(y):
            tp=(P&y).sum(1); return (2*tp/np.maximum(1,P.sum(1)+y.sum(0))).mean(1)
        def truth():
            w=R.dirichlet([1,1,1]); s=R.choice(3,N,p=w)[:,None]; y=np.where(s==0,base,np.where(s==1,R.random((N,10))<Z[0],R.random((N,10))<Z[1])); d=R.uniform(0,.7); a=R.uniform(0,1.5)*prior*R.gamma(2,.5,10); c=R.uniform(0,.4)
            y=y&~((R.random((N,10))<d)&~(ce[:,None]&(np.arange(10)==0))); add=R.random((N,10))<a; add[:,0]=False; return y|(add&(err|(R.random(N)<c))[:,None]),w
        tol=.012
    K=np.array([s for _,s in known]); keep=[]; W=[]; n=0; t=time.time()
    while time.time()-t<sec:
        y,w=truth(); s=score(y); n+=1
        if np.abs(s[:3]-K).max()<tol: keep.append(s); W.append(w)
    return known,cand,np.array(keep),np.array(W),n
if __name__=='__main__':
    kind=sys.argv[1]; known,cand,S,W,n=run(kind,int(sys.argv[2]) if len(sys.argv)>2 else 0); best=known[{'t1':2,'t2':0}[kind]][1]; bi={'t1':2,'t2':0}[kind]; th={'t1':(.9438,.9462),'t2':(.4337,.4670)}[kind]
    print(kind,n,'mô phỏng, giữ',len(S),'| trọng số TB luật/27B/284B',W.mean(0).round(2) if len(W) else '')
    if len(S)<30: print('quá ít'); sys.exit()
    D=S[:,3:]-S[:,bi:bi+1]+best; print('điểm mô phỏng 3 bản đã nộp',S[:,:3].mean(0).round(4))
    for k,c in enumerate(cand): print(c.ljust(28),'TV %.4f | 80%%: %.4f - %.4f | P(tăng) %.2f | P(hạng 2) %.2f P(hạng 1) %.2f'%(np.median(D[:,k]),*np.quantile(D[:,k],[.1,.9]),(D[:,k]>best).mean(),(D[:,k]>=th[0]).mean(),(D[:,k]>=th[1]).mean()))
    print('bản tốt nhất trong hàng: TV %.4f P(tăng) %.2f P(hạng 2) %.2f'%(np.median(D.max(1)),(D.max(1)>best).mean(),(D.max(1)>=th[0]).mean()))
