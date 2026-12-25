"""Luật gộp dùng chung (cùng quy tắc với fuse.py): harness giữ CE/IO/HC và lặp vô tận, LLM quyết các nhãn còn lại."""
from predict import LAB,CE,IO,HC,LP
FIX={CE,IO,HC}
def fuse2(rule,f,q,tau):
    if not q.get('votes') or f['ce'] or f.get('commented') or not rule: return rule
    L=set(rule)&FIX|({LP} if f['tle'] else set())|{l for l,p in q['votes'].items() if p>=tau and l not in FIX}; return [l for l in LAB if l in L]
def fuse3(rule,f,q):
    if q.get('t3_labels') is None or f['ce'] or f.get('commented') or not rule: return rule
    L=set(rule)&FIX|(set(q['t3_labels'])-FIX); return [l for l in LAB if l in L]
