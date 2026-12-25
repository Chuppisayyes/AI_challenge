"""Vòng 4: một lần nạp model, chạy nhiều chặng, ghi file sau mỗi chặng (dừng giữa chừng vẫn giữ được phần đã xong).
t1 = chấm rubric Task 1, t2 = bỏ phiếu nhãn Task 2. Prompt không chứa feedback hay mức phản hồi. Bài mẫu chấm kiểu bỏ chính nó.
python src/vllm_all.py --out out/v6 [--dry]"""
import argparse,json,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm import load,messages,parse,parse_grade,context,code_group,sim,GRADE_SYS
from predict import LAB,D
from vllm_run import need,seed
def grade_prompt(x,bank,k=10):
    sig=lambda e:'TÍN HIỆU TEST: '+json.dumps({a:(round(b,2) if isinstance(b,float) else b) for a,b in e['f'].items() if a not in('bad','exam','p')},ensure_ascii=False)
    ex=sorted([b for b in bank if b['type']==x['type'] and b['id']!=x['id'] and code_group(b)!=code_group(x)],key=lambda b:(-sim(x,b,False),b['id']))[:k][::-1]
    m=[{'role':'system','content':GRADE_SYS+' Các ví dụ cho thấy thang điểm của giảng viên này, hãy chấm nhất quán với họ.'}]
    for e in ex: m+=[{'role':'user','content':f"CODE:\n```cpp\n{e['code'][:1800]}\n```\nKẾT QUẢ CHẠY TỰ ĐỘNG: {e['ev2']}\n{sig(e)}"},{'role':'assistant','content':json.dumps({'rubric':{d:e['gold_grade']['rubric'][d] for d in D},'total_score':e['gold_grade']['total_score']})}]
    return m+[{'role':'user','content':context(x,False)+sig(x)+'\nChấm rubric cho bài này.'}]
def stages(bank,X):
    single=lambda x:not x['f']['multi']; bad=lambda x:not x['f']['ce'] and not x['f']['empty'] and (x['f']['multi'] or bool(x['f']['bad']))
    A=[(x,'t1') for x in bank if not x['f']['ce']]+[(x,'t2') for x in bank if not need(x)]
    B=[(x,'t2') for x in X if need(x) and x['f']['multi']]+[(x,'t2') for x in X if x['f']['ce'] and not x['f']['empty']]
    C=[(x,'t1') for x in X if bad(x)]
    E=[(x,'t2') for x in X if not need(x) and not x['f']['ce'] and not x['f'].get('commented')]
    # chạy lại các bài vòng 3 có ví dụ S214, vì bằng chứng của nó từng dùng nguyên văn một câu của giảng viên
    c214=next(b['code'][:200] for b in bank if b['id']=='EX02-S214'); G=[(x,'t2') for x in X if need(x) and single(x) and any(c214 in m['content'] for m in messages(x,bank,8,False))]
    return [('mau',A),('t2_lamlai',G),('t2_nhieucau_ce',B),('t1_public',C),('t1_motcau',[(x,t) for x,t in C if single(x)]),('t2_sach',E)]
def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',default='Qwen/Qwen3.6-27B'); a.add_argument('--revision',default='1cda14dd71a3f47115850eb790f416f165da1cb5')
    a.add_argument('--out',required=True); a.add_argument('--n',type=int,default=3); a.add_argument('--only',nargs='+',help='chỉ chạy các chặng này'); a.add_argument('--dry',action='store_true'); A=a.parse_args()
    bank=load('data/sample_dataset','work/signals_train.json'); X=load('data/public_test_release','work/signals_test.json'); S=[z for z in stages(bank,X) if (z[0] in A.only if A.only else z[0]!='t1_motcau')]
    mk=lambda x,t:grade_prompt(x,bank) if t=='t1' else messages(x,bank,8,False)
    P={n:[(x,t,mk(x,t)) for x,t in L] for n,L in S}
    for n,L in P.items(): print(n,len(L),'prompt; ký tự dài nhất',max(sum(len(m['content']) for m in j[2]) for j in L),flush=True)
    if A.dry: return P
    from vllm import LLM,SamplingParams
    M=LLM(model=A.model,revision=A.revision,max_model_len=24576,gpu_memory_utilization=.92,max_num_seqs=512,seed=42,limit_mm_per_prompt={'image':0,'video':0}); pathlib.Path(A.out).mkdir(parents=True,exist_ok=True)
    for n,L in P.items():
        t0=time.time(); R=M.chat([m for *_,m in L],[SamplingParams(n=5 if n=='t2_lamlai' else A.n,temperature=.6,top_p=.95,max_tokens=6000,seed=seed(x,t)) for x,t,_ in L]); O=[]
        for (x,t,_),r in zip(L,R):
            T=[o.text for o in r.outputs]; V=[(parse_grade if t=='t1' else parse)(s.split('</think>')[-1]) for s in T]; V=[v for v in V if v]
            O.append(dict(sample_id=x['id'],task=t,n_valid=len(V),grades=V if t=='t1' else None,votes={l:sum(l in v[0] for v in V)/len(V) for l in LAB} if t=='t2' and V else None,raw=T))
        (pathlib.Path(A.out)/f'{n}.json').write_text(json.dumps(O,ensure_ascii=False),encoding='utf-8')
        print('XONG',n,round(time.time()-t0),'giây',sum(len(o.token_ids) for r in R for o in r.outputs),'token; bài hỏng',sum(not o['n_valid'] for o in O),flush=True)
if __name__=='__main__': main()
