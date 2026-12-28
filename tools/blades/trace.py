"""Follows the program through its eight parts. (part,address) -> instruction; the part that is always there is number 7. Writes trace.pkl."""
import pickle,collections,glob,numpy as np,sys
from op import *;from rom import prg
R=lambda b,a:prg[(b if a<0xc000 else 7)*0x8000+(a&0x7fff)];W2=lambda b,a:R(b,a)|R(b,a+1)<<8
ins={};calls=collections.defaultdict(set);fn=set();tabs={};odd=[];bad=set();seenc=set();low=collections.defaultdict(set)
cov=np.zeros(0x42000,"u1");dc=set()
for f in glob.glob("cov/h*.pkl"):r=pickle.load(open(f,"rb"));cov|=r[0][:0x42000];dc|=set(r[1])
W=[];N_=lambda c,a:(c if a<0xc000 else 7,a)
def go(c,a,call=None):
    """c: which part is switched in"""
    k=N_(c,a);targets.add(k)
    if call:fn.add(k);calls[k].add(call)
    if (c,a) not in seenc:seenc.add((c,a));W.append((c,a))
def const_y(c,a,n=8):
    Y=A=None
    for q in range(a-n,a):
        i=ins.get(N_(c,q))
        if not i:continue
        m,k,v,l,_=i
        if m=="LDY":Y=v if k=="imm" else None
        elif m=="LDA":A=v if k=="imm" else None
        elif m=="TAY":Y=A
        elif m in("INY","DEY","JSR"):Y=None
    return Y
TJ=0xc79a
def table(c,a):
    """addresses that follow a call of the table jump; ends where the first of them begins or known code starts"""
    o=[];i=a
    while True:
        if any(i<=x<i+2 or a<=x<=i for x in o if (x>=0xc000)==(a>=0xc000)) or N_(c,i) in ins:break
        v=W2(c,i)
        if v<0x8000 or N[R(c,v)] in(".","BRK"):break
        o.append(v);i+=2
        if len(o)>64:break
    return o
late=[];ends={};targets=set()
def always(c,a):
    """a branch that is taken every time: the value just loaded, or the opposite branch before it, decides"""
    m=ins[N_(c,a)][0];q=a
    for _ in range(6):
        if N_(c,q) in targets:return False
        p=[x for x in(q-1,q-2,q-3) if N_(c,x) in ins and ins[N_(c,x)][3]==q-x]
        if len(p)!=1:return False
        q=p[0];o,k,v,l,_r=ins[N_(c,q)]
        if (o,m) in(("BNE","BEQ"),("BEQ","BNE"),("BCC","BCS"),("BCS","BCC"),("BMI","BPL"),("BPL","BMI")):return True
        if o in("LDA","LDX","LDY"):
            if k!="imm":return False
            return m=="BEQ" and v==0 or m=="BNE" and v!=0 or m=="BPL" and v<128 or m=="BMI" and v>127
        if o in("SEC","CLC"):
            if m in("BCS","BCC"):return (o,m) in(("SEC","BCS"),("CLC","BCC"))
            continue
        if o in("STA","STX","STY","PHA") :continue
        return False
    return False
def run():
    while W:
        c,a=W.pop()
        while True:
            k=N_(c,a)
            if a>=0xffd0 or a<0x8000:bad.add(k);break
            m,md,v,l,raw=dec(prg,k[0],a)
            if m in(".","BRK"):bad.add(k);break
            ins[k]=(m,md,v,l,raw);n=a+l
            if md=="rel":
                go(c,v)
                if always(c,a):ends[k]=(c,a);break
            if m=="JSR":
                if v==TJ:late.append((c,a));break
                go(c,v,k)
                if a>=0xc000 and v<0xc000:low[k].add(c)
                if v in(0xc2f1,0xc2f7):
                    y=const_y(c,a)
                    if y is None:odd.append(("part?",c,hex(a)));
                    else:
                        c=y
                elif v==0xc304:c=6
            if m=="JMP":
                if md=="ind":
                    if k==(6,0x8359):
                        tabs[k]=[W2(6,0x876d+2*i) for i in range(20)]
                        for x in tabs[k]:go(6,x)
                    elif k==(6,0x88ba):
                        tabs[k]=[W2(6,0x88bd+2*i) for i in range(7)]
                        for x in tabs[k]:go(6,x)
                    elif a!=0xc7ac:odd.append(("ind",c,hex(a),hex(v)))
                    break
                go(c,v)
                if a>=0xc000 and v<0xc000:low[k].add(c)
                break
            if m in("RTS","RTI"):break
            a+=l
            if (c,a) in seenc:break
            seenc.add((c,a))
go(0,0xc1c5,"start");go(0,0xc204,"picture")
run()
for p in np.flatnonzero(cov&1):
    b,a=int(p)>>15,0x8000+(int(p)&0x7fff)
    if (b,a) not in ins and not late:
        pass
for rnd in range(60):
    L=sorted(set(late));late=[];n0=len(ins)
    for c,a in L:
        k=N_(c,a);t=table(c,a+3);old=tabs.get(k)
        tabs[k]=t;late.append((c,a))
        for x in t:go(c,x,k)
    run()
    again=[(k,ca) for k,ca in ends.items() if not always(*ca)]
    for k,(c,a) in again:
        del ends[k];go(c,a+2)
    run()
    late=sorted(set(late))
    if len(ins)==n0 and len(late)==len(L) and not again:break
if __name__=="__main__":
    seen=[(int(p)>>15,0x8000+(int(p)&0x7fff)) for p in np.flatnonzero(cov&1)]
    print("instructions",len(ins),[sum(1 for p in ins if p[0]==b) for b in range(8)],"routines",len(fn),"played",len(seen),"but unknown",[(b,hex(a)) for b,a in seen if (b,a) not in ins][:12])
    print("bad",[(b,hex(a)) for b,a in sorted(bad)]);print("odd",sorted(set(odd),key=str))
    print("several parts",[(hex(k[1]),v) for k,v in low.items() if len(v)>1])
    for k,L in sorted(tabs.items()):print("table %d:%04X"%k,len(L)," ".join("%04X"%x for x in L))
    pickle.dump(dict(ins=ins,fn=fn,calls=dict(calls),tabs=tabs,low=dict(low),ends=ends),open("trace.pkl","wb"))
