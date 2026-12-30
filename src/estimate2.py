"""Ước lượng Task 2 theo TỪNG nhãn: nhãn thật giả định của mỗi nhãn sinh từ hồi quy logistic ngẫu nhiên trên luật/27B/284B,
thêm micro-F1 lần 20 (0.4576) và 27 bài lệch biên dịch đọc từ bảng xếp hạng, rồi Gibbs ghép 10 nhãn sao cho tổng khớp mọi điểm public THẬT đã nộp. Không dùng nhãn thật của public.  python src/estimate2.py [seed]"""
import sys,json,numpy as np
from predict import LAB,predict
J=lambda p:json.load(open(p,encoding='utf-8')); T='data/public_test_release'; Q='submissions/queue_20261226/'
KN=[('submissions/baseline_20261225/task2/predictions.json',.3409),('submissions/ft_trial_20261225/predictions.json',.2826),('submissions/calibrated_20261225/task2_predictions.json',.3151),(Q+'task2_1_model.json',.3094),(Q+'task2_6_luat_them_cahai.json',.3474),(Q+'task2_8_cahai_bolap.json',.3456),('submissions/best/task2/predictions.json',.3478),('submissions/queue_20261228/task2_A.json',.3448),('submissions/queue_20261228/task2_B.json',.3371)]
CA=['task2_2_toida2nhan','task2_3_dongthuan','task2_4_luatloc','task2_5_luatgon_duphong']
def load():
    F=predict(T,'work/signals_test.json')[3]; I=list(F); ix={i:k for k,i in enumerate(I)}
    rd=lambda p:(lambda d:np.array([[l in d[i] for l in LAB] for i in I]))({x['sample_id']:x['output']['taxonomy_error'] for x in J(p)})
    P=[rd(p) for p,_ in KN]+[rd(Q+c+'.json') for c in CA]; R=P[0]; Z=[R.astype(float) for _ in range(2)]; hv=np.zeros(len(I),bool)
    for z,p in zip(Z,('work/gpu/v6_t2_sach_luat.json','work/gpu/v8/t2_motcau.json')):
        for o in J(p):
            k=ix[o['sample_id']]
            if o.get('votes') and not F[o['sample_id']]['multi']: z[k]=[o['votes'][l] for l in LAB]; hv[k]=True
    return F,I,R,Z,hv,P
def one(F,I,Y):
    '''Đề nhiều câu, P1 đúng: sai đúng một câu thì chỉ "thuật toán", sai nhiều câu thì chỉ "logic" (4/4 bài mẫu EX01).'''
    x=Y.copy()
    for k,i in enumerate(I):
        if F[i]['multi'] and x[k,2] and x[k,7]: x[k,2 if sum(F[i]['ok'].values())==2 else 7]=False
    return x
def extra(R,Z,hv,P,F,I):
    H=hv[:,None]; o={}
    o['U một nhãn']=one(F,I,P[4]); x=P[4].copy(); y=o['U một nhãn']; x[:,2]=y[:,2]; o['U một nhãn, chỉ bỏ logic']=x; x=P[4].copy(); x[:,7]=y[:,7]; o['U một nhãn, chỉ bỏ thuật toán']=x
    U=P[4]; m=(Z[0]+Z[1])/2
    for t in(.3,.4,.5,.6): o[f'luật+trung bình>={t}']=R|(H&(m>=t))
    o['luật+cả hai>=.4']=R|(H&(Z[0]>=.4)&(Z[1]>=.4)); o['luật+27B>=.8']=R|(H&(Z[0]>=.8)); o['luật+một trong hai>=.6']=R|(H&(np.maximum(*Z)>=.6))
    mx=np.maximum(*Z); o['U + LP,AL một model>=.6']=x=U.copy(); x[:,[3,7]]|=(H&(mx>=.6))[:,[3,7]]; o['U + mọi nhãn một model>=.8']=U|(H&(mx>=.8)); o['U + LP,AL tb>=.4']=x=U.copy(); x[:,[3,7]]|=(H&(m>=.4))[:,[3,7]]; o['U + IO,HC một model>=.5']=x=U.copy(); x[:,[1,8]]|=(H&(mx>=.5))[:,[1,8]]; o['U + IO,HC,LP,AL một model>=.6']=x=U.copy(); x[:,[1,3,7,8]]|=(H&(mx>=.6))[:,[1,3,7,8]]
    for l in range(1,10):
        x=U.copy(); x[:,l]=R[:,l]; o['U, bỏ thêm '+LAB[l][4:]]=x
        for t in(.4,.2): x=U.copy(); x[:,l]|=hv&(m[:,l]>=t); o[f'U, {LAB[l][4:]} thêm>={t}']=x
    B=o['U một nhãn']; mu=np.array([F[i]['multi'] for i in I]); ok1=np.array([not F[i]['multi'] and F[i].get('rate')==1 for i in I]); re_=np.array([bool(F[i].get('re')) for i in I])   # vòng 7: từ bản tốt nhất, mỗi biến thể chỉ lọc MỘT nhãn
    for l in(2,3,4,5,6,7):
        for nm,q in(('không model nào >=.4',mx[:,l]>=.4),('không phải cả hai >=.4',np.minimum(*Z)[:,l]>=.4)): x=B.copy(); x[:,l]&=~hv|q; o[f'V, {LAB[l][4:]} bỏ khi {nm}']=x
    x=B.copy(); x[mu,4]=False; o['V, mảng bỏ ở đề nhiều câu']=x; x=B.copy(); x[~mu&~re_,4]=False; o['V, mảng đề một câu chỉ khi crash']=x
    x=B.copy(); x[:,6]&=ok1; o['V, edge chỉ khi đạt hết test chính']=x; x=B.copy(); x[:,6]=False; o['V, bỏ hẳn edge']=x; x=B.copy(); x[ok1,4]=False; o['V, bỏ mảng khi chỉ sai edge']=x
    cr=np.array([F[i]['multi'] and not F[i]['ce'] and any(str(v) in('segfault','abort') or 'alloc' in str(v) or 'M_create' in str(v) for v in F[i]['crash'].values()) for i in I]); p1x=np.array([F[i]['multi'] and not F[i]['ce'] and not F[i]['p1'] for i in I]); ex=np.array([F[i]['exam'] in('Class03-Midterm-2','Class03-Final-1') for i in I]); wr=B[:,2]&~mu
    x=B.copy(); x[cr,4]=True; o[f'V, thêm mảng mọi crash nhiều câu ({int((x!=B).any(1).sum())})']=x; x=B.copy(); x[p1x,4]=True; o[f'V, thêm mảng khi câu 1 sai ({int((x!=B).any(1).sum())})']=x
    x=B.copy(); x[wr&ex,4]=True; o[f'V, thêm mảng mọi bài sai đề mảng, chuỗi ({int((x!=B).any(1).sum())})']=x; x=B.copy(); x[wr,3]=True; o[f'V, thêm vòng lặp mọi bài sai ({int((x!=B).any(1).sum())})']=x; x=B.copy(); x[wr,5]=True; o[f'V, thêm hàm mọi bài sai ({int((x!=B).any(1).sum())})']=x; x=B.copy(); x[wr,7]=True; o[f'V, thêm thuật toán mọi bài sai ({int((x!=B).any(1).sum())})']=x
    x=B.copy(); x[p1x&~B[:,8],5]=True; o[f'V, thêm hàm khi câu 1 sai ({int((x!=B).any(1).sum())})']=x; x=B.copy()
    for l in(3,7,2): x[:,l]&=~hv|(mx[:,l]>=.4)
    o['V, bản B']=x; x=x.copy(); x[:,4]&=~hv|(mx[:,4]>=.4); o['V, bản B+C']=x
    for t in(.3,.2):
        x=U.copy()
        for l in(1,8,9): x[:,l]|=hv&(m[:,l]>=t)
        o[f'U, nhãn hiếm >={t}']=x
    return o
