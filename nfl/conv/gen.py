"""Follows the program from its entry points and writes one Rust routine per connected piece of code."""
import sys,os,pickle,collections,struct,glob
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';sys.path[:0]=[B,B+'conv']
from units import U
import patches as PA
from dec import decode,Bad,ALL,COND
LOAD=0x1b0;XS=0x930d;IS=0x8f0b;MGR=(0x191f+LOAD,0x2d1);SW=(0x13f3+LOAD,0xe7);SW2=(0x13f3+LOAD,0x7dc)
IM=pickle.load(open(B+'images.pkl','rb'))
IM[14]=[open(B+'orig/XNOR.INT','rb').read()]*3 if os.path.exists(B+'orig/XNOR.INT') else [open(B+'g84/XNOR.INT','rb').read()]*3
# single instructions the update swaps for a switch in the settings (two-point tries off; real pass interference)
ONE={0:[(0x942a,'9090'),(0x947c,'9ad6940d93')],13:[(0x23,'e92400')]}
for u in IM:
    x=bytearray(IM[u][1])
    for a,h in ONE.get(u,[]):h=bytes.fromhex(h);x[a:a+len(h)]=h
    IM[u]=list(IM[u])[:3]+[bytes(x)]
BASE={n:(XS if n==13 else IS if n==14 else U[n]['seg']+LOAD) for n in range(15)}
POS={n:PA.base(n) if n<14 else 0x1000000 for n in range(15)}
PAR={n:U[n]['parent'] if n<13 else None for n in range(15)};PAR[13]=0;PAR[14]=0
def chain(u):
    c=[]
    while u is not None:c.append(u);u=PAR[u]
    if 0 not in c:c.append(0)
    return c
def unit_of(seg,ip,u):
    a=seg*16+ip
    for c in ([u] if u in(13,14) else [])+chain(u)+[13]:
        if c==12:continue
        o=a-BASE[c]*16
        if c in(13,14) and seg!=BASE[c]:continue
        if 0<=o<len(IM[c][0]) and (c or a<(0x196d+LOAD)*16):return c
    return None
ORDER=[1,2,0,3]           # default running game, all values changed, as in the file
D={}
def raw(u,cs,ip,v):
    k=(u,cs,ip,v)
    if k not in D:
        a=(cs-BASE[u])*16+ip;im=IM[u][v]
        try:D[k]=decode(im[a:a+16],ip) if 0<=a<len(im) else None
        except Bad as e:D[k]=None
    return D[k]
N={}                    # canonical node -> instruction
C={}
def cand(u,cs,ip):
    """the different instructions that can stand at one place, constants aside"""
    k=(u,cs,ip)
    if k in C:return C[k]
    r=[]
    for v in ORDER:
        i=raw(u,cs,ip,v)
        if i is None:continue
        for w,j in r:
            if j.size==i.size and j.name[1]==i.name[1] and all(j.b[x]==i.b[x] for x in range(i.size) if x not in i.name[1]):
                j.var|={x for x in i.name[1] if j.b[x]!=i.b[x]};break
        else:r.append((v,i))
    if (u,cs,ip)==(0,0x13f3+LOAD,0xac0):r[0][1].var={1}
    C[k]=[(u,cs,ip,v) for v,_ in r]
    for v,i in r:N[u,cs,ip,v]=i
    return C[k]
entries={};why={}
work=[];S={};bad=collections.Counter()
def add(u,cs,ip,w=''):
    c=cand(u,cs,ip&0xffff)
    if not c:bad[(u,'%04x:%04x'%(cs,ip),w)]+=1
    for n in c:
        if n not in S:S[n]=None;work.append(n)
        elif len(c)>1:pass
    return c
def enter(u,cs,ip,w=''):
    k=(u,cs,ip&0xffff);why.setdefault(k,w);c=add(*k,w);entries[k]=1;return c
