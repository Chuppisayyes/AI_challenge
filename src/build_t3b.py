"""Task 3 vòng 6: thêm lời của model cho phần trước đây chỉ có luật. python src/build_t3b.py BASE.json FB.json OUT --part multi|sach|both
multi = đề nhiều câu biên dịch được, có lỗi; sach = đề một câu mức 2-3 mà luật không thấy lỗi. Nhãn giữ nguyên."""
import argparse,json,pathlib
from predict import predict
from llm import leaks
J=lambda p:json.load(open(p,encoding='utf-8'))
def build(base,fb,part,root='data/public_test_release',sig='work/signals_test.json'):
    F=predict(root,sig)[3]; Q={r['sample_id']:r['feedback'] for r in J(fb)}; P=J(base); n=bo=0
    lv={s['sample_id']:int(s['input']['target_feedback_level'][6]) for s in J(pathlib.Path(root)/'task3_feedback.json')['samples']}
    for p in P:
        i=p['sample_id']; q=Q.get(i)
        if not q or (part!='both' and F[i]['multi']!=(part=='multi')): continue
        if lv[i]<3 and leaks(q): bo+=1; continue
        p['output']['feedback']=q.replace('`','').strip(); n+=1
    return P,n,bo
if __name__=='__main__':
    a=argparse.ArgumentParser(); [a.add_argument(x) for x in('base','fb','out')]; a.add_argument('--part',choices=['multi','sach','both'],default='both'); A=a.parse_args(); P,n,bo=build(A.base,A.fb,A.part)
    d=pathlib.Path(A.out); d.parent.mkdir(parents=True,exist_ok=True); json.dump(P,open(d,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print(A.part,'đổi',n,'bài; bỏ vì lộ code',bo)
