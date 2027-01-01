# which registers can hold more than a sign-extended word (after the 16.16 products), and where that is seen
from w64 import *
from natives import N
import collections
def defs(y):
    op=y>>26;fn=y&63
    if op==0:return None if fn in(8,13,15,17,19,24,25,26,27,28,29,30,31) else (y>>11&31)
    if 8<=op<16 or 32<=op<40 or op in(24,25):return y>>16&31
    if op==17 and (y>>21&31)in(0,1,2):return y>>16&31
    return None
AT={}
WIDE={}   # (s,f): uses, filled by run
def run():
    ent=collections.defaultdict(set);ret=collections.defaultdict(bool);ret[('m',0x8001fae0)]=True;fs=[(s,f) for s in "mab" for f in STARTS[s].values() if s!="m" or game(f[0])]
    E={(s,f[0]):edges(s,f[0]) for s,f in fs}
    for rnd in range(12):
        ch=False
        for s,f in fs:
            w=W[s];b=SEG[s][0];a=f[0];lead=E[(s,a)][2];IN={a:frozenset(ent[(s,a)])};todo=[a];uses=set()
            lo={}
            while todo:
                p=todo.pop();t=set(IN[p])
                def step(p,t):
                    y=w[(p-b)//4];op=y>>26;fn=y&63;rs,rt,rd=y>>21&31,y>>16&31,y>>11&31
                    if op==0 and fn in(42,43) and (rs in t or rt in t):uses.add(p)
                    if op in(10,11) and rs in t:uses.add(p)
                    if op in(1,6,7,22,23) and rs in t:uses.add(p)
                    if op in(4,5,20,21) and (rs in t)!=(rt in t) :uses.add(p)
                    if op==0 and fn in(3,7) and rt in t:uses.add(p)
                    AT[(s,p)]=AT.get((s,p),frozenset())|t
                    d=defs(y)
                    if d:
                        t.discard(d)
                        if dbl(y)=="dsrl":t.add(d)
                        if op==0 and fn in(37,36,38,39) and ((y>>21&31)in S0 or (y>>16&31)in S0):t.add(d)
                def go(q,t):
                    nonlocal ch
                    if q in lead:
                        o=IN.get(q)
                        n=frozenset(t)|(o or frozenset())
                        if o is None or n!=o:IN[q]=n;todo.append(q)
                def callto(z,T,t):
                    nonlocal ch
                    g={r for r in t if 4<=r<=7}
                    if g-ent[(z,T)]:ent[(z,T)]|=g;ch=True
                while 1:
                    y=w[(p-b)//4];op=y>>26;S0=set(t)
                    if op==3 or op==0 and y&63==9:
                        S0=set(t);step(p+4,t)
                        r=False
                        if op==3:
                            T=0x80000000|(y&0x3ffffff)<<2;z="m" if T<0x80096400 else s;callto(z,T,t);r=ret[(z,T)]
                        t-={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25}
                        if r:t.add(2)
                        p+=8;go(p,t);break
                    if op==0 and y&63==8:
                        S0=set(t);step(p+4,t)
                        if y>>21&31==31:
                            if 2 in t and not ret[(s,a)]:ret[(s,a)]=True;ch=True
                        else:
                            for q in set(tb(s,(p-b)//4)[1]):go(q,t)
                        break
                    if op==2:
                        S0=set(t);step(p+4,t);T=0x80000000|(y&0x3ffffff)<<2
                        if T in lead:go(T,t)
                        break
                    if isbr(y):
                        step(p,t);T=p+4+4*sx(y);u=set(t);S0=set(t);step(p+4,t)
                        go(T,t)
                        if y>>16!=0x1000:go(p+8,t if op not in(20,21,22,23) else u)
                        break
                    step(p,t);p+=4
                    if p in lead:go(p,t);break
                    if p in STARTS[s]:break
            WIDE[(s,a)]=uses
        if not ch:break
    return ent,ret
if __name__=="__main__":
    e,r=run()
    print("entries",[(s,hex(a),v) for (s,a),v in e.items() if v]);print("returns",[(s,hex(a)) for (s,a),v in r.items() if v])
    for k,v in WIDE.items():
        if v:print(k[0],hex(k[1]),[hex(x) for x in sorted(v)], "ENTRY" if e[k] else "")
