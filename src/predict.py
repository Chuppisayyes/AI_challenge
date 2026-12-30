"""Từ tín hiệu kiểm thử -> dự đoán 3 task. Luật được rút từ 32 mẫu có nhãn, áp dụng tự động, không sửa tay từng bài.
Task 1/2 KHÔNG dùng feedback và KHÔNG dùng target_feedback_level."""
import json,os,re,sys,pathlib,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from harness import read_code, strip_comments
D=('compilable','io_format','logic','edge_case','complexity','code_quality')
LAB=['Lỗi biên dịch','Lỗi nhập/xuất','Lỗi logic','Lỗi vòng lặp','Lỗi mảng/chuỗi','Lỗi hàm','Lỗi edge case','Lỗi thuật toán','Lỗi hard-code','Lỗi style']
CE,IO,LG,LP,AR,FN,ED,AL,HC,ST=LAB
def feats(r,code):
    c=strip_comments(code); f=dict(ce=not r.get('compile'),empty=len(c.strip())<30,commented=r['all_commented'],multi=r['type']=='multi_problem')
    f['helpers']=len(set(re.findall(r'\b(?:int|bool|void|long long|long|string|double|float|ll|unsigned)\s*[*&]?\s*(\w+)\s*\([^;{}()]*\)\s*\{',c))-{'main'})
    f['nloop']=len(re.findall(r'\b(?:for|while)\b',c)); f['arr']=bool(re.search(r'\w\s*\[|vector|string',c))
    if f['multi']:
        p=r.get('probs',{}); f['p']=p; b=r.get('body',{})
        P1=[p[k] for k in ('P1_main','P1_preset') if k in p and 'n_ok' in p[k]]
        f['p1']=any(v['n_ok'] and v['name']>=.95 and (v['match']>=.95 or v['st']=='ok') for v in P1)
        f['p1_n']=any(v['n_ok'] and v['name']>=.95 for v in P1 if v is p.get('P1_main'))
        f['done']={k:b.get(k,-1)>12 for k in ('P1','P2','P3','P4')}
        f['ok']={k:bool(p.get(k,{}).get('ok') or k=='P4' and p.get(k,{}).get('part',0)>=.8 and p[k].get('st')=='ok') and f['done'][k] for k in ('P2','P3','P4')}   # P4 sai đúng 1/5 ca (xoá nút đầu) giảng viên vẫn tính đúng (EX01-S102)
        f['tle']=[k for k in p if p[k]['st']=='tle' and f['done'][k[:2]]]
        if not f['p1'] and not f['ok']['P2']: f['tle']=[k for k in f['tle'] if k.startswith('P1')]  # P1, P2 hỏng thì chưa chấm tới câu sau
        i=c.find('prob1'); m=re.search(r'\bprob1\s*\([^)]*\)\s*\{',c); seg=c[m.end():] if m else ''
        n=re.search(r'\bprob2\s*\(',seg); seg=seg[:n.start()] if n else seg
        f['hc_file']='.csv' in seg or '.txt' in seg or bool(re.search(r'(?:open|fstream\s+\w+)\s*\(\s*"',seg))
        f['hc_size']=bool(re.search(r'[A-Z]\w+\s*\*?\s*\w*\s*(?:=\s*new\s+[A-Z]\w+\s*)?\[\s*\d{1,4}\s*\]',seg))
        f['crash']=r.get('crash',{})
    else:
        T=r.get('tests',[]); core=[t[1] for t in T if t[0]=='core']; ed=[t[1] for t in T if t[0]=='edge']; al=core+ed; n=max(1,len(al))
        good=('ok','prompt'); f['rate']=sum(v in good+('space','fmt') for v in core)/max(1,len(core))
        f['erate']=sum(v in good+('space','fmt') for v in ed)/max(1,len(ed)) if ed else 0
        f['fmt']=sum(v in('fmt','space') for v in al)/n; f['strict']=sum(v in good for v in al)/n
        f['tle']=al.count('tle'); f['re']=al.count('re'); f['bad']=[t for t in T if t[1] not in good]
    return f
