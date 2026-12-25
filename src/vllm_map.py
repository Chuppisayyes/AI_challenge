"""Bước 2 của Task 3: đổi lời chẩn đoán của model thành nhãn theo thói quen gán nhãn của giảng viên.
Few-shot là các cặp (phản hồi giảng viên -> nhãn) của bài MẪU, bỏ chính bài đang xét và bài trùng code. Chỉ dùng cho Task 3,
vì luật cấm feedback làm input của Task 1/2. python src/vllm_map.py --pairs ROOT:SIG:DIAG:OUT [...] [--dry]"""
import argparse,json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm import load,parse,code_group,J
from predict import LAB
from vllm_run import need,answer,seed
SYS=('Bạn gán nhãn lỗi cho bài C++ theo đúng thói quen của MỘT giảng viên. Các ví dụ cho thấy giảng viên viết phản hồi thế nào và gán nhãn gì. '
 'Hãy suy ra thói quen đó (khi nào gọi là Lỗi logic, Lỗi thuật toán, Lỗi hàm, Lỗi vòng lặp...) rồi gán nhãn cho bài cuối. Chỉ dùng: '+', '.join(LAB)+'. '
 'Thường chỉ 1 đến 2 nhãn, chọn nguyên nhân chính. Trả về đúng một JSON: {"taxonomy_error": [...], "feedback": ""}.')
def kind(x): return 'đề nhiều câu' if x['type']=='multi_problem' else 'đề một câu'
def prompt(x,diag,bank):
    ex=[b for b in bank if b['gold']['taxonomy_error'] and b['id']!=x['id'] and code_group(b)!=code_group(x)]
    ex.sort(key=lambda b:(b['type']==x['type'],b['id']))
    s='\n'.join(f"- ({kind(b)}) Phản hồi: {b['gold']['feedback'][:400]}\n  Kết quả chạy: {b['ev'][:300]}\n  Nhãn: {json.dumps(b['gold']['taxonomy_error'],ensure_ascii=False)}" for b in ex)
    d='\n'.join('+ '+t for t in diag)
    return [{'role':'system','content':SYS},{'role':'user','content':f"VÍ DỤ CỦA GIẢNG VIÊN:\n{s}\n\nBÀI CẦN GÁN NHÃN ({kind(x)})\nKết quả chạy: {x['ev'][:500]}\nCác lời chẩn đoán độc lập:\n{d}"}]
def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',default='Qwen/Qwen3.6-27B'); a.add_argument('--revision',default='1cda14dd71a3f47115850eb790f416f165da1cb5')
    a.add_argument('--pairs',nargs='+',required=True); a.add_argument('--n',type=int,default=5); a.add_argument('--dry',action='store_true'); A=a.parse_args()
    bank=load('data/sample_dataset','work/signals_train.json'); jobs=[]
    for p in A.pairs:
        root,sig,diag,out=p.split(':'); D={i:[q[1] for q in map(answer,v) if q and q[1]] for i,t,v in J(diag) if t=='t3'}
        jobs+=[(out,x,prompt(x,D[x['id']],bank)) for x in load(root,sig) if need(x) and D.get(x['id'])]
    print(len(jobs),'prompt; ký tự dài nhất',max(sum(len(m['content']) for m in j[2]) for j in jobs),flush=True)
    if A.dry: print(jobs[-1][2][1]['content'][-900:]); return
    from vllm import LLM,SamplingParams
    M=LLM(model=A.model,revision=A.revision,max_model_len=24576,gpu_memory_utilization=.92,max_num_seqs=192,seed=42,limit_mm_per_prompt={'image':0,'video':0})
    R=M.chat([m for *_,m in jobs],[SamplingParams(n=A.n,temperature=.6,top_p=.95,max_tokens=4000,seed=seed(x,'map')) for _,x,_ in jobs]); O={}
    for (out,x,_),r in zip(jobs,R):
        v=[p for p in (answer(o.text) for o in r.outputs) if p]; O.setdefault(out,[]).append(dict(sample_id=x['id'],votes={l:sum(l in p[0] for p in v)/len(v) for l in LAB} if v else None))
    for out,rows in O.items(): pathlib.Path(out).write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
if __name__=='__main__': main()
