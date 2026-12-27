"""Follows the program through its four banks. (bank,address) -> instruction. Writes trace.pkl (same form as for Star Wars)."""
import pickle,collections,glob,numpy as np,sys
from op import *
prg=open("rom/digger.nes","rb").read()[16:];R=lambda b,a:prg[b*0x8000+(a&0x7fff)];W2=lambda b,a:R(b,a)|R(b,a+1)<<8
ins={};calls=collections.defaultdict(set);fn=set();tabs={};odd=[];states=set();S54=set();bad=set()
cov=np.zeros(0x20000,"u1");dc=set()
for f in glob.glob("cov/h*.pkl"):r=pickle.load(open(f,"rb"));cov|=r[0][:0x20000];dc|=r[1]
W=[]
def add(b,a,call=None):
    fn.add((b,a));W.append((b,a))
    if call:calls[(b,a)].add(call)
def const_before(b,a,n=14):
    """registers with fixed values just before a (walk forward over the last straight instructions known)"""
    ps=[p for p in ins if p[0]==b and a-n<=p[1]<a];A=X=Y=None
    for p in sorted(ps):
        m,k,v,l,_=ins[p]
        if m=="LDA":A=v if k=="imm" else None
        elif m=="LDX":X=v if k=="imm" else None
        elif m=="LDY":Y=v if k=="imm" else None
        elif m in("TAX",):X=A
        elif m in("TAY",):Y=A
        elif m in("INX","DEX"):X=None
        elif m in("INY","DEY"):Y=None
        elif m in("ADC","SBC","AND","ORA","EOR","PLA","TXA","TYA") or m in("ASL","LSR","ROL","ROR") and k=="imp":A=None
        elif m in("JSR","JMP","RTS"):A=X=Y=None
    return A,X,Y
def table(b,a):
    """jump table read just before the JMP ( ) at a"""
    ps=[ins[(b,q)] for q in range(a-20,a) if (b,q) in ins];t=[v for m,k,v,l,_ in ps if m=="LDA" and k in("abx","aby")]
    if len(t)<2 or t[-1]-t[-2]!=1:return None
    t=t[-2];o=[];i=t
    while True:
        if any(t<x<=i for x in o) or (b,i) in ins or cov[b*0x8000+i-0x8000]&1:break
        v=W2(b,i)
        if v<0x8000 or N[R(b,v)] in(".","BRK"):break
        o.append(v);i+=2
    return t,o
def run():
    while W:
        b,a=W.pop()
        while (b,a) not in ins:
            if a>=0xffe0 or a<0x8000:bad.add((b,a));break
            m,k,v,l,raw=dec(prg,b,a)
            if m in(".","BRK"):bad.add((b,a));break
            ins[(b,a)]=(m,k,v,l,raw)
            if k=="rel":W.append((b,v))
            if m=="JSR":
                if v==0x100:late.append((b,a))
                else:add(b,v,(b,a))
            if m=="JMP":
                if k=="ind":late.append((b,a))
                elif v>=0x8000:W.append((b,v))
                else:odd.append(("jmp",b,hex(a),hex(v)))
            if m in("JMP","RTS","RTI"):break
            a+=l
late=[];tr={}
add(0,0x8025);add(0,0x805b);states.add(0x80e6);add(0,0x80e6)
for x,y in dc:
    x,y=int(x),int(y)
    # x: place of the call, y: target (addresses in the program store)
for p in np.flatnonzero(cov&1):W.append((int(p)>>15,0x8000+(int(p)&0x7fff)))
run()
for rnd in range(20):
    L=late;late=[];n0=len(ins)
    for b,a in L:
        m,k,v,l,raw=ins[(b,a)]
        if m=="JSR":
            A,X,Y=const_before(b,a)
            if A is None or X is None:odd.append(("call",b,hex(a),A,X));continue
            tr[(b,a)]=(X,0x8000+A);add(X,0x8000+A,(b,a))
        elif v==0x54:
            t=(0xa5a5,sorted({W2(0,x) for x in range(0xa5a5,0xa703,2)}-{0}));tabs[(b,a)]=(b,t[0],t[0]+1,2,[(b,x) for x in t[1]])
            for x in t[1]:add(b,x,(b,a))
        elif v==0:pass
        else:
            t=table(b,a)
            if (b,a)==(1,0x859a):t=(0x859d,[W2(1,x) for x in range(0x859d,0x85a7,2)])
            if (b,a)==(3,0xf61c):t=(0xf650,sorted({W2(3,W2(3,x)+2) for x in range(0xf650,0xf680,2)}))
            if not t:odd.append(("table",b,hex(a)));continue
            tabs[(b,a)]=(b,t[0],t[0]+1,2,[(b,x) for x in t[1]])
            for x in t[1]:add(b,x,(b,a))
    # places kept as a next state: X/Y or A pairs written to 0/1, 19/1a, 54/55, or passed to 8197/823d
    for (b,a),(m,k,v,l,raw) in list(ins.items()):
        if b!=0:continue
        if m in("JMP","BNE","BEQ") and v in(0x8197,0x823d) or a in(0x8197,0x823d):
            A,X,Y=const_before(b,a)
            if X is None or Y is None:odd.append(("state",hex(a)));continue
            t=X|Y<<8
            if t not in states:states.add(t);add(0,t)
        if m=="STA" and k=="zp" and v in(0x01,0x1a,0x55):
            A=const_before(b,a,5)[0];q=[p for p in range(a-12,a) if ins.get((b,p),("",))[0]=="STA" and ins[(b,p)][2]==v-1]
            B=const_before(b,q[-1],5)[0] if q else None
            if A and B is not None:
                t=B|A<<8
                if v==0x55:S54.add(t)
                else:states.add(t)
                if (b,t) not in fn:add(0,t)
            else:odd.append(("pair",hex(a),v))
    states.add(0x83af);add(0,0x83af) if (0,0x83af) not in fn else 0
    for i in range(5):
        t=W2(0,0x85f3+2*i);states.add(t);
        if (0,t) not in fn:add(0,t)
    run()
    if len(ins)==n0 and not late:break
if __name__=="__main__":
    seen=[(int(p)>>15,0x8000+(int(p)&0x7fff)) for p in np.flatnonzero(cov&1)]
    print("instructions",len(ins),[sum(1 for p in ins if p[0]==b) for b in range(4)],"routines",len(fn),"played but unknown",[p for p in seen if p not in ins][:5])
    print("bad",[(b,hex(a)) for b,a in bad]);print("odd",sorted(set(odd),key=str))
    print("states",[hex(x) for x in sorted(states)]);print("54:",[hex(x) for x in sorted(S54)])
    for k,(b,t,h,s,L) in sorted(tabs.items()):print("table %d:%04X at %04X"%(k+(t,)),len(L),[hex(x[1]) for x in L])
    pickle.dump(dict(ins=ins,fn=fn,calls=dict(calls),tabs=tabs,tr=tr,states=states,s54=S54),open("trace.pkl","wb"))