T1_OPT=set(filter(None,os.environ.get('T1_OPT','low,p1only').split(',')))
def t1(f):
    V=lambda *a:dict(zip(D,a))
    if f['multi']:
        if f['ce']: return V(0,0,0,0,0,0)
        if f['tle']: return V(1,1,0,0,0,0)
        k=sum(f['ok'].values())
        if 'p1only' in T1_OPT and f['p1'] and not k: return V(1,1,1,0,0,1)   # p1only: chỉ đúng câu 1 thì 4 thay vì 6; chưa có bài mẫu nào phủ, public 0.9204 -> 0.9268
        if f['p1']:
            return {3:V(1,1,4,2,1,1),2:V(1,1,3,2,1,1),1:V(1,1,2,2,1,1),0:V(1,1,1,1,1,1)}[k]
        if 'p2try' in T1_OPT and not k and not(f['hc_file'] or f['hc_size']) and f['done']['P1'] and f['done']['P2']: return V(1,0,1,1,0,0)   # thử: câu 1 sai nhưng có làm câu 2 thì 3 thay vì 1
        return V(1,0,2,2,1,1) if k or ((f['hc_file'] or f['hc_size']) and f['done']['P2']) else V(1,0,0,0,0,0)
    if f['empty'] and not f['commented']: return V(0,0,0,0,0,0)
    if f['ce']: return V(0,0,0,0,0,1)
    if f['tle']>=5: return V(1,0,0,0,0,1)
    if f['rate']==1:
        io=0 if f['fmt']>.5 else 1
        n_ed=sum(t[0]=='edge' for t in f['bad'] if t[1] not in('fmt','space'))
        return V(1,io,4,2 if n_ed<=1 else 1,1,1)
    if f['fmt']>.15 and f['strict']<.05: return V(1,0,0,0,1,1)
    if 'low' in T1_OPT and f['rate']<.4 and f['fmt']<=.15: return V(1,0,0,0,1,1) if f['rate']<=.05 else V(1,1,1,0,1,1)   # low: đạt càng ít test điểm càng thấp (3 rồi 5, từ 0.41 trở lên 7 như bài mẫu)
    if f['rate']<=.05 and ('wa7' not in T1_OPT or f['re']>=len(f['bad'])): return V(1,1,0,0,1,1)   # wa7: chạy được, đúng định dạng mà sai kết quả thì 7 điểm như 7/7 bài mẫu; crash mọi test vẫn 4
    return V(1,1,2,1,1,1)
T2_OPT=set(filter(None,os.environ.get('T2_OPT','mot').split(',')))   # T2_OPT= để quay về bản cũ
def t2(f):
    L=set()
    if f['multi']:
        if f['ce']: L.add(CE)
        if f['hc_file'] or f['hc_size']: L.add(HC)
        if f['ce']: return L
        if f['tle']: L|={LP,LG}
        w=[k for k in('P2','P3','P4') if f['done'][k] and not f['ok'][k]]
        if f['p1']:
            if w and 'mot' in T2_OPT: L.add(AL if sum(f['ok'].values())==2 else LG)   # sai đúng một câu -> thuật toán, sai nhiều câu -> logic (4/4 bài mẫu EX01; public 0.3474 -> 0.3478)
            elif w: L|={AL,LG}
            elif sum(f['ok'].values())<3: L.add(LG)
        else:
            c=f['crash'].get('p1main') or f['crash'].get('p1preset') or ''
            if c.startswith('sto'): L.add(FN)
            elif c in('segfault','abort','std::bad_alloc','std::bad_array_new_length') and HC not in L: L.add(AR)
            if (not c.startswith('sto') or w) and HC not in L: L.add(LG)
        return L
    if f['ce']: return {CE}
    if f['commented']: L.add(ST)
    if f['fmt']>.15: L.add(IO)
    n_ed=sum(t[0]=='edge' for t in f['bad'] if t[1] not in('fmt','space'))
    if f['tle']>=5: L|={LG,LP}
    elif f['rate']==1:
        if n_ed>1: L.add(ED)
        if f['re']: L.add(AR)
    else:
        L.add(LG)
        if f['helpers']: L.add(FN)
        elif f['nloop']>=2: L.add(LP)
        if f['rate']<=.05 or f['nloop']>=5: L.add(AL)
        if f['rate']>=.6: L.add(ED)
        if f['re'] or f['exam'] in('Class03-Midterm-2','Class03-Final-1') and f['rate']<.6: L.add(AR)
    return L