def follow():
    """S[node] = (next places inside, call target, place after a call)"""
    while work:
        n=work.pop();u,cs,ip,v=n;i=N[n];nx=(ip+i.size)&0xffff;f=i.flow;s=[];call=None;ret=None
        if f in('ret','ijmp','iljmp'):pass
        elif f=='jmp':s=[i.tgt];add(u,cs,i.tgt)
        elif f in('jcc','loop'):s=[i.tgt,nx];add(u,cs,i.tgt);add(u,cs,nx)
        elif f=='call':call=(u,cs,i.tgt);enter(*call,'call');ret=nx;enter(u,cs,nx,'after')
        elif f=='icall' or f=='ilcall' or f=='int':ret=nx;enter(u,cs,nx,'after')
        elif f in('lcall','ljmp'):
            t=i.far
            if t==SW and f=='lcall':
                im=IM[u][v];a=(cs-BASE[u])*16+nx;cnt=struct.unpack_from('<H',im,a+2)[0];tg=[struct.unpack_from('<H',im,a+4+2*k)[0] for k in range(cnt+1)]
                i.cond=tg;call=(0,)+t;enter(*call,'switch')
                for x in tg:enter(u,cs,x,'case')
                s=sorted(set(tg));ret=None
            elif t==SW2 and f=='lcall':
                im=IM[u][v];a=(cs-BASE[u])*16+nx;cnt=struct.unpack_from('<H',im,a)[0];tg=[struct.unpack_from('<H',im,a+2+2*cnt+2*k)[0] for k in range(cnt+1)]
                i.cond=tg;call=(0,)+t;enter(*call,'switch')
                for x in tg:enter(u,cs,x,'case')
                s=sorted(set(tg));ret=None
            elif t==MGR:
                im=IM[u][v];a=(cs-BASE[u])*16+nx;ov=struct.unpack_from('<H',im,a)[0];i.cond=ov;call=(0,)+t;enter(*call,'mgr');ret=nx+2;enter(u,cs,ret,'thunk')
            else:
                if f=='ljmp' and u==0 and cs==0x18b4+LOAD:  # overlay entry: which part is the number before it
                    im=IM[u][v];a=(cs-BASE[u])*16+ip;ov=struct.unpack_from('<H',im,a-2)[0];w=ov if 0<ov<12 else None
                    while w is not None and not(BASE[w]<=t[0]<BASE[w]+len(IM[w][0])//16+1):w=PAR[w]
                    if t[0]==XS:w=13
                    if w is None:w=unit_of(*t,u)
                else:w=unit_of(*t,u)
                if w is None:bad[(u,'%04x:%04x'%(cs,ip),'far %04x:%04x'%t)]+=1
                else:call=(w,)+t;enter(*call,'far')
                if f=='lcall':ret=nx;enter(u,cs,nx,'after')
        else:s=[nx];add(u,cs,nx)
        S[n]=(s,call,ret)
def seed():
    enter(0,0x14a1+LOAD,1,'start');enter(0,0x13f3+LOAD,7,'c start');enter(13,XS,0x1400,'x start')
    im=IM[14][0];enter(14,IS,struct.unpack_from('<H',im,6)[0],'intro')
    for u in range(13):
        q=U[u];L=len(q['img'])
        for o,s in q['rel']:
            a=(s-q['seg'])*16+o
            for v in(1,2):
                im=IM[u][v]
                if a+2>len(im) or a<2:continue
                sg,off=struct.unpack_from('<H',im,a)[0],struct.unpack_from('<H',im,a-2)[0]
                t=unit_of(sg,off,u)
                if t is None or t==12:continue
                b=(sg-BASE[t])*16+off;c=IM[t][v][b:b+5]
                if c[:3]==b'\x55\x8b\xec' or c==b'\x9a'+struct.pack('<HH',MGR[1],MGR[0]):enter(t,sg,off,'pointer')
    for l in open(B+'extra.txt'):
        x=l.split('#')[0].split()
        if x:enter(int(x[0]),int(x[1],16),int(x[2],16),'extra')
