"""Bộ kiểm thử tự động: biên dịch + chạy bài nộp C++ với test tự sinh (seed cố định).
Không dùng nhãn hay feedback. Kết quả: work/signals_<split>.json"""
import difflib, json, os, re, random, subprocess, sys, tempfile, pathlib
from concurrent.futures import ThreadPoolExecutor
SEED = 42
INC = "#include <bits/stdc++.h>\nusing namespace std;\n"
S_DATE = "struct Date{int day,month,year;string era;};\n"
S_GEN1 = "struct General{string name,nationality;Date born,death;int total_known_battles;string* known_battles;};\n"
S_GEN2 = "struct General{string name,nationality;Date born,death;vector<string> known_battles;};\n"
S_BAT = "struct Battle{string name,location;string from_date,to_date;int total_famous_generals;string* list_famous_generals;};\n"
S_LL = "struct Node{%s %s;Node* next;};\n"
S_BST = "struct Node{General general;Node*left;Node*right;};\n"

def strip_comments(s):
    pat = r'//[^\n]*|/\*.*?\*/|("(?:\\.|[^"\\\n])*")|(\'(?:\\.|[^\'\\\n])*\')'
    return re.sub(pat, lambda m: m.group(1) or m.group(2) or ' ', s, flags=re.S)

def read_code(p):
    raw = pathlib.Path(p).read_text(encoding='utf-8-sig', errors='replace').replace('\r\n', '\n').replace('\r','\n')
    commented = False
    if len(strip_comments(raw).strip()) < 20 and len(raw) > 60:   # nộp nhầm bản bị comment toàn bộ
        commented = True
        raw = re.sub(r'^\s*//', '', raw, flags=re.M)
        if len(strip_comments(raw).strip()) < 20:
            raw = raw.replace('/*', ' ').replace('*/', ' ')
    return raw, commented

def sh(cmd, inp=None, t=10, cwd=None):
    try:
        r = subprocess.run(['bash','-c','ulimit -v 2000000 -f 20000; exec "$@"','x']+cmd, input=inp, capture_output=True, timeout=t, cwd=cwd)
        return r.returncode, r.stdout[:2000000].decode('utf-8','replace'), r.stderr[:20000].decode('utf-8','replace')
    except subprocess.TimeoutExpired as e:
        return 'TLE', (e.stdout or b'')[:5000].decode('utf-8','replace'), ''