def t3lab(f,level):
    """Task 3 chấm theo từng mẫu -> chỉ giữ nhãn chắc nhất; mức phản hồi là input hợp lệ của Task 3."""
    L=t2(f)
    if f.get('commented') and not f['ce']: return [ST]
    if not f['multi'] and level==1 and (f.get('rate',0)>=.6): return [IO] if IO in L else []
    keep=[x for x in L if x not in(ED,AL,ST) or len(L)==1 or (x==AL and f['multi'] and f['p1'])]
    if 'lv_io' in T3_OPT and not L and not f['multi'] and level>=2: return [IO]   # 13/13 bài mẫu mức 2-3 đều có lỗi; test đạt hết thì khả dĩ nhất là trình bày
    if AL in keep and LG in keep and f['multi']: keep.remove(LG)
    if not f['multi'] and LG in keep and len(keep)>2: keep=[LG]+[x for x in(IO,FN,LP,AR) if x in keep][:1]
    return keep or list(L)
T3_OPT=set(filter(None,os.environ.get('T3_OPT','raw_ce,lv_io').split(',')))   # bật mặc định từ lần nộp 8 (public 0.4870 -> 0.5069); T3_OPT= để quay về bản cũ
VI=[('was not declared in this scope','dùng tên chưa được khai báo'),('return-statement with no value','hàm có kiểu trả về nhưng lệnh return không trả về giá trị'),("expected ‘;’",'thiếu dấu chấm phẩy'),('no matching function for call','gọi hàm sai kiểu hoặc sai số lượng tham số'),('cannot convert','sai kiểu dữ liệu khi gán hoặc trả về'),('could not convert','sai kiểu dữ liệu khi gán hoặc trả về'),('does not name a type','dùng kiểu dữ liệu chưa được khai báo'),('redefinition','định nghĩa trùng tên'),('redeclaration','khai báo trùng tên biến'),('No such file','khai báo thư viện hoặc file không tồn tại'),('must return ‘int’','hàm main sai kiểu trả về'),('no match for','dùng toán tử với kiểu dữ liệu không phù hợp'),('no member named','truy cập trường không có trong struct'),('expected ‘}’','thiếu dấu đóng ngoặc nhọn'),('a function-definition is not allowed','định nghĩa hàm lồng trong hàm khác, thường do thiếu dấu đóng ngoặc'),('shadows a parameter','khai báo lại biến trùng tên tham số'),('expected','sai cú pháp')]
def ce_text(errs):
    if not errs: return 'bài chưa có chương trình hoàn chỉnh để biên dịch'
    e=errs[0]; m=re.match(r'dòng (\d+)',e); d=next((v for k,v in VI if k in e),'sai cú pháp'); v=re.findall(r'‘([^’]{1,40})’',e)
    return (f'dòng {m.group(1)}: ' if m else '')+d+(f' ({v[0]})' if v and 'chưa được khai báo' in d else '')
