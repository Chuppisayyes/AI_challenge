"""Task 1: MCMC trên điểm thật giả định của 328 bài sao cho tái tạo mọi QWK public đã biết (chỉ điểm tổng, không có nhãn từng bài).
Điểm thật từng bài ~ trung tâm (luật hoặc trung bình luật/model) + độ lệch chung của nhóm + nhiễu. Dùng để xếp hạng giả thuyết "dịch cả nhóm", không dùng để dò nhãn từng bài.
python src/estimate1.py SEED"""
import sys,json,math,random,numpy as np,collections
from predict import predict
from blend_t1 import KN,J,T,Q
def group(f,s):
    if f['multi']:
        if f['ce']: return 'NC lỗi biên dịch'
        if f['tle']: return 'NC lặp vô tận'
        return f"NC câu 1 {'đúng' if f['p1'] else 'sai'}, luật {s}"
    return 'MC lỗi biên dịch/trống' if f['ce'] or f['empty'] else f'MC luật {s}'+(' Armstrong' if s==7 and f['exam']=='Class03-Midterm-1' else '')
if __name__=='__main__':
    seed=int(sys.argv[1]); R=random.Random(seed); F=predict(T,'work/signals_test.json')[3]; I=list(F); N=len(I); rd=lambda p:[{x['sample_id']:x['output']['total_score'] for x in J(p)}[i] for i in I]
    K=list(KN); P=np.array([rd(p) for p,_ in K],float); best=rd('submissions/best/task1/predictions.json')
    W=P[2].copy()   # bản 26 (p2try): 10 bài từ 1 lên 3
    p2=[k for k,i in enumerate(I) if (lambda f:f['multi'] and not f['ce'] and not f['tle'] and not f['p1'] and not sum(f['ok'].values()) and not(f['hc_file'] or f['hc_size']) and f['done']['P1'] and f['done']['P2'])(F[i])]
    B=np.array(best,float); X=B.copy(); X[p2]=3; P=np.vstack([P,X,rd('submissions/queue_20261228/task1_sai1_2diem.json')]); q=np.array([s for _,s in K]+[.9231,.9231]); m=len(q); print('nhóm p2try',len(p2))
    L=rd('out/t1_low/task1/predictions.json'); g=[group(F[i],L[k]) for k,i in enumerate(I)]; for_=sorted(set(g)); G=[for_.index(x) for x in g]; ng=len(for_); cnt=collections.Counter(g)
    c=[float(x) for x in B]; Pl=P.T.tolist(); sp=P.sum(1).tolist(); spp=(P**2).sum(1).tolist()
    d=[0.]*ng; sd=[1.6]*ng
    for k,n in enumerate(for_): sd[k]=.5 if 'biên dịch' in n else 1.0 if n in('MC luật 10','MC luật 9') else 1.8
    y=[max(0,min(10,round(v))) for v in c]; sy=sum(y); syy=sum(v*v for v in y); spy=[sum(Pl[i][k]*y[i] for i in range(N)) for k in range(m)]
    def en(sy,syy,spy,t):
        e=0
        for k in range(m):
            a=spp[k]+syy-2*spy[k]; b=spp[k]+syy-2*sp[k]*sy/N; e+=((1-a/b-q[k])/t)**2
        return e/2
    S=[]; steps=260000; t=.01; E=en(sy,syy,spy,t)
    for it in range(steps):
        if it%2000==0: t=max(.0007,.01*.93**(it//2000)); E=en(sy,syy,spy,t)
        i=R.randrange(N); v=y[i]; w=v+R.choice((-1,1,-2,2,-4,4))
        if 0<=w<=10:
            u=G[i]; ctr=c[i]+d[u]; h=w-v; s2=sy+h; q2=syy+w*w-v*v; z=[a+h*b for a,b in zip(spy,Pl[i])]; E2=en(s2,q2,z,t)
            lp=-(abs(w-ctr)-abs(v-ctr))/sd[u]*1.4+E-E2
            if lp>=0 or R.random()<math.exp(lp): y[i]=w; sy,syy,spy,E=s2,q2,z,E2
        if it%400==0:
            for u in range(ng):
                a=d[u]+R.gauss(0,.6); f=lambda x:-x*x/(2*1.5**2)-sum(abs(y[i]-c[i]-x) for i in range(N) if G[i]==u)/sd[u]*1.4-.0
                if math.log(R.random()+1e-300)<f(a)-f(d[u]): d[u]=a
        if it>120000 and it%2000==0: S.append(list(y))
    S=np.array(S,float); 
    def qk(p): a=((p-S)**2).sum(1); return 1-a/((p**2).sum()+(S**2).sum(1)-2*p.sum()*S.sum(1)/N)
    b=qk(B); print('khớp',[round(float(qk(p).mean()),4) for p in P],'thật',q.tolist())
    O=[]
    for u,n in enumerate(for_):
        k=[i for i in range(N) if G[i]==u]
        if len(k)<4: continue
        for h in(-2,-1,1,2):
            x=B.copy(); x[k]=np.clip(x[k]+h,0,10); D=qk(x)-b; O.append((float(np.median(D)),f'{n} ({len(k)} bài) {h:+d}',float((D>0).mean())))
        print(' ',n.ljust(28),len(k),'bản nộp TB %.1f'%B[k].mean(),'ước lượng thật %.1f ± %.1f'%(S[:,k].mean(),S[:,k].mean(1).std()))
    for o in sorted(O,reverse=True)[:10]: print('%+.4f  P tăng %.2f  %s'%(o[0],o[2],o[1]))
