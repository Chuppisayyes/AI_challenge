"""Task 3 vòng 8: thay lời, giữ nguyên nhãn. python src/build_t3c.py BASE.json RAW.json OUT [--log]
RAW là ce.json hoặc nhan.json của src/vllm_v10.py; lấy lời hợp lệ đầu tiên. --log đặt dòng log g++ đầu tiên trước lời của model."""
import argparse,json,pathlib
from llm import leaks
J=lambda p:json.load(open(p,encoding='utf-8'))
def build(base,raw,log=False,sig='work/signals_test.json'):
    R={r['sample_id']:r for r in J(sig)}; Q={r['sample_id']:r for r in J(raw)}; P=J(base); n=bo=0
    for p in P:
        q=Q.get(p['sample_id'])
        if not q: continue
        v=[f.replace('`','').strip() for f in q['feedbacks']]; v=[f for f in v if q['lv']>=3 or not leaks(f)]
        if not v: bo+=1; continue
        e=R[p['sample_id']].get('compile_err') or []
        p['output']['feedback']=(e[0].strip()+'. ' if log and e else '')+v[0]; n+=1
    return P,n,bo
if __name__=='__main__':
    a=argparse.ArgumentParser(); [a.add_argument(x) for x in('base','raw','out')]; a.add_argument('--log',action='store_true'); A=a.parse_args(); P,n,bo=build(A.base,A.raw,A.log)
    d=pathlib.Path(A.out); d.parent.mkdir(parents=True,exist_ok=True); json.dump(P,open(d,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('đổi',n,'bài; không có lời hợp lệ',bo)
