"""1) Nhãn giảng viên có đi theo từ ngữ trong lời nhận xét không. 2) Chọn cách gán trên một đề, kiểm trên đề kia. 3) Nhiễu bootstrap. 4) Task 3: suy nhãn từ lời model viết.
Lời nhận xét bài mẫu chỉ dùng để phân tích, KHÔNG đưa vào Task 1/2."""
import re,json,random,statistics as st
from label_errors import data,J,S
from predict import LAB,CE,IO,LG,LP,AR,FN,ED,AL,HC,ST
from evaluate import f1s
from build_t2v import build
KW={CE:r'biên dịch|error:',IO:r'output|in thừa|định dạng',LP:r'lặp',AR:r'mảng',FN:r'\bhàm\b|sto[if]',AL:r'công thức|thuật toán|list rỗng',HC:r'hard.?code|gán cứng',ST:r'phức tạp|comment',LG:r'sai\b'}
def kw(t): return {l for l,r in KW.items() if re.search(r,t,re.I)}
if __name__=='__main__':
    G,X,V,F=data(); FB={s['sample_id']:s['output']['feedback'] for s in J(S+'/task3_feedback.json')['samples']}; H=[i for i in G if G[i]]
    print('1) nhãn có/không khi lời nhận xét có nhắc từ khóa (28 bài có nhãn:',len(H),')')
    for l in KW:
        a=[i for i in H if l in kw(FB[i])]; b=[i for i in H if i not in a]; print('  ',l[4:].ljust(11),'nhắc tới: %d/%d có nhãn'%(sum(l in G[i] for i in a),len(a)),'| không nhắc: %d/%d'%(sum(l in G[i] for i in b),len(b)))
    M={n:X[n] for n in X}
    for m in 'abeg': M['ghép '+m]={x['sample_id']:set(x['output']['taxonomy_error']) for x in build(S,'work/signals_train.json','work/gpu/v3_train.json',m)}
    M['luật, bỏ logic khi có thuật toán']={i:x-{LG} if AL in x else x for i,x in X['luật'].items()}; M['27B, bỏ logic khi có hàm']={i:x-{LG} if FN in x else x for i,x in X['27B'].items()}
    M['hai model cùng gán']={i:(X['27B'][i]&X['284B'][i]) or X['27B'][i] for i in G}; K=[i for i in G if i in V['27B']]; E={e:[i for i in K if i.startswith(e)] for e in('EX01','EX02')}
    f=lambda x,I:f1s([G[i] for i in I],[x[i] for i in I])[:2]; print('2) macro/micro trên bài khó');T={n:{e:f(x,I) for e,I in E.items()} for n,x in M.items()}
    for n in M: print('  ',n.ljust(34),*['%s %.3f/%.3f'%(e,*T[n][e]) for e in E])
    for a,b in(('EX01','EX02'),('EX02','EX01')):
        n=max(M,key=lambda n:sum(T[n][a])); r=sorted(M,key=lambda n:-sum(T[n][b])).index(n)+1; print(f'   chọn trên {a}: "{n}" -> trên {b} đứng thứ {r}/{len(M)}')
    R=random.Random(0); print('3) chênh micro-F1 với luật, bootstrap 80%')
    for n in('27B','ghép a','ghép b','ghép e','ghép g'):
        D=[]
        for _ in range(1500): I=R.choices(K,k=len(K)); D.append(f(M[n],I)[1]-f(M['luật'],I)[1])
        D.sort(); print('  ',n,'%.3f (%.3f đến %.3f)'%(st.median(D),D[150],D[1350]))
    P7=[i for i in E['EX02'] if i[-4:] in('S204','S207','S208','S209','S213','S215','S216')]; pr=[(len(G[a]&G[b])/len(G[a]|G[b])) for k,a in enumerate(P7) for b in P7[k+1:]]; print('4) 7 bài EX02 cùng 7 điểm: số bộ nhãn khác nhau',len({frozenset(G[i]) for i in P7}),'Jaccard TB giữa từng cặp bài %.2f'%st.mean(pr))
    raw={}; 
    for o in J('work/gpu/v8/mau.json'):
        if o['task']=='t3': raw[o['sample_id']]=o['feedback'] or ''
    j=lambda a,b:len(a&b)/len(a|b) if a|b else 1; I=[i for i in E['EX02'] if i in raw]; print('5) Task 3, nhãn suy từ lời 284B theo từ khóa, Jaccard EX02 %.3f; nhãn luật %.3f'%(st.mean(j(G[i],kw(raw[i])) for i in I),st.mean(j(G[i],X['luật'][i]) for i in I)))
