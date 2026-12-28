"""Vòng 5: model lớn DeepSeek-V4-Flash-0731 (284B MoE). Một lần nạp, nhiều chặng, ghi file sau mỗi chặng.
Prompt giống hệt vòng trước (Task 1/2 không có feedback hay mức phản hồi). Bài mẫu chấm kiểu bỏ chính nó.
python src/vllm_big.py --out out/v8 [--dry] [--eager]"""
import argparse,json,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm import load,messages,parse,parse_grade,leaks
from predict import LAB
from vllm_run import need,seed,combine
from vllm_all import grade_prompt
REV='7872f01b1d1fe23eabc4c98b48bffcef5a386062'
def stages(bank,X):
    single=lambda x:not x['f']['multi']; hard=lambda x:single(x) and not x['f']['ce'] and not x['f']['empty'] and bool(x['f']['bad'])
    return [('mau',[(x,'t2') for x in bank if need(x)]+[(x,'t1') for x in bank if single(x) and not x['f']['ce']]+[(x,'t3') for x in bank if need(x)]),
            ('t2_motcau',[(x,'t2') for x in X if need(x) and single(x)]),('t3_motcau',[(x,'t3') for x in X if need(x) and single(x) and x['lv']>=2]),
            ('t1_motcau',[(x,'t1') for x in X if hard(x)]),('t2_nhieucau',[(x,'t2') for x in X if need(x) and not single(x)])]
def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',default='deepseek-ai/DeepSeek-V4-Flash-0731'); a.add_argument('--revision',default=REV); a.add_argument('--root',default='data/public_test_release'); a.add_argument('--sig',default='work/signals_test.json'); a.add_argument('--only',nargs='+',help='chỉ chạy các chặng này'); a.add_argument('--out',required=True); a.add_argument('--dry',action='store_true'); a.add_argument('--eager',action='store_true'); A=a.parse_args()
    bank=load('data/sample_dataset','work/signals_train.json'); X=load(A.root,A.sig)
    mk=lambda x,t:grade_prompt(x,bank) if t=='t1' else messages(x,bank,8,t=='t3')
    P={n:[(x,t,mk(x,t)) for x,t in L] for n,L in stages(bank,X) if L and (not A.only or n in A.only)}
    for n,L in P.items(): print(n,len(L),'prompt; ký tự dài nhất',max(sum(len(m['content']) for m in j[2]) for j in L),flush=True)
    if A.dry: return P
    from vllm import LLM,SamplingParams
    ex=dict(enforce_eager=True) if A.eager else dict(kv_cache_dtype='fp8',block_size=256)
    M=LLM(model=A.model,revision=A.revision,tokenizer_mode='deepseek_v4',trust_remote_code=True,max_model_len=32768,gpu_memory_utilization=.92,max_num_seqs=256,seed=42,**ex); out=pathlib.Path(A.out); out.mkdir(parents=True,exist_ok=True)
    kw={'thinking':True,'reasoning_effort':'high'}
    r=M.chat([{'role':'user','content':'Trả lời đúng một dòng JSON: {"a": 17*19}'}],SamplingParams(max_tokens=600,temperature=0,skip_special_tokens=False),chat_template_kwargs=kw)[0].outputs[0]; print('THU',repr(r.text[-300:]),flush=True)
    for n,L in P.items():
        t0=time.time(); R=M.chat([m for *_,m in L],[SamplingParams(n=5 if t=='t2' else 3,temperature=1.0,top_p=.95,max_tokens=12000,seed=seed(x,t),skip_special_tokens=False) for x,t,_ in L],chat_template_kwargs=kw); O=[]
        for (x,t,_),r in zip(L,R):
            T=[o.text.replace('<｜end▁of▁sentence｜>','') for o in r.outputs]; fin=[s for s in T if '</think>' in s]
            if t=='t3': O.append(dict(combine(x,[],fin),task=t,raw=T)); continue
            V=[(parse_grade if t=='t1' else parse)(s.split('</think>')[-1]) for s in fin]; V=[v for v in V if v]
            O.append(dict(sample_id=x['id'],task=t,n_valid=len(V),grades=V if t=='t1' else None,votes={l:sum(l in v[0] for v in V)/len(V) for l in LAB} if t=='t2' and V else None,raw=T))
        (out/f'{n}.json').write_text(json.dumps(O,ensure_ascii=False),encoding='utf-8')
        print('XONG',n,round(time.time()-t0),'giây',sum(len(o.token_ids) for r in R for o in r.outputs),'token; bị cắt',sum(o.finish_reason=='length' for r in R for o in r.outputs),flush=True)
if __name__=='__main__': main()