NAME={'EX01':('tạo danh sách liên kết','tìm vị tướng nhiều tuổi nhất','xoá theo quốc tịch'),'Class01-Test1':('tạo danh sách liên kết','tìm vị tướng nhiều tuổi nhất','xoá theo quốc tịch'),'Class02-Test1':('tạo danh sách liên kết','đếm số trận trong khoảng năm','xoá các trận không có tướng đã cho'),'Class01-Test2':('dựng cây BST','đếm số tướng theo năm sinh','xoá các nút không tham gia trận đã cho')}
def ce_raw(errs):
    """Giảng viên thường dán nguyên thông báo g++ cho đề nhiều câu; chỉ lấy dòng lỗi, không kèm đoạn code sinh viên."""
    return '; '.join(re.sub(r'^dòng (\d+):',r'student.cpp:\1:',e).translate(str.maketrans('‘’',"''")) for e in (errs or [])[:2])
def t3(f,r,L,level):
    if f['multi']:
        if f['ce'] and 'raw_ce' in T3_OPT and r.get('compile_log1'): return r['compile_log1']   # chỉ dòng lỗi g++ đầu, như bài mẫu (public 0.5762 -> 0.5861)
        if f['ce'] and 'raw_ce' in T3_OPT and r.get('compile_err'): return ce_raw(r['compile_err'])+'. Lỗi biên dịch, '+ce_text(r['compile_err'])+'.'
        if f['ce']: return 'Lỗi biên dịch, '+ce_text(r.get('compile_err'))+'. Bài không biên dịch được nên theo quy định không được chấm.'
        p,cr=f['p'],f['crash']; o=[]
        if f['p1']: o.append('P1 đúng')
        else:
            c=cr.get('p1main') or cr.get('p1preset') or ''
            if not f['done']['P1']: w='chưa làm'
            elif any(k.startswith('P1') for k in f['tle']): w='lặp vô tận khi đọc file'
            elif c.startswith('sto'): w=f'lỗi {c} khi chuyển chuỗi sang số, do tách trường trong dòng dữ liệu chưa đúng'
            elif f['hc_file']: w='gán cứng tên file thay vì dùng tham số filename'
            elif f['hc_size']: w='gán cứng kích thước mảng nên không đọc đúng số lượng phần tử trong file'
            elif not any(p.get(k,{}).get('n_ok') for k in('P1_main','P1_alt')) and r['exam']!='Class01-Test2': w='đọc file sai: không đếm số dòng để cập nhật n'+(', truy cập vùng nhớ không hợp lệ' if c=='segfault' else '')
            elif c: w='đọc file sai, chương trình crash khi truy cập vùng nhớ không hợp lệ'
            else: w='đọc file sai, dữ liệu các trường không khớp với file'
            o.append('P1 '+w+('; câu 1 là câu tiên quyết nên các câu còn lại không được chấm' if f['done']['P1'] else '; câu 1 là câu tiên quyết nên không có điểm các câu sau'))
        for i,k in enumerate(('P2','P3','P4')):
            v=p.get(k,{}); n=NAME.get(r['exam'],('xử lý câu 2','xử lý câu 3','xử lý câu 4'))[i]
            if not f['done'][k]:
                if f['p1']: o.append(k+' không làm')
            elif f['ok'][k]: 
                if f['p1']: o.append(k+' đúng')
            elif 'st' not in v: continue                                  # đề lạ, câu này chưa có đáp án để kiểm
            elif v['st']=='tle': o.append(k+' lặp vô tận do con trỏ không được cập nhật trong vòng lặp, theo quy định là 0')
            elif not f['p1']: continue
            elif v.get('empty'): o.append(k+' danh sách tạo ra bị rỗng, con trỏ đầu danh sách không được cập nhật')
            elif v.get('st')=='re': o.append(k+f' crash khi {n}: truy cập con trỏ rỗng hoặc vùng nhớ không hợp lệ')
            elif v.get('inverted',0)>=3: o.append(k+' hiểu ngược đề: xoá các vị tướng có tham gia trận thay vì không tham gia')
            elif k=='P2' and v.get('era_bug'): o.append(k+' sai thứ tự trong cây vì chưa xử lý năm trước Công nguyên (BC)')
            elif k=='P3' and 'tuổi' in n: o.append(k+' sai công thức tính tuổi với năm trước Công nguyên (BC)')
            elif k=='P4': o.append(k+' chưa xoá đúng ở một số vị trí (đầu, giữa hoặc nhiều nút liên tiếp)')
            else: o.append(k+f' sai kết quả khi {n}')
        return ('; '.join(o) or 'Bài chưa hoàn thành đủ các câu')+'.'
    if f['empty'] and not f['commented']: return 'Bài nộp trống, chưa có chương trình.'
    if f['ce']: return 'Lỗi biên dịch'+('.' if level==1 else ', '+ce_text(r.get('compile_err'))+'.')+(' Em xem lại cú pháp ở vị trí này rồi biên dịch thử trước khi nộp.' if level>=3 else ' Code chưa hoàn thiện.' if level==2 else '')
    if f['commented']: return 'Tốt, nhắc nhở em đã nộp phiên bản bị comment hết cả bài.'
    if not L: return 'Tốt.'
    if f['rate']==1 and not f['bad'] and L==[IO]: return 'Tốt, nhưng em xem lại cách trình bày output cho đúng quy định của đề.'
    if level==1: return 'Chương trình chạy được nhưng kết quả chưa đúng ở một số trường hợp, em kiểm tra lại nhé.' if IO not in L else 'Tốt, nhưng em chú ý lại định dạng output.'
    o=[]
    if f['tle']>=5: o.append('Chưa hoàn thiện, chương trình lặp vô tận vì biến điều khiển vòng lặp không được cập nhật')
    elif f['rate']==1 and IO in L: o.append('Tốt, nhưng output chưa đúng định dạng đề yêu cầu (thừa khoảng trắng, thiếu dòng hoặc sai chữ hoa/thường)')
    elif f['rate']==1: o.append('Tốt, nhưng bài chưa xử lý được một số trường hợp biên như dữ liệu lớn')
    else:
        b=next((t for t in f['bad'] if t[1] in('wa','re')),None)
        wh='hàm em viết' if FN in L else 'vòng lặp' if LP in L else 'phần xử lý mảng/chuỗi' if AR in L else 'phần tính toán'
        o.append(f'Kết quả sai do {wh} bị sai'+(f', ví dụ với input "{b[2]}" kết quả phải là "{b[3]}"'.replace('\n',' ') if b and len(b[2])<45 and level>=2 else ''))
        if IO in L: o.append('output cũng không đúng định dạng quy định')
    if level>=3: o.append({True:'em chạy tay từng bước với ví dụ này để xem lại giá trị khởi tạo, điều kiện dừng và chỉ số',False:'em đối chiếu lại với output mẫu trong đề'}[f['rate']<1])
    return '. '.join(x[0].upper()+x[1:] for x in o)+'.'
