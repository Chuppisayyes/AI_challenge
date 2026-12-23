import json,sys,pathlib
from predict import LAB,D
from llm import leaks
root,out=map(pathlib.Path,sys.argv[1:3]); S={s['sample_id']:int(s['input']['target_feedback_level'][6]) for s in json.load(open(root/'task3_feedback.json'))['samples']}
R=dict(zip(D,(1,1,4,2,1,1)))
for n in (1,2,3):
    P=json.load(open(out/f'task{n}/predictions.json')); assert len(P)==len(S) and {p['sample_id'] for p in P}==set(S),n
    for p in P:
        o=p['output']
        if n==1: assert set(o['rubric'])==set(D) and all(type(v) is int and 0<=v<=R[k] for k,v in o['rubric'].items()) and o['total_score']==sum(o['rubric'].values())
        else: assert set(o['taxonomy_error'])<=set(LAB) and len(set(o['taxonomy_error']))==len(o['taxonomy_error'])
        if n==3: assert o['feedback'].strip() and not (S[p['sample_id']]<=2 and leaks(o['feedback'])),(p)
    print('task',n,'hợp lệ,',len(P),'mẫu')
