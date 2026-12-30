"""Thêm compile_log1 (dòng lỗi g++ đầu tiên) vào file tín hiệu cũ. Chỉ biên dịch, chạy trong container: python3 src/add_log.py ROOT SIG"""
import json,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
import harness as H
def one(r):
    if not r.get('compile_err'): return ''
    with tempfile.TemporaryDirectory() as d: return H.log1(H.gpp(H.read_code(f"{sys.argv[1]}/submissions/{r['exam']}/{r['sample_id']}.cpp")[0],'s',d,True)[1])
if __name__=='__main__':
    R=json.load(open(sys.argv[2],encoding='utf-8'))
    for r,l in zip(R,ThreadPoolExecutor(6).map(one,R)): r['compile_log1']=l
    json.dump(R,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
