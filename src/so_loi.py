"""So lời Task 3 với lời giảng viên trên bài mẫu: chrF (1-6 ký tự) và ROUGE-L theo từ. python src/so_loi.py A.json B.json
A, B là file của src/vllm_v10.py (mỗi bài nhiều lời; lấy trung bình các lời). In riêng đề một câu, nhiều câu và khoảng bootstrap 80% của B trừ A."""
import collections as C,json,random,sys
J=lambda p:json.load(open(p,encoding='utf-8'))
def chrf(h,r,b=2):
    P=[]; R=[]; h=''.join(h.split()); r=''.join(r.split())
    for n in range(1,7):
        a,c=(C.Counter(s[i:i+n] for i in range(len(s)-n+1)) for s in(h,r)); m=sum((a&c).values())
        if a and c: P.append(m/sum(a.values())); R.append(m/sum(c.values()))
    p=sum(P)/len(P) if P else 0; q=sum(R)/len(R) if R else 0
    return (1+b*b)*p*q/(b*b*p+q) if p+q else 0
def rouge(h,r):
    h,r=h.lower().split(),r.lower().split(); d=[0]*(len(r)+1)
    for x in h:
        k=0
        for j,y in enumerate(r): k,d[j+1]=d[j+1],k+1 if x==y else max(d[j+1],d[j])
    return 2*d[-1]/(len(h)+len(r)) if h and r else 0
def main():
    G={s['sample_id']:s['output']['feedback'] for s in J('data/sample_dataset/task3_feedback.json')['samples']}
    A,B=[{r['sample_id']:r['feedbacks'] for r in J(p)} for p in sys.argv[1:3]]
    for g in('EX02','EX01'):
        I=[i for i in A if i.startswith(g) and A[i] and B.get(i)]
        for nm,f in(('chrF',chrf),('ROUGE-L',rouge)):
            a,b=[[sum(f(t,G[i]) for t in X[i])/len(X[i]) for i in I] for X in(A,B)]; D=[y-x for x,y in zip(a,b)]; rd=random.Random(42); bs=sorted(sum(rd.choices(D,k=len(D)))/len(D) for _ in range(4000))
            print(g,len(I),'bài',nm,'A',round(sum(a)/len(a),4),'B',round(sum(b)/len(b),4),'chênh 80%%: %.3f đến %.3f'%(bs[400],bs[3600]))
if __name__=='__main__': main()