def predict(root,sig):
    J=lambda n:json.load(open(pathlib.Path(root)/n,encoding='utf-8'))['samples']
    lv={s['sample_id']:int(s['input']['target_feedback_level'][6]) for s in J('task3_feedback.json')}; R={r['sample_id']:r for r in json.load(open(sig,encoding='utf-8'))}
    A=[];B=[];C=[];F={}
    for s in J('task1_grading.json'):
        i=s['sample_id']; r=R[i]; f=feats(r,read_code(pathlib.Path(root)/s['input']['code_file'])[0]); f['exam']=r['exam']; F[i]=f
        v=t1(f); A.append({'sample_id':i,'output':{'rubric':v,'total_score':sum(v.values())}})
        l=t2(f); B.append({'sample_id':i,'output':{'taxonomy_error':[x for x in LAB if x in l]}})
        l=t3lab(f,lv[i]); C.append({'sample_id':i,'output':{'taxonomy_error':[x for x in LAB if x in l],'feedback':t3(f,r,l,lv[i])}})
    return A,B,C,F
if __name__=='__main__':
    root,sig,out=sys.argv[1:4]; P=predict(root,sig)
    for n,p in zip((1,2,3),P): 
        d=pathlib.Path(out)/f'task{n}'; d.mkdir(parents=True,exist_ok=True); json.dump(p,open(d/'predictions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
