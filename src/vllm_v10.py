"""Vòng 8: ba chặng trên một lần nạp Qwen3.6-27B, ghi file sau mỗi chặng.
  ce    lời Task 3 cho bài lỗi biên dịch mức >= 2 (trước đây chỉ có luật)
  nhan  lời Task 3 viết theo đúng nhãn sẽ nộp, cho bài mức >= 2 biên dịch được và có nhãn
  mau_dai, mau_ngan, ngan  so lời dài với lời ngắn kiểu giảng viên trên bài mẫu (bỏ chính nó), rồi viết lời ngắn cho public
  t2    phiếu nhãn Task 2 cho đề nhiều câu biên dịch được (prompt không có mức phản hồi hay feedback của bài đang xét)
python src/vllm_v10.py --root ROOT --sig SIG --out DIR [--only ce nhan t2] [--dry]"""
import argparse,json,pathlib,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm import load,messages,parse,leaks,J
from predict import predict,LAB
from vllm_run import answer,seed
def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',default='Qwen/Qwen3.6-27B'); a.add_argument('--revision',default='1cda14dd71a3f47115850eb790f416f165da1cb5'); a.add_argument('--root',default='data/public_test_release'); a.add_argument('--sig',default='work/signals_test.json'); a.add_argument('--out',required=True); a.add_argument('--only',nargs='+',default=['ce','nhan','t2']); a.add_argument('--n',type=int,default=3); a.add_argument('--dry',action='store_true'); A=a.parse_args()
    bank=load('data/sample_dataset','work/signals_train.json'); X=load(A.root,A.sig); R={r['sample_id']:r for r in J(A.sig)}; L0={p['sample_id']:p['output']['taxonomy_error'] for p in predict('data/sample_dataset','work/signals_train.json')[2]}; L={p['sample_id']:p['output']['taxonomy_error'] for p in predict(A.root,A.sig)[2]}
    def mk(x,s):
        m=messages(x,bank,8,s!='t2')
        if s=='ce' and R[x['id']].get('compile_err'): m[-1]['content']+='\nLOG BIÊN DỊCH: '+' | '.join(R[x['id']]['compile_err'])
        if s=='nhan': m[-1]['content']+='\nNHÃN LỖI ĐÃ CHẨN ĐOÁN: '+json.dumps(L[x['id']],ensure_ascii=False)+'. Giữ nguyên các nhãn này trong taxonomy_error; feedback phải nêu đúng chỗ sai trong code ứng với các nhãn đó.'
        if s in('ngan','mau_ngan'):
            t='đúng 1 câu, tối đa 15 từ' if not x['f']['multi'] else 'tối đa 30 từ, chỉ nêu các câu sai'
            m[-1]['content']+='\nVĂN PHONG: viết đúng như lời nhận xét của giảng viên trong các ví dụ cùng loại đề: '+t+', chỉ nêu lỗi quan trọng nhất, không giải thích dài.'
        return m
    M0=[x for x in bank if not x['f']['ce'] and not x['f'].get('commented') and x['lv']>=2 and L0[x['id']]]
    S={'mau_dai':M0,'mau_ngan':M0,'ngan':[x for x in X if not x['f']['ce'] and not x['f'].get('commented') and x['lv']>=2 and L[x['id']]],'ce':[x for x in X if x['f']['ce'] and not x['f']['empty'] and x['lv']>=2],'nhan':[x for x in X if not x['f']['ce'] and not x['f'].get('commented') and x['lv']>=2 and L[x['id']]],'t2':[x for x in X if x['f']['multi'] and not x['f']['ce']]}
    P={s:[(x,mk(x,s)) for x in S[s]] for s in A.only}
    for s,v in P.items(): print(s,len(v),'prompt; ký tự dài nhất',max(sum(len(q['content']) for q in m) for _,m in v),flush=True)
    if A.dry: [print(v[0][1][-1]['content'][-450:],'\n---') for v in P.values()]; return
    from vllm import LLM,SamplingParams
    M=LLM(model=A.model,revision=A.revision,max_model_len=24576,gpu_memory_utilization=.92,max_num_seqs=192,seed=42,limit_mm_per_prompt={'image':0,'video':0}); out=pathlib.Path(A.out); out.mkdir(parents=True,exist_ok=True)
    for s,v in P.items():
        t0=time.time(); G=M.chat([m for _,m in v],[SamplingParams(n=A.n,temperature=.6,top_p=.95,max_tokens=6000,seed=seed(x,'v10'+s)) for x,_ in v]); O=[]
        for (x,_),r in zip(v,G):
            W=[p for p in (answer(o.text) for o in r.outputs) if p]; O.append(dict(sample_id=x['id'],lv=x['lv'],n_valid=len(W),votes={l:sum(l in p[0] for p in W)/len(W) for l in LAB} if W else None,feedbacks=[p[1] for p in W if p[1] and (x['lv']>=3 or not leaks(p[1]))]))
        (out/f'{s}.json').write_text(json.dumps(O,ensure_ascii=False,indent=1),encoding='utf-8'); print('XONG',s,round(time.time()-t0),'giây',sum(len(o.token_ids) for r in G for o in r.outputs),'token',flush=True)
if __name__=='__main__': main()
