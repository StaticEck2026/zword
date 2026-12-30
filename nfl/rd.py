# recursive descent. addresses: (unit, linear paragraph-based) -> we key by (unit, seg, ip)
import capstone,struct,re,collections,sys
from units import U,d
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16);md.detail=True
from capstone.x86 import *
X=d[0x4b810:]
U[13]=dict(name='X',seg=None,img=X)
def code(u,seg,ip,n=16):
    if u==13:return X[ip:ip+n]
    a=(seg-U[u]['seg'])*16+ip
    return U[u]['img'][a:a+n]
def unit_of(seg,ctx):
    # which part does a segment belong to, seen from part ctx (its parents are loaded with it)
    c=ctx if ctx!=13 else 0
    while c is not None:
        if U[c]['seg']<=seg<U[c]['end']:return c
        c=U[c]['parent']
    return None
ins={};work=[];seen=set();funcs=set();ind=[];bad=[];jt={}
def add(u,seg,ip,f=False):
    k=(u,seg,ip&0xffff)
    if f:funcs.add(k)
    if k not in seen:seen.add(k);work.append(k)
def run():
    while work:
        u,seg,ip=work.pop()
        while True:
            if (u,seg,ip) in ins:break
            b=code(u,seg,ip)
            l=list(md.disasm(b,ip,1)) if b else []
            if not l:bad.append((u,seg,ip,b[:6].hex()));break
            i=l[0];ins[u,seg,ip]=i;n=ip+i.size;m=i.mnemonic
            if m=='lcall' and i.bytes[0]==0x9a:
                o,s=struct.unpack('<HH',i.bytes[1:5])
                if (s,o)==(0x191f,0x2d1):
                    ov=struct.unpack('<H',code(u,seg,n,2))[0];b2=code(u,seg,n+2,5)
                    o2,s2=struct.unpack('<HH',b2[1:5]);t=ov
                    v=t
                    while v is not None and not(U[v]['seg']<=s2<U[v]['end']):v=U[v]['parent']
                    add(v,s2,o2,True);break
                v=unit_of(s,u)
                if v is None:bad.append((u,seg,ip,'far?%04x:%04x'%(s,o)))
                else:add(v,s,o,True)
            elif m=='ljmp' and i.bytes[0]==0xea:
                o,s=struct.unpack('<HH',i.bytes[1:5]);v=unit_of(s,u)
                if v is None:bad.append((u,seg,ip,'jfar?%04x:%04x'%(s,o)))
                else:add(v,s,o,True)
                break
            elif m=='call':
                if i.bytes[0]==0xe8:add(u,seg,i.operands[0].imm,True)
                else:ind.append((u,seg,ip,i.op_str,m))
            elif m=='lcall':ind.append((u,seg,ip,i.op_str,m))
            elif m in('jmp','ljmp'):
                if i.bytes[0] in(0xeb,0xe9):add(u,seg,i.operands[0].imm)
                else:ind.append((u,seg,ip,i.op_str,m))
                break
            elif m in('ret','retf','iret','hlt'):break
            elif m[0]=='j' or m.startswith('loop'):add(u,seg,i.operands[0].imm)
            ip=n&0xffff
def seed():
    add(0,0x14a1,1,True);add(0,0x13f3,7,True)
    # every far address in the relocations that looks like a function start
    for u in range(13):
        q=U[u]
        for o,s in q['rel']:
            a=(s-q['seg'])*16+o
            v,off=struct.unpack_from('<H',q['img'],a)[0],struct.unpack_from('<H',q['img'],a-2)[0]
            t=unit_of(v,u)
            if t is None:continue
            c=code(t,v,off,3)
            if c==b'\x55\x8b\xec' or c[:1]==b'\x9a' and code(t,v,off,5)==b'\x9a\xd1\x02\x1f\x19':add(t,v,off,True)
if __name__=='__main__':
    seed();run()
    print('instructions',len(ins),'functions',len(funcs),'bytes',sum(i.size for i in ins.values()))
    print('bad',len(bad),bad[:20])
    c=collections.Counter((m,o) for *_,o,m in ind);print(len(ind),c.most_common(40))
    print(collections.Counter(i.mnemonic for i in ins.values()).most_common(120))
    for u in U:
        img=U[u]['img'];cov=set()
        for (v,s,ip),i in ins.items():
            if v==u:
                a=ip+((s-U[u]['seg'])*16 if u!=13 else 0);cov.update(range(a,a+i.size))
        P=[m.start() for m in re.finditer(rb'\x55\x8b\xec',img)];print(U[u]['name'],len(img),'covered',len(cov),'prologues not reached',len([p for p in P if p not in cov]),'of',len(P),[hex(p) for p in P if p not in cov][:8])
