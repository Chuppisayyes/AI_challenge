"""Gộp luật harness + LLM. Harness giữ quyền quyết định ở phần chạy được (biên dịch, đúng hết, treo, định dạng, hard-code);
LLM quyết định nhãn nguyên nhân ở bài sai và viết phản hồi. Ngưỡng tau chọn bằng cross-validation trên 32 mẫu."""
import json,sys,argparse,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from predict import predict,LAB,CE,IO,LG,LP,HC,ST
from llm import leaks
a=argparse.ArgumentParser(); a.add_argument('root'); a.add_argument('sig'); a.add_argument('llm'); a.add_argument('out'); a.add_argument('--tau',type=float,default=.5); a.add_argument('--no_feedback',action='store_true'); A=a.parse_args()
P1,P2,P3,F=predict(A.root,A.sig); Q={r['sample_id']:r for r in json.load(open(A.llm))}
lv={s['sample_id']:int(s['input']['target_feedback_level'][6]) for s in json.load(open(pathlib.Path(A.root)/'task3_feedback.json'))['samples']}
FIX={CE,IO,HC}
for b,c in zip(P2,P3):
    i=b['sample_id']; f=F[i]; q=Q.get(i)
    if not q or f['ce'] or f.get('commented') or not b['output']['taxonomy_error']: continue   # phần harness đã chắc chắn
    rule=set(b['output']['taxonomy_error']); sure=rule&FIX|({LP} if f['tle'] else set())
    if q['votes']:
        L=sure|{l for l,p in q['votes'].items() if p>=A.tau and l not in FIX}
        b['output']['taxonomy_error']=[l for l in LAB if l in (L or rule)]
    if c['output']['taxonomy_error'] and q['feedback'] and not A.no_feedback and (lv[i]>=3 or not leaks(q['feedback'])):
        c['output']['feedback']=(c['output']['feedback'].rstrip('.')+'. '+q['feedback']) if f['multi'] else q['feedback']
        s=(set(c['output']['taxonomy_error'])&FIX)|(set(q['t3_labels'] or [])-FIX); c['output']['taxonomy_error']=[l for l in LAB if l in s] or c['output']['taxonomy_error']
for n,p in zip((1,2,3),(P1,P2,P3)):
    d=pathlib.Path(A.out)/f'task{n}'; d.mkdir(parents=True,exist_ok=True); json.dump(p,open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