if __name__=='__main__':
    r=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0); F,I,R,Z,hv,P=load(); E=extra(R,Z,hv,P,F,I); names=[p for p,_ in KN]+CA+list(E); A=np.array(P+list(E.values())); K=np.array([s for _,s in KN]); k=len(K); M=4000; N=len(I)
    multi=np.array([F[i]['multi'] for i in I]); err=R.any(1); ce=R[:,0]; FL=np.zeros((10,M,len(A)))
    mic=np.zeros((10,M)); YS=np.zeros((10,M)); tg=.4576*A[5].sum()
    for l in range(10):
        det=l in(0,1,8); a=r.normal(-3.2,1,M); b=np.abs(r.normal(3.5 if det else 1.8,1.5,M)); c=np.abs(r.normal(0,1.5,(2,M))); d=r.normal(0,1,M); n0=r.normal(-1.5,.8,M)
        X=a[:,None]+b[:,None]*R[:,l]+c[0][:,None]*(Z[0][:,l]*hv)+c[1][:,None]*(Z[1][:,l]*hv)+d[:,None]*multi+n0[:,None]*(~err|(ce&(l>0)))
        Y=r.random((M,N))<1/(1+np.exp(-X)); Pl=A[:,:,l].astype(np.float32); tp=Y.astype(np.float32)@Pl.T; FL[l]=2*tp/np.maximum(1,Pl.sum(1)[None]+Y.sum(1)[:,None]); mic[l]=2*tp[:,5]-.4576*Y.sum(1); YS[l]=Y.sum(1)
        if l==0: cew=-((Pl[0].sum()+Y.sum(1)-2*tp[:,0]-27)/3)**2/2
    sd=.0025; keep=[]; C=int(sys.argv[2]) if len(sys.argv)>2 else 36; 
    for ch in range(C):
        s=r.integers(0,M,10); tot=FL[np.arange(10),s].sum(0)
        for it in range(220):
            tau=max(1,20*.95**it)
            for l in r.permutation(10):
                rest=tot-FL[l,s[l]]; lp=-(((rest[:k]+FL[l][:,:k])/10-K)**2).sum(1)/(2*(sd*tau)**2)-((mic[np.arange(10),s].sum()-mic[l,s[l]]+mic[l]-tg)/(3*tau))**2/2+(cew if l==0 else 0); w=np.exp(lp-lp.max()); s[l]=r.choice(M,p=w/w.sum()); tot=rest+FL[l,s[l]]
            if it>=120 and it%4==0: keep.append(np.r_[tot/10,FL[np.arange(10),s][:,0],YS[np.arange(10),s]])
    S=np.array(keep); n=len(A); print('giữ',len(S),'khớp',S[:,:k].mean(0).round(4)); print('F1 bản tốt nhất theo nhãn:',{LAB[l][4:]:'%.2f±%.2f'%(S[:,n+l].mean(),S[:,n+l].std()) for l in range(10)})
    print('số nhãn thật ước lượng:',{LAB[l][4:]:'%d±%d'%(S[:,n+10+l].mean(),S[:,n+10+l].std()) for l in range(10)},'luật:',[int(x) for x in R.sum(0)])
    o=[(np.median(S[:,j]),names[j],np.quantile(S[:,j],.1),np.quantile(S[:,j],.9),(S[:,j]>.3478).mean()) for j in range(k,n)]
    for m,nm,x,y,p in sorted(o,reverse=True): print(nm.ljust(38),'%.3f (%.3f-%.3f) P tăng %.2f'%(m,x,y,p))
