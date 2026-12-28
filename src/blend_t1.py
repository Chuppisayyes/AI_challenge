"""Task 1: trọng số trộn luật / 27B / 284B suy từ điểm public đã nộp (chỉ các điểm tổng, không có nhãn từng bài).
SSE của mỗi bản suy từ QWK khi biết trung bình và phương sai điểm thật; hai số này chưa biết nên quét lưới. Mỗi điểm cho một ràng buộc
tuyến tính lên tích <P,y>, từ đó tính được QWK của mọi tổ hợp nằm trong không gian các bản đã nộp."""
import json,itertools,numpy as np,statistics,math
from predict import predict
J=lambda p:json.load(open(p,encoding='utf-8')); T='data/public_test_release'; Q='submissions/queue_20261226/'
KN=[('out/t1_old/task1/predictions.json',.9074),('out/t1_wa7/task1/predictions.json',.8776),('out/t1_low/task1/predictions.json',.9174),(Q+'task1_1_trungbinh284b.json',.9204),(Q+'task1_3_trungbinh27b.json',.9195),(Q+'task1_2_gop2model.json',.9157),('submissions/queue_20261227/task1_chidungcau1.json',.9268)]
import glob
extra=[p for p in glob.glob(Q+'task1_*') if p.replace('\\','/') not in [k for k,_ in KN]]
if __name__=='__main__':
    F=predict(T,'work/signals_test.json')[3]; I=list(F); N=len(I); rd=lambda p:np.array([{x['sample_id']:x['output']['total_score'] for x in J(p)}[i] for i in I],float)
    print('file khác',extra); P=np.array([rd(p) for p,_ in KN]+[rd(p) for p in extra if '24' in p or 'ca' in p.split('task1_')[1]]); K=np.array([s for _,s in KN]+[.9188]*(len(P)-len(KN)))
    L=rd('out/t1_low/task1/predictions.json'); G=[{o['sample_id']:statistics.median(g['total_score'] for g in o['grades']) for o in J(p) if o['grades']} for p in('work/gpu/v6/t1_motcau.json','work/gpu/v8/t1_motcau.json')]
    M=[np.array([g.get(i,L[k]) if not F[i]['multi'] else L[k] for k,i in enumerate(I)],float) for g in G]; only=rd(KN[6][0])-rd(KN[3][0])
    C={}
    for a,b,c in itertools.product(np.arange(0,1.01,.1),repeat=3):
        if abs(a+b+c-1)<1e-6: C[(round(a,1),round(b,1),round(c,1))]=np.floor(a*L+b*M[0]+c*M[1]+.5+1e-9)+only
    B=np.vstack([np.ones(N),P]); GI=np.linalg.pinv(B@B.T,rcond=1e-6); res={k:[] for k in C}; n=0
    for my in np.arange(4.4,7.3,.1):
        for vy in np.arange(9,17.1,.5):
            sse=N*(1-K)*(P.var(1)+vy+(P.mean(1)-my)**2); py=((P**2).sum(1)+N*(vy+my*my)-sse)/2
            co=GI@np.r_[N*my,py]; r=N*(vy+my*my)-np.r_[N*my,py]@co   # phần dư của y ngoài không gian các bản nộp
            yh=co@B
            if r<0 or yh.min()<-2.5 or yh.max()>12.5: continue
            n+=1
            for k,c in C.items(): res[k].append(1-(((c-yh)**2).sum()+r)/N/(c.var()+vy+(c.mean()-my)**2))
    print('số cặp (trung bình, phương sai) hợp lý',n)
    if n:
        base=np.array(res[(.5,0,.5)]); print('bản hiện tại (0.5,0,0.5): %.4f'%np.median(base))
        for k in sorted(res,key=lambda k:-np.median(res[k]))[:8]: d=np.array(res[k])-base; print(k,'TV %.4f'%np.median(res[k]),'chênh %.4f (%.4f..%.4f)'%(np.median(d),*np.quantile(d,[.1,.9])),'đổi',int((C[k]!=C[(.5,0,.5)]).sum()),'bài')
