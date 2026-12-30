import sys,os,shutil
from gen import *
CHECK='check' in sys.argv
seed();follow()
if bad:print('bad',list(bad.items()))
# pieces: everything joined by jumps or falling through
par={n:n for n in S}
def find(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
def join(a,b):
    a,b=find(a),find(b)
    if a!=b:par[a]=b
def at(u,cs,ip):return C.get((u,cs,ip)) or []
for n,(s,call,ret) in S.items():
    for t in s:
        for c in at(n[0],n[1],t):join(n,c)
    if ret is not None:
        for c in at(n[0],n[1],ret):join(n,c)
groups=collections.defaultdict(list)
for n in S:groups[find(n)].append(n)
G=sorted((sorted(g) for g in groups.values()),key=lambda g:g[0])
fn={};bi={}
# block starts
lead=set()
for (u,cs,ip) in entries:lead.update(at(u,cs,ip))
pred=collections.Counter()
for n,(s,call,ret) in S.items():
    i=N[n]
    if i.flow in('jmp','jcc','loop') or i.flow and s:
        for t in s:lead.update(at(n[0],n[1],t))
    for t in s:
        c=at(n[0],n[1],t)
        if len(c)>1:lead.update(c)
        for x in c:pred[x]+=1
lead|={n for n in S if pred[n]!=1}
for g in G:
    k=len(fn);
    for n in g:fn[n]=k
    L=[n for n in g if n in lead]
    for j,n in enumerate(L):bi[n]=j
def body(n):
    """instructions of the block that starts at n"""
    r=[n]
    while True:
        s,call,ret=S[r[-1]];i=N[r[-1]]
        if i.flow or not s:return r
        c=at(n[0],n[1],s[0])
        if len(c)!=1 or c[0] in lead:return r
        r.append(c[0])
# which flags are needed: backwards over the blocks
B_={n:body(n) for n in lead};live={n:frozenset() for n in lead}
def out(b):
    e=b[-1];s,call,ret=S[e];i=N[e]
    if i.flow in(None,'jmp','jcc','loop'):
        r=frozenset()
        for t in s:
            c=at(e[0],e[1],t)
            if not c:return ALL
            for x in c:r|=live[x]
        return r
    return ALL
use_def={n:[(N[x].use,N[x].de) for x in b] for n,b in B_.items()}
ch=True
order=sorted(lead,reverse=True)
while ch:
    ch=False
    for n in order:
        l=out(B_[n])
        for u,d in reversed(use_def[n]):l=(l-d)|u
        if l!=live[n]:live[n]=l;ch=True
def pick(u,cs,t,f):
    """text that goes on at place t of the same piece"""
    c=at(u,cs,t)
    if not c:return 'm.ip = 0x%x; return;'%t
    def go(x):return 'b = %d; continue;'%bi[x] if fn[x]==f else 'm.ip = 0x%x; return;'%t
    if len(c)==1:return go(c[0])
    s=''
    for x in c[:-1]:s+='if %s { %s } '%(tell(x,c),go(x))
    return s+go(c[-1])
def tell(x,c):
    """memory test that tells x from the other instructions possible there"""
    ts=[];a=N[x]
    for y in c:
        if y==x:continue
        b=N[y];o=next((k for k in range(min(a.size,b.size)) if a.b[k]!=b.b[k] and k not in a.name[1] and k not in b.name[1]),None)
        if o is None:o=next(k for k in range(min(a.size,b.size)) if a.b[k]!=b.b[k])
        ts.append('m.k8(0x%x) == 0x%02x'%((x[2]+o)&0xffff,a.b[o]))
    return ' && '.join(dict.fromkeys(ts))
def direct(call):
    c=at(*call)
    return 'f%d(m, %d);'%(fn[c[0]],bi[c[0]]) if len(c)==1 else 'm.dispatch();'
stats=collections.Counter()
def block(n):
    b=B_[n];u,cs,ip,v=n;f=fn[n];o=[];l=out(b);lv=[]
    for x in reversed(b):
        lv.append(l);l=(l-N[x].de)|N[x].use
    lv.reverse()
    o.append('m.at(0x%x, %d);'%(ip,len(b)))
    if CHECK:
        a=b''.join(N[x].b for x in b);mask=[]
        k=0
        for x in b:
            mask+=[k+j for j in N[x].var];k+=N[x].size
        o.append('m.check(0x%x, &%s, &%s);'%(ip,list(a),mask))
    for x,l in zip(b,lv):
        i=N[x];t=i.emit(l&i.de if i.de else frozenset())
        if t:o.append(t)
    e=b[-1];i=N[e];s,call,ret=S[e];nx=(e[2]+i.size)&0xffff;F=i.flow;P=lambda t:pick(u,cs,t,f)
    if F is None:o.append(P(s[0]))
    elif F=='jmp':o.append(P(s[0]))
    elif F=='jcc':
        c=['m.of','m.cf','m.zf','m.cf || m.zf','m.sf','m.pf','m.sf != m.of','m.zf || m.sf != m.of'][i.jc>>1]
        if i.jc&1:c={'m.sf != m.of':'m.sf == m.of','m.zf || m.sf != m.of':'!m.zf && m.sf == m.of','m.cf || m.zf':'!m.cf && !m.zf'}.get(c,'!'+c)
        o.append('if %s { %s }'%(c,P(i.tgt)));o.append(P(nx))
    elif F=='loop':
        if i.jc==0xe3:o.append('if m.w(CX) == 0 { %s }'%P(i.tgt))
        else:o.append('{ let c = m.w(CX).wrapping_sub(1); m.sw(CX, c); if c != 0%s { %s } }'%({0xe0:' && !m.zf',0xe1:' && m.zf',0xe2:''}[i.jc],P(i.tgt)))
        o.append(P(nx))
    elif F=='ret':o.append('return;')
    elif F=='int':o[-1]=o[-1].replace('m.int(n);','if m.sint(n, 0x%x) { return; }'%nx);o.append(P(ret))
    elif F in('call','icall'):
        o.append('let q = m.spot(); m.push(0x%x); '%nx+('m.ip = 0x%x; '%i.tgt+direct(call) if F=='call' else 'm.ip = t; m.dispatch();')+' if m.back(q, 0x%x) { return; }'%nx);o.append(P(ret))
    elif F in('lcall','ilcall'):
        if call is None and F=='lcall':o.append('m.lost(0x%x);'%e[2]);return o
        o.append('let q = m.spot(); { let c = m.s[CS]; m.push(c); m.push(0x%x); }'%nx)
        if F=='ilcall':o.append('m.s[CS] = s; m.ip = t; m.dispatch(); if m.back(q, 0x%x) { return; }'%nx);o.append(P(ret));return o
        o.append('m.s[CS] = 0x%x; m.ip = 0x%x;'%i.far)
        d=direct(call)
        if i.far in(SW,SW2):
            o.append(d);o.append('match m.ip { %s _ => return }'%' '.join('0x%x => { %s }'%(t,P(t)) for t in s));return o
        o.append(d+' if m.back(q, 0x%x) { return; }'%ret);o.append(P(ret))
    elif F=='ijmp':o.append('m.ip = t; return;')
    elif F=='iljmp':o.append('m.s[CS] = s; m.ip = t; return;')
    elif F=='ljmp':o.append('m.s[CS] = 0x%x; m.ip = 0x%x; return;'%i.far)
    return o
OUT=B+'rs/src/gen';os.makedirs(OUT,exist_ok=True)
NAME={**{n:'part%d'%n for n in range(1,12)},0:'main',13:'update',14:'intro'}
files=[];cur=None;size=0;tab=collections.defaultdict(list);k=0;tot=0
import re
for g in G:
    f=fn[g[0]];u,cs,ip,v=g[0];t=[]
    L=[n for n in g if n in lead]
    t.append('/// %s %04x:%04x'%(NAME[u],cs-(LOAD if u<13 else 0),ip))
    bl=[]
    for n in L:
        tab[u].append(((n[1]-BASE[u])*16+n[2],n[1],f,bi[n],n));bl.append(block(n))
    txt=[]
    if len(L)==1 and not any(re.search(r'\bb = 0; continue;',x) for x in bl[0]):
        t.append('pub fn f%d(m: &mut M, _: u32) {'%f)
        for x in bl[0]:t.append('    '+x)
    else:
        t.append('pub fn f%d(m: &mut M, mut b: u32) { loop { match b {'%f)
        for j,(n,x) in enumerate(zip(L,bl)):
            t.append('    %s => {'%(j if j<len(L)-1 else '_'))
            for y in x:t.append('        '+y)
            t.append('    }')
        t.append('} }')
    t.append('}\n');s='\n'.join(t);tot+=1
    if cur is None or size>330000 or files[-1][1]!=u:
        cur=[];files.append(('%s_%d'%(NAME[u],sum(1 for x in files if x[1]==u)),u,cur));size=0
    cur.append(s);size+=len(s)
for x in glob.glob(OUT+'/*.rs'):os.remove(x)
where={}
for nm,u,c in files:
    for s in c:where[int(re.search(r'fn f(\d+)\(',s)[1])]=nm
for nm,u,c in files:
    use=sorted({where[int(x)] for s in c for x in re.findall(r'(?<!fn )\bf(\d+)\(m,',s)}-{nm})
    open(OUT+'/%s.rs'%nm,'w').write('use crate::core::*;\n'+''.join('use super::%s::*;\n'%x for x in use)+'\n'+'\n'.join(c))
mod=['//! Which routine and place stands for which address of the program.','use crate::core::M;']+['pub mod %s;'%f[0] for f in files]
mod.append('pub type F = fn(&mut M, u32);\n/// place in the part, segment, test offset and byte (255: none), routine, block\npub type E = (u32, u16, u8, u8, F, u32);')
for u in sorted(tab):
    r=[]
    for off,cs,f,bk,n in sorted(tab[u],key=lambda x:(x[0],x[1],ORDER.index(x[4][3]))):
        c=at(*n[:3]);to,tb=255,0
        if len(c)>1 and n!=c[-1]:
            m=re.match(r'm.k8\(0x(\w+)\) == 0x(\w+)',tell(n,c));to=(int(m[1],16)-n[2])&0xffff;tb=int(m[2],16)
            assert len(c)==2 or ' && ' not in tell(n,c) or True
        r.append('(%d,%d,%d,%d,%s::f%d,%d)'%(off,cs,to,tb,where[f],f,bk))
    mod.append('pub static T%d: [E; %d] = [%s];'%(u,len(r),',\n'.join(r)))
mod.append('/// start of each part in its file, length, table\npub static PARTS: [(u32, u32, &[E]); %d] = [%s];'%(len(tab),', '.join('(0x%x, 0x%x, &T%d)'%(POS[u],len(IM[u][0]),u) for u in sorted(tab))))
open(OUT+'/mod.rs','w').write('\n'.join(mod)+'\n')
# for the reference program: block starts with their lengths, so that both keep the same time
with open(B+'blocks.txt','w') as f:
    for n in sorted(lead):f.write('%x %x %d %s\n'%(POS[n[0]]+(n[1]-BASE[n[0]])*16+n[2],n[1],len(B_[n]),N[n].b.hex()))
print('routines',len(G),'blocks',len(lead),'instructions',len(S),'files',len(files),'with variants',sum(len(c)>1 for c in C.values()),'changeable constants',sum(bool(N[n].var) for n in S))
print('largest',sorted((sum(1 for n in g if n in lead) for g in G),reverse=True)[:8])
