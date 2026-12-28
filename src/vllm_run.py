"""Prompting few-shot + self-consistency bằng model lớn (vLLM), đầu ra cùng định dạng llm.py để fuse.py dùng lại.
Task 2 (votes) không nhận mức phản hồi hay feedback của bài đang xét. Ví dụ few-shot chỉ lấy từ 32 mẫu, bỏ chính nó và bài trùng code.
python src/vllm_run.py --root DATA --sig SIG --out OUT.json [--dry]"""
import argparse,json,hashlib,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm import load,messages,parse,leaks
from predict import LAB
def need(x): return not(x['f']['ce'] or x['f'].get('commented') or not x['rule'])   # các bài fuse.py thật sự dùng tới
def answer(t): return parse(t.split('</think>')[-1])
def seed(x,task): return int(hashlib.sha256((x['id']+task).encode()).hexdigest()[:7],16)
def combine(x,t2,t3):
    v=[p for p in map(answer,t2) if p]; w=[p for p in map(answer,t3) if p and p[1] and (x['lv']>=3 or not leaks(p[1]))]
    votes={l:sum(l in p[0] for p in v)/len(v) for l in LAB} if v else None
    lab=[l for l in LAB if sum(l in p[0] for p in w)*2>len(w)] if w else None
    best=max(w,key=lambda p:len(set(p[0])&set(lab))-len(set(p[0])^set(lab))) if w else None
    return dict(sample_id=x['id'],votes=votes,t3_labels=lab,feedback=best[1] if best else None,n_valid=[len(v),len(w)])
def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',default='Qwen/Qwen3.6-27B'); a.add_argument('--revision',default='1cda14dd71a3f47115850eb790f416f165da1cb5')
    a.add_argument('--root',required=True); a.add_argument('--sig',required=True); a.add_argument('--out',required=True); a.add_argument('--train_root',default='data/sample_dataset'); a.add_argument('--train_sig',default='work/signals_train.json')
    a.add_argument('--k',type=int,default=8); a.add_argument('--n2',type=int,default=5); a.add_argument('--n3',type=int,default=3); a.add_argument('--max_new',type=int,default=6000); a.add_argument('--ctx',type=int,default=24576); a.add_argument('--only_feedback',action='store_true',help='chỉ sinh phản hồi Task 3 cho đề một câu mức >= 2'); a.add_argument('--them',action='store_true',help='với --only_feedback: sinh lời cho phần chưa phủ, gồm đề nhiều câu có lỗi và bài một câu mức >= 2 mà luật không thấy lỗi'); a.add_argument('--only_t2',action='store_true',help='chỉ bỏ phiếu nhãn Task 2 cho đề một câu'); a.add_argument('--dry',action='store_true'); A=a.parse_args()
    bank=load(A.train_root,A.train_sig); X=load(A.root,A.sig); U=[x for x in X if x['lv']>=2 and not x['f']['ce'] and not x['f'].get('commented') and (x['f']['multi'] or not need(x))] if A.them else [x for x in X if need(x) and not(A.only_feedback and (x['f']['multi'] or x['lv']<2)) and not(A.only_t2 and x['f']['multi'])]; ids={x['id'] for x in U}
    jobs=[(x,t,messages(x,bank,A.k,t=='t3')) for x in U for t in(('t3',) if A.only_feedback or A.them else ('t2',) if A.only_t2 else ('t2','t3'))]
    print(len(X),'bài;',len(U),'bài cần model;',len(jobs),'prompt; ký tự dài nhất',max(sum(len(m['content']) for m in j[2]) for j in jobs),flush=True)
    if A.dry: return
    from vllm import LLM,SamplingParams
    t0=time.time(); M=LLM(model=A.model,revision=A.revision,max_model_len=A.ctx,gpu_memory_utilization=.92,max_num_seqs=192,seed=42,limit_mm_per_prompt={'image':0,'video':0})
    P=[SamplingParams(n=A.n2 if t=='t2' else A.n3,temperature=.6,top_p=.95,max_tokens=A.max_new,seed=seed(x,t)) for x,t,_ in jobs]
    R=M.chat([m for *_,m in jobs],P); G={(x['id'],t):[o.text for o in r.outputs] for (x,t,_),r in zip(jobs,R)}
    out=[combine(x,G.get((x['id'],'t2'),[]),G.get((x['id'],'t3'),[])) if x['id'] in ids else dict(sample_id=x['id'],votes=None,t3_labels=None,feedback=None) for x in X]
    p=pathlib.Path(A.out); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
    p.with_suffix('.raw.json').write_text(json.dumps([[*k,v] for k,v in G.items()],ensure_ascii=False),encoding='utf-8')
    p.with_suffix('.meta.json').write_text(json.dumps(dict(args=vars(A),seconds=time.time()-t0,tokens=sum(len(o.token_ids) for r in R for o in r.outputs),invalid=sum(r['votes' if A.only_t2 else 'feedback'] is None for r in out)-(len(X)-len(U))),indent=1))
    print('xong',round(time.time()-t0),'giây',flush=True)
if __name__=='__main__': main()