def gpp(src, out, d, syntax=False, extra=()):
    p = os.path.join(d, 'a.cpp' if syntax else out + '.cpp')
    open(p,'w').write(src)
    c = ['g++','-std=c++11','-w','-O0','-fno-unreachable-traps',*extra]
    try:
        r = subprocess.run(c + (['-fsyntax-only',p] if syntax else [p,'-o',os.path.join(d,out)]), capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired: return False, 'timeout'
    return r.returncode == 0, r.stderr

# ---------- đề một câu ----------
def ref_arm(n): s=str(n); return 'True' if sum(int(c)**len(s) for c in s)==n else 'False'
def ref_dup(a): u=list(dict.fromkeys(a)); return f"{len(u)}\n{' '.join(map(str,u))}"
def ref_login(a,b): return min(a[:i]+b[:j] for i in range(1,len(a)+1) for j in range(1,len(b)+1))
def gen_tests(exam):
    r = random.Random(SEED); T=[]
    if exam in ('EX02','Class03-Midterm-1'):
        core=[1634,123,153,370,371,407,9474,8208,54748,548834,1741725,10,100,200,9475,1000,12345]
        edge=[1,5,9,24678050,146511208,472335975,912985153,1000000000,999999999]
        for n in core: T.append((str(n)+'\n',ref_arm(n),'core'))
        for n in edge: T.append((str(n)+'\n',ref_arm(n),'edge'))
    elif exam=='Class03-Midterm-2':
        A=[([1,5,3,7,2,3,2,5,2,6,5,6,5,7,2,3],'core'),([5]*5,'core'),([1,2,3,4],'core'),([4,3,3,4,1],'core'),([2,2,1,1,3,3],'core')]
        A+=[([r.randint(1,12) for _ in range(r.randint(5,25))],'core') for _ in range(8)]
        A+=[([7],'edge'),([-1,-1,0,0,-5],'edge'),([0,0,0],'edge'),([0,1,0],'edge'),([10**9,-10**9,10**9],'edge'),([r.randint(-10**9,10**9) for _ in range(10000)],'edge'),([r.randint(1,5000) for _ in range(10000)],'edge')]
        for a,k in A: T.append((f"{len(a)}\n{' '.join(map(str,a))}\n",ref_dup(a),k))
    elif exam=='Class03-Final-1':
        P=[('harry','potter','core'),('tom','riddle','core'),('abc','def','core'),('zed','apple','core'),('bab','bac','core'),('abcd','bzz','core'),('john','smith','core')]
        P+=[(''.join(r.choice('abcdefgh') for _ in range(r.randint(2,8))),''.join(r.choice('abcdefgh') for _ in range(r.randint(2,8))),'core') for _ in range(12)]
        P+=[('a','a','edge'),('a','z','edge'),('z','a','edge'),('aa','a','edge'),('aaaa','aaaa','edge'),('aaaaaaaaaa','bbbbbbbbbb','edge'),('ab','b','edge'),('abb','b','edge'),('bbbb','bb','edge'),('abcdefghij','klmnopqrst','edge')]
        for a,b,k in P: T.append((f"{a} {b}\n",ref_login(a,b),k))
    return T
def judge(exp,out):
    """ok | prompt (thừa lời nhắc) | fmt (đúng nội dung, sai định dạng) | wa"""
    if [l.rstrip() for l in out.rstrip().split('\n')]==exp.split('\n'): return 'ok'
    o=out.split(); e=exp.split()
    if o==e: return 'space'
    if len(o)>=len(e) and o[-len(e):]==e: return 'prompt'
    squeeze=lambda s: re.sub(r'[^0-9a-z-]','',s.lower())
    a,b=squeeze(out),squeeze(exp)
    if a==b: return 'fmt'
    if exp in('True','False'):
        if b in a and ('false' if exp=='True' else 'true') not in a: return 'fmt'
        if a in ({'True':['1','yes'],'False':['0','no']}[exp]): return 'fmt'
    else:
        num=re.findall(r'-?\d+',out)
        if e and e[0].lstrip('-').isdigit() and (num==e or num[-len(e):]==e or num==e[1:]): return 'fmt'
        if re.sub(r'\W','',exp) and not e[0].lstrip('-').isdigit() and a.endswith(b): return 'fmt'
    return 'wa'

def run_single(exam, code, d, res):
    ok, err = gpp(code,'s',d)
    res['strict_compile']=ok; res['compile_err']=first_err(err); res['compile_log1']=log1(err)
    if not ok:
        fixed=INC+re.sub(r'\bvoid\s+main\s*\(','int main(',code)
        ok,err2=gpp(fixed,'s',d); res['lenient']=ok
        if not ok: res['compile']=False; return
    res['compile']=True
    V=exec_tests(exam,d)
    if sum(x[1]=='tle' for x in V)>=3:   # treo do biến chưa khởi tạo? thử lại với stack được gán 0 như máy chấm thường gặp
        src=open(os.path.join(d,'s.cpp')).read(); o2,_=gpp(src,'s',d,extra=['-ftrivial-auto-var-init=zero'])
        if o2:
            V2=exec_tests(exam,d)
            if sum(x[1]=='tle' for x in V2)<3: V=V2; res['uninit']=True
    res['tests']=V

def exec_tests(exam,d):
    V=[]
    for inp,exp,k in gen_tests(exam):
        rc,out,_=sh([os.path.join(d,'s')],inp.encode(),3,d)
        v='tle' if rc=='TLE' else judge(exp,out)
        if v=='wa' and isinstance(rc,int) and rc not in (0,1) and (rc<0 or rc>=128): v='re'
        V.append((k,v,inp[:60].strip(),exp[:60],out[:80]))
        if len([x for x in V if x[1]=='tle'])>=5: break
    return V

def first_err(e):
    L=[re.sub(r'^.*?:(\d+):\d+:',r'dòng \1:',l) for l in e.splitlines() if 'error' in l and 'confused by earlier errors' not in l]   # dòng này kèm đường dẫn tạm ngẫu nhiên
    return L[:3]
def log1(e):
    """Dòng lỗi g++ đầu tiên, nguyên văn (có cột, nháy ASCII), tên file đổi thành student.cpp."""
    L=[l for l in e.splitlines() if re.search(r':\d+:\d+: (fatal )?error:',l) and 'confused by earlier errors' not in l]
    return re.sub(r'^.*?:(\d+:\d+:)',r'student.cpp:\1',L[0]).translate(str.maketrans('‘’',"''")) if L else ''

# ---------- đề nhiều câu ----------
def mk_generals(path, rows): 
    open(path,'w').write("Name,Nationality,Born,Death,KnownBattles,ListOfMedals,KnownPosition,LastPosition,TotalWonBattles\n"+'\n'.join(rows)+'\n')
COMMON = r'''
#define EMIT(x) std::cout<<"\n@@"<<x<<std::endl
template<class T> T* rawnew(){ return (T*)calloc(1,sizeof(T)+64); }
static std::vector<std::vector<std::string>> CSV(const char*p){std::ifstream f(p);std::string l;std::vector<std::vector<std::string>> R;std::getline(f,l);while(std::getline(f,l)){if(l.empty())continue;std::stringstream s(l);std::string c;std::vector<std::string> r;while(std::getline(s,c,','))r.push_back(c);R.push_back(r);}return R;}
static std::vector<std::string> SPL(const std::string&s,char d){std::stringstream q(s);std::string c;std::vector<std::string> r;while(std::getline(q,c,d))r.push_back(c);return r;}
template<class D> void PD(D&d,const std::string&s){d.day=atoi(s.substr(0,2).c_str());d.month=atoi(s.substr(3,2).c_str());d.year=atoi(s.substr(6).c_str());d.era=s.substr(s.find(' ')+1);}
static std::string CL(std::string s){std::string r;for(char c:s)if(c!='\r'&&c!='\n')r+=c;while(r.size()&&r.back()==' ')r.pop_back();size_t i=0;while(i<r.size()&&r[i]==' ')i++;return r.substr(i);}
'''
G_FILL = {'Class01-Test1': r'''
static General* GEN(int&n){auto R=CSV("ref.csv");n=R.size();General*g=new General[n];for(int i=0;i<n;i++){g[i].name=R[i][0];g[i].nationality=R[i][1];PD(g[i].born,R[i][2]);PD(g[i].death,R[i][3]);auto b=SPL(R[i][4],'|');g[i].total_known_battles=b.size();g[i].known_battles=new std::string[b.size()+1];for(size_t j=0;j<b.size();j++)g[i].known_battles[j]=b[j];}return g;}
static Node* LST(int&n){General*g=GEN(n);Node*h=0,*t=0;for(int i=0;i<n;i++){Node*p=rawnew<Node>();new(&p->general)General(g[i]);p->next=0;if(!h)h=t=p;else{t->next=p;t=p;}}return h;}
static void SHOW(Node*h){int c=0;std::string o;while(h&&c++<500){o+=h->general.name+"|";h=h->next;}EMIT(o);}
''','Class02-Test1': r'''
static Battle* GEN(int&n){auto R=CSV("ref.csv");n=R.size();Battle*g=new Battle[n];for(int i=0;i<n;i++){g[i].name=R[i][0];g[i].location=R[i][1];g[i].from_date=R[i][2];g[i].to_date=R[i][3];auto b=SPL(R[i][6],';');g[i].total_famous_generals=b.size();g[i].list_famous_generals=new std::string[b.size()+1];for(size_t j=0;j<b.size();j++)g[i].list_famous_generals[j]=b[j];}return g;}
static Node* LST(int&n){Battle*g=GEN(n);Node*h=0,*t=0;for(int i=0;i<n;i++){Node*p=rawnew<Node>();new(&p->battle)Battle(g[i]);p->next=0;if(!h)h=t=p;else{t->next=p;t=p;}}return h;}
static void SHOW(Node*h){int c=0;std::string o;while(h&&c++<500){o+=h->battle.name+"|";h=h->next;}EMIT(o);}
''','Class01-Test2': r'''
static std::vector<General> GEN(){auto R=CSV("ref.csv");std::vector<General> v;for(auto&r:R){General g;g.name=r[0];g.nationality=r[1];PD(g.born,r[2]);PD(g.death,r[3]);for(auto&b:SPL(r[4],'|'))g.known_battles.push_back(b);v.push_back(g);}return v;}
static long KEY(const Date&d){long y=d.era=="BC"?-d.year:d.year;return y*10000L+d.month*100+d.day;}
static bool LESS(const General&a,const General&b){long x=KEY(a.born),y=KEY(b.born);if(x!=y)return x<y;return KEY(a.death)<KEY(b.death);}
static Node* TREE(){Node*r=0;for(auto&g:GEN()){Node*p=rawnew<Node>();new(&p->general)General(g);p->left=p->right=0;Node**q=&r;while(*q)q=LESS(g,(*q)->general)?&(*q)->left:&(*q)->right;*q=p;}return r;}
static int CNT;static void PRE(Node*h,std::string&o){if(CNT++>500)return;if(!h){o+="#|";return;}o+=h->general.name+"|";PRE(h->left,o);PRE(h->right,o);}
static void SHOW(Node*h){CNT=0;std::string o;PRE(h,o);EMIT(o);}
'''}
G_FILL['EX01']=G_FILL['Class01-Test1']
P1 = {'Class01-Test1': r'''int n=N0;General*g=prob1("%s",n);EMIT("n="<<n);if(g)for(int i=0;i<CNT0;i++){EMIT("r="<<CL(g[i].name)<<"|"<<CL(g[i].nationality)<<"|"<<g[i].born.year<<"|"<<CL(g[i].born.era)<<"|"<<g[i].death.year<<"|"<<CL(g[i].death.era)<<"|"<<g[i].born.day<<"|"<<g[i].born.month<<"|"<<g[i].total_known_battles);}EMIT("core");if(g)for(int i=0;i<CNT0;i++)EMIT("b="<<CL(g[i].known_battles[0]));EMIT("end");''',
 'Class02-Test1': r'''int n=N0;Battle*g=prob1("%s",n);EMIT("n="<<n);if(g)for(int i=0;i<CNT0;i++){EMIT("r="<<CL(g[i].name)<<"|"<<CL(g[i].location)<<"|"<<CL(g[i].from_date)<<"|"<<CL(g[i].to_date)<<"|"<<g[i].total_famous_generals);}EMIT("core");if(g)for(int i=0;i<CNT0;i++)EMIT("b="<<CL(g[i].list_famous_generals[0]));EMIT("end");''',
 'Class01-Test2': r'''std::vector<General> g=prob1("%s");int n=g.size();EMIT("n="<<n);for(int i=0;i<n&&i<60;i++){EMIT("r="<<CL(g[i].name)<<"|"<<CL(g[i].nationality)<<"|"<<g[i].born.year<<"|"<<CL(g[i].born.era)<<"|"<<g[i].death.year<<"|"<<CL(g[i].death.era)<<"|"<<g[i].born.day<<"|"<<g[i].born.month<<"|"<<g[i].known_battles.size());}EMIT("core");for(int i=0;i<n&&i<60;i++)EMIT("b="<<(g[i].known_battles.size()?CL(g[i].known_battles[0]):""));EMIT("end");'''}
P1['EX01']=P1['Class01-Test1']
FN={'EX01':'50-best-european-generals-cleaned-first-20.csv','Class01-Test1':'50-best-european-generals-cleaned-first-20.csv','Class01-Test2':'50-best-european-generals-cleaned-first-20.csv','Class02-Test1':'50-european-battles-first-20.csv'}
ENT={'EX01':'general','Class01-Test1':'general','Class01-Test2':'general','Class02-Test1':'battle'}

def rows_of(exam): 
    L=(DATA/FN[exam]).read_text(encoding='utf-8-sig').replace('\r','').strip().split('\n'); return L[0],L[1:]
def key(s): 
    d,e=s.split(' '); a,b,y=d.split('-'); y=int(y)*(-1 if e=='BC' else 1); return y*10000+int(b)*100+int(a)
def key2(s,mode):
    d,e=s.split(' '); a,b,y=map(int,d.split('-')); y0=y; y=-y if e=='BC' else y
    return {'dmy':(y,b,a),'mdy':(y,a,b),'y':(y,),'abs':(y0,b,a),'neg':(y,b*(1 if y>0 else -1),a*(1 if y>0 else -1))}[mode]
def bst_all(rows): return {bst_pre(rows,m,tie) for m in ('dmy','mdy','y','neg') for tie in (True,False)}, {bst_pre(rows,'abs',True)}
def bst_pre(rows,mode='dmy',tie=True):
    root=None
    def ins(t,r):
        if t is None: return [r,None,None]
        a,b=(key2(r[2],mode),key2(t[0][2],mode))
        i=1 if (a<b or (tie and a==b and key2(r[3],mode)<key2(t[0][3],mode))) else 2
        t[i]=ins(t[i],r); return t
    for r in rows: root=ins(root,r)
    f=lambda t:'#|' if t is None else t[0][0]+'|'+f(t[1])+f(t[2])
    return f(root)

def struct_prelude(exam, code):
    p=INC; has=lambda n: re.search(r'\bstruct\s+%s\b|\bclass\s+%s\b'%(n,n),code)
    if exam=='Class02-Test1':
        if not has('Battle'): p+=S_BAT
        if not has('Node'): p+=(S_LL%('Battle','battle')) if not has('Battle') else ''
    else:
        g2=exam=='Class01-Test2'
        if not has('Date'): p+=S_DATE
        if not has('General'): p+=S_GEN2 if g2 else S_GEN1
        if not has('Node') and not has('General'): p+=S_BST if g2 else S_LL%('General','general')
    return p
def body_len(code, fn):
    m=re.search(r'\b%s\s*\([^)]*\)\s*\{'%fn, code)
    if not m: return -1
    i=m.end(); dep=1; j=i
    while j<len(code) and dep: dep+= {'{':1,'}':-1}.get(code[j],0); j+=1
    return len(re.sub(r'\s|return[^;]*;','',code[i:j-1]))

def run_multi(exam, code, d, res):
    c=strip_comments(code)
    ok,err=gpp(code,'s',d,True); res['strict_compile']=ok; res['compile_err']=first_err(err); res['compile_log1']=log1(err)
    pre=''
    if not ok:
        cand=[INC,struct_prelude(exam,c)]
        for k,p in enumerate(cand):
            fixed=p+re.sub(r'\bvoid\s+main\s*\(','int main(',code)
            o2,_=gpp(fixed,'s',d,True)
            if o2: ok=True; pre=p; code=fixed; res['lenient']=['include','struct'][k]; break
    res['compile']=ok
    res['body']={f'P{i}':body_len(c,f'prob{i}') for i in range(1,5)}
    if not ok: return
    # struct Node khai báo thiếu nhưng không cần cho P1
    if not re.search(r'\bstruct\s+Node\b|\bclass\s+Node\b',strip_comments(code)):
        code+='\n'+(S_LL%('Battle','battle') if exam=='Class02-Test1' else S_BST if exam=='Class01-Test2' else S_LL%('General','general'))
    hdr,rows=rows_of(exam); R=[r.split(',') for r in rows]
    os.makedirs(d+'/run',exist_ok=True); w=d+'/run'
    open(w+'/'+FN[exam],'w').write('\n'.join([hdr]+rows)+'\n')
    alt=rows[3:12]+rows[0:1]
    open(w+'/input_alt.csv','w').write('\n'.join([hdr]+alt)+'\n')
    if exam=='Class01-Test2':  # thêm cặp trùng năm sinh để kiểm tra P3
        ref=rows+['Test A,X,01-01-1157 AD,01-01-1190 AD,Battle of Arsuf|Test B,None,x,x,3']
    else: ref=rows
    open(w+'/ref.csv','w').write('\n'.join([hdr]+ref)+'\n'); RR=[r.split(',') for r in ref]
    base='#include <bits/stdc++.h>\n#define main student_main_\n'+code+'\n#undef main\n'
    st={}; alias={}; crash=res['crash']={}
    fields=set(re.findall(r'\b(\w+)\s*[,;]',' '.join(re.findall(r'struct\s+\w+\s*\{([^}]*)\}',strip_comments(code)))))
    def go(tag,body,helpers=True,t=6):
        for _ in range(5):
            al=''.join(f'\n#define {a} {b}\n' for a,b in alias.items())
            o,e=gpp(base+al+COMMON+(G_FILL[exam] if helpers else '')+'\nint main(){'+body+'return 0;}\n',tag,d)
            miss=None if o else re.search(r'has no member named ‘(\w+)’',e)
            if not miss or miss.group(1) in alias: break
            near=difflib.get_close_matches(miss.group(1),fields-{miss.group(1)},1,0.6)
            if not near: break
            alias[miss.group(1)]=near[0]; res['alias']=dict(alias)
        if not o: 
            return None,('undef' if 'undefined reference' in e or 'was not declared' in e and re.search(r'‘prob\d’',e) else 'build:'+str(first_err(e)[:1]))
        rc,out,er=sh([d+'/'+tag],b'',t,w)
        m=re.search(r"what\(\):\s*(\S+)",er)
        if m: crash.setdefault(tag,m.group(1))
        elif rc in (-11,139): crash.setdefault(tag,'segfault')
        elif rc not in (0,'TLE'): crash.setdefault(tag,'abort')
        L=[x[2:] for x in out.split('\n') if x.startswith('@@')]
        return L,('tle' if rc=='TLE' else 'ok' if rc==0 else 're')
    # P1
    def chk(L,rows):
        exp=[r.split(',') for r in rows]; n=len(rows)
        got=[x[2:].split('|') for x in L if x.startswith('r=')]; nn=[x for x in L if x.startswith('n=')]
        n_ok=bool(nn) and nn[0]=='n=%d'%n
        def row_ok(g,e):
            if exam=='Class02-Test1': return g[:4]==e[:4]
            by=e[2].split(' ')[0].split('-')[2]; dy=e[3].split(' ')[0].split('-')[2]
            return g[0]==e[0] and g[1]==e[1] and g[2].lstrip('-')==by and g[3]==e[2].split(' ')[1] and g[4].lstrip('-')==dy and g[5]==e[3].split(' ')[1]
        m=sum(row_ok(g,e) for g,e in zip(got,exp)); nm=sum(g[0]==e[0] for g,e in zip(got,exp))
        bt=[x[2:] for x in L if x.startswith('b=')]
        bcol=6 if exam=='Class02-Test1' else 4; sep=';' if bcol==6 else '|'
        bm=sum(b.startswith(e[bcol].split(sep)[0]) for b,e in zip(bt,exp))
        return dict(n_ok=n_ok,match=m/n,name=nm/n,battles=bm/n)
    for tag,file,rs,n0 in [('main',FN[exam],rows,0),('alt','input_alt.csv',alt,0),('preset',FN[exam],rows,len(rows))]:
        if tag=='preset' and exam=='Class01-Test2': continue
        L,s=go('p1'+tag,'const int N0=%d;const int CNT0=%d;'%(n0,len(rs))+P1[exam]%file,False)
        st['P1_'+tag]={'st':s,**(chk(L,rs) if L is not None else {})}
    # P2
    if exam=='Class01-Test2':
        L,s=go('p2','auto v=GEN();SHOW(prob2(v));'); 
        (e,eb)=bst_all(RR); got=(L or [''])[0]
        st['P2']={'st':s,'ok':got in e,'era_bug':got in eb,'part':len(set(got.split('|'))&{r[0] for r in RR})/len(RR)}
        cnt=[]
        for y in ('1157 AD','157 BC','1800 AD','100 BC','1111 AD','15 BC'):
            L,s=go('p3','Node*r=TREE();EMIT(prob3(r,"%s"));'%y)
            if L is None: break
            q=sum(r[2].split(' ')[0].split('-')[2]==y.split()[0] and r[2].endswith(y.split()[1]) for r in RR); cnt.append(bool(L) and L[0]==str(q))
            if s=='tle':break
        st['P3']={'st':s,'ok':bool(cnt) and all(cnt),'part':sum(cnt)/max(1,len(cnt))}
        res4=[];inv=[]
        for b in ('Battle of Arsuf','Battle of Malplaquet','Battle of Berlin','Battle of France','Nowhere'):
            L,s=go('p4','Node*r=TREE();prob4(r,"%s");SHOW(r);'%b)
            if L is None: break
            keep=[r[0] for r in RR if b in r[4].split('|')]; got=[x for x in (L or ['?'])[0].split('|') if x and x!='#']
            res4.append(sorted(got)==sorted(keep) and s=='ok'); inv.append(s=='ok' and sorted(got)==sorted(r[0] for r in RR if r[0] not in keep))
            if s=='tle':break
        st['P4']={'st':s,'ok':bool(res4) and all(res4),'part':sum(res4)/max(1,len(res4)),'inverted':sum(inv)}
    else:
        nm='|'.join(r[0] for r in RR)+'|'
        L,s=go('p2','int n;auto*g=GEN(n);SHOW(prob2(g,n));'); got=(L or [''])[0]
        st['P2']={'st':s,'ok':got==nm,'part':len(set(got.split('|'))&{r[0] for r in RR})/len(RR),'empty':got==''}
        if exam=='Class02-Test1':
            cnt=[]
            for a,b in (('1900','1950'),('1600','1700'),('1812','1815'),('1914','1914'),('1000','1100'),('1500','2000')):
                L,s=go('p3','int n;Node*h=LST(n);EMIT(prob3(h,"%s","%s"));'%(a,b))
                if L is None: break
                Y=lambda s:int(s[-4:]); q={sum(int(a)<=Y(r[2]) and Y(r[3])<=int(b) for r in RR),sum(int(a)<=Y(r[2])<=int(b) for r in RR)}
                cnt.append(bool(L) and L[0] in map(str,q))
                if s=='tle':break
            st['P3']={'st':s,'ok':bool(cnt) and all(cnt),'part':sum(cnt)/max(1,len(cnt))}
            qs=[(g,[r[0] for r in RR if g in r[6].split(';')]) for g in ('Napoleon Bonaparte','Heinz Guderian','Joseph Joffre','Nobody','Franz Joseph I')]
        else:
            L,s=go('p3','int n;Node*h=LST(n);General g=prob3(h);EMIT(g.name);')
            def age(r): f=lambda s:(int(s.split(' ')[0].split('-')[2])*(-1 if s.endswith('BC') else 1)); return f(r[3])-f(r[2])
            e=max(RR,key=age)[0]; st['P3']={'st':s,'ok':bool(L) and L[0]==e and s=='ok','part':0}
            qs=[(g,[r[0] for r in RR if r[1]!=g]) for g in ('England','France','Germany','Roman Republic','Nowhere')]
        r4=[]
        for g,keep in qs:
            L,s=go('p4','int n;Node*h=LST(n);prob4(h,"%s");SHOW(h);'%g)
            if L is None: break
            r4.append(bool(L) and L[0]==''.join(x+'|' for x in keep) and s=='ok')
            if s=='tle':break
        st['P4']={'st':s,'ok':bool(r4) and all(r4),'part':sum(r4)/max(1,len(r4))}
    res['probs']=st

def one(root, s):
    i=s['input']; ex=i['exam_id']; code,com=read_code(root/i['code_file'])
    res={'sample_id':s['sample_id'],'exam':ex,'type':i['exam_type'],'all_commented':com}
    with tempfile.TemporaryDirectory() as d:
        try: (run_single if i['exam_type']=='single_problem' else run_multi)(ex,code,d,res)
        except Exception as e: res['harness_error']=repr(e)
    return res
if __name__=='__main__':
    root=pathlib.Path(sys.argv[1]); DATA=pathlib.Path(sys.argv[2]); out=sys.argv[3]
    S=json.load(open(root/'task1_grading.json',encoding='utf-8'))['samples']
    R=list(ThreadPoolExecutor(os.cpu_count()).map(lambda s:one(root,s),S))
    json.dump(R,open(out,'w'),ensure_ascii=False,indent=1); print(len(R),'mẫu;','lỗi harness:',[(r['sample_id'],r['harness_error']) for r in R if 'harness_error' in r])
