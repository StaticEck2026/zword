# MMC3 6502 tracer: follows code from the vectors with the two swappable banks tracked.
# Location of code = (bank, cpu address). $8000 is bank 14 and $E000 bank 15 always;
# $A000 = R7, $C000 = R6.
import sys,collections,threading,pickle,re
src=open(__file__.replace("nestrace","dis")).read()
exec(src[src.index("N="+chr(34)*3):src.index("ok=lambda")])
sys.setrecursionlimit(200000);threading.stack_size(512<<20)
prg=open(sys.argv[1],"rb").read()[16:16+131072]
ram=open(sys.argv[1].rsplit('/',1)[0]+'/ram.bin','rb').read();assert len(ram)==8192
RAM=16
prg=prg+ram
class S: pass
def bankof(a,r7,r6):
    s=a>>13
    if 0x6a40<=a<=0x7fe3:return RAM
    return {4:14,5:r7,6:r6,7:15}.get(s,None)
def rd(b,a): return prg[b*0x2000+(a&0x1fff)]
ins={};fn={};calls=collections.defaultdict(set);sites={};tabs={};unres=collections.defaultdict(set);bad=set();vecs=collections.defaultdict(set);memo={};ptr={};cells=collections.defaultdict(set);badby=collections.defaultdict(set);odd=set();conf=collections.defaultdict(set);entrycfg=collections.defaultdict(set);edges=collections.defaultdict(set);switch=collections.defaultdict(set)
def const(v): return isinstance(v,int)
def get(a,cfg):
    b=bankof(a,*cfg)
    return b if const(b) else None
def analyze(f,cfg):
    """f=(bank,addr). returns set of exit cfgs"""
    k=(f,cfg)
    if k in memo:return memo[k]
    memo[k]={cfg};fn.setdefault(f,None);entrycfg[f].add(cfg)
    ex=set();seen=set();w=[(f[1],cfg,(None,None,None),(),())]
    while w:
        a,c,(A,X,Y),stk,zp=w.pop()
        while True:
            key=(a,c,A,X,Y,stk,zp)
            if key in seen or len(seen)>60000:break
            seen.add(key)
            b=get(a,c)
            if b is None: unres[a].add((f,"flow"));break
            o=rd(b,a);m=N[o]
            if m in(".","BRK"):bad.add((b,a));badby[(b,a)].add((f,cfg,c));break
            n=L[mode(o)];md=mode(o)
            if a+n>0x10000 or get(a+n-1,c) is None:badby[(b,a)].add((f,cfg,c));bad.add((b,a));break
            raw=bytes(rd(get(a+i,c),a+i) for i in range(n))
            v=0 if n==1 else raw[1] if n==2 else raw[1]|raw[2]<<8
            if md=="rel":v=a+2+(v-256 if v>127 else v)
            ins[(b,a)]=(m,md,v,n,raw)
            conf[f].add((b,a))
            z=dict(zp);nx=a+n
            # data flow
            if m in("LDA","LDX","LDY"):
                if md=="imm":r=v
                elif md=="abs" and v==0x312:r=c[0]
                elif md=="abs" and v==0x313:r=c[1]
                elif md in("abx","aby") and v>=0x6a40:r=("t",get(v,c),v)
                elif md=="zp" and v in z:r=z[v]
                else:r=None
                if m=="LDA":A=r
                elif m=="LDX":X=r
                else:Y=r
            elif m=="TAX":X=A
            elif m=="TAY":Y=A
            elif m=="TXA":A=X
            elif m=="TYA":A=Y
            elif m=="TSX":X=None
            elif m=="TXS":stk=()
            elif m in("INX","DEX"):X=None
            elif m in("INY","DEY"):Y=None
            elif m in("ADC","SBC","AND","ORA","EOR") or(m in("ASL","LSR","ROL","ROR") and md=="imp"):A=None
            elif m=="PHA":stk=stk+(A,)
            elif m=="PHP":stk=stk+("p",)
            elif m in("PLA","PLP"):
                q=stk[-1] if stk else None;stk=stk[:-1]
                if m=="PLA":A=q
            elif m in("STA","STX","STY"):
                r={"STA":A,"STX":X,"STY":Y}[m]
                if md=="zp":
                    if isinstance(r,tuple):z[v]=r
                    else:z.pop(v,None)
                elif md=="abs" and 0x318<=v<=0x31b:z[v]=r
                elif md=="abs" and 0x6900<=v<0x6a40 and r is not None:cells[v].add((b,a,r))
                elif md=="abs" and 0x8000<=v<0xa000:
                    if v&1==0:z["sel"]=r
                    else:
                        s=z.get("sel")
                        if const(s) and s&7 in(6,7):
                            r=r&15 if const(r) else r if isinstance(r,str) else None
                            c=(c[0],r) if s&7==6 else(r,c[1]);switch[(b,a)].add((s&7,r))
                for lo in(0x318,0x31a):
                    if const(z.get(lo)) and const(z.get(lo+1)):
                        vecs[lo].add((z[lo]|z[lo+1]<<8,c));z.pop(lo);z.pop(lo+1)
            elif m in("INC","DEC","ASL","LSR","ROL","ROR") and md=="zp":z.pop(v,None)
            zp=tuple(sorted(z.items(),key=str)) 
            if md=="rel":
                w.append((v,c,(A,X,Y),stk,zp))
            elif m=="JSR":
                if v==0xaec2 and get(v,c)==2:   # calls jmp ($00f7), its pointer read from a table
                    lo,hi=z.get(0xf7),z.get(0xf8)
                    if isinstance(lo,tuple):
                        ts=[]
                        for i in range({0xaec5:1,0x6f2c:20}[lo[2]]):
                            t=rd(lo[1],lo[2]+2*i)|rd(lo[1],lo[2]+2*i+1)<<8;tb=get(t,c)
                            ts.append((tb,t) if tb is not None and t>=0x6a40 and N[rd(tb,t)] not in(".","BRK") else(None,t))
                        tabs[(2,0xaec2,lo[2])]=(lo[1],lo[2],hi[2],2,ts)
                        ts=[t for t in ts if t[0] is not None]
                        for t in ts:calls[t].add((2,0xaec2));analyze(t,c)
                if v in(0xfb97,0xfba8):
                    t=(15,v);fn.setdefault(t,None);calls[t].add((b,a));edges[f].add((a,t));analyze(t,c)
                    r=A&15 if const(A) else A if isinstance(A,str) else None
                    if (b,a)==(2,0xa4a0):r=12   # read from $A57B: 0C 0C 0C
                    c=(r,c[1]) if v==0xfb97 else(c[0],r);switch[(b,a)].add((7 if v==0xfb97 else 6,r))
                    a=nx;continue
                if v==0xe00d and const(X) and const(Y):vecs[0x318].add((X|Y<<8,c))
                tb=get(v,c)
                if tb is None:
                    unres[v].add(((b,a),str(bankof(v,*c))));A=X=Y=None;zp=();a=nx;continue
                t=(tb,v);calls[t].add((b,a));edges[f].add((a,t))
                out=analyze(t,c)
                for q in list(out)[1:]:w.append((nx,q,(None,)*3,stk,()))
                c=list(out)[0];A=X=Y=None;zp=()
            elif m=="JMP" and md=="abs":
                if v==a:break
                a=v;continue
            elif md=="ind":
                lo,hi=z.get(v),z.get(v+1)
                if v in(0x318,0x31a):
                    odd.add(("vector jump",hex(a)));break
                if (b,a)==(16,0x7418):lo,hi=("t",16,0x74c6),("t",16,0x74c9)  # copied to $69EA by $7492
                if not(isinstance(lo,tuple) and isinstance(hi,tuple)):
                    if (b,a)==(2,0xaec2):break
                    ptr[(b,a)]=v;odd.add(("untabled",hex(a),str(lo),str(hi)));break
                lb,la=lo[1],lo[2];ha=hi[2];ts=[]
                if lb is None:unres[la].add(((b,a),"table"));break
                step=1 if ha-la!=1 else 3 if (b,a)==(14,0x8eed) else 2
                cnt=ha-la if ha-la!=1 else 64
                for i in range(cnt):
                    if ha-la==1 and any(t[1]>la and la+i*step>=t[1] and t[0]==lb for t in ts):break
                    t=rd(lb,la+i*step)|rd(lb,ha+i*step)<<8;tb=get(t,c)
                    if t<0x6a40 or (lb,la+i*step) in ins or tb is None or N[rd(tb,t)] in(".","BRK"):
                        if step==1:ts.append((None,t));continue
                        break
                    ts.append((tb,t))
                if len(ts)>=len(tabs.get((b,a),(0,)*4+([],))[4]):tabs[(b,a)]=(lb,la,ha,step,ts)
                for t in ts:
                    if t[0] is not None:
                        calls[t].add((b,a));edges[f].add((a,t));ex|=analyze(t,c)
                break
            elif m in("RTS","RTI"):
                if stk:odd.add(("return with pushes",hex(a),str(stk)[:80]))
                ex.add(c);break
            a=nx
    memo[k]=ex or {cfg}
    return memo[k]
def main():
    names={}
    w15=lambda x:rd(15,x)|rd(15,x+1)<<8
    analyze((15,w15(0xfffc)),(None,None));names[(15,w15(0xfffc))]="RESET"
    for x,nm in((0xfffa,"NMI"),(0xfffe,"IRQ")):
        analyze((15,w15(x)),("e7","e6"));names[(15,w15(x))]=nm
    before=set(fn)
    for t,c in(((14,0x9810),(1,"e6")),((14,0x9924),(1,"e6")),((15,0xe094),("e7","e6")),((15,0xe3dd),("e7","e6")),((3,0xbbbf),(3,"e6"))):analyze(t,c)
    extra=set(fn)-before
    done=set()
    while True:
        new=[(lo,t,c) for lo,s in vecs.items() for t,c in s if (lo,t) not in done]
        if not new:break
        for lo,t,c in new:
            done.add((lo,t))
            tb=get(t,("e7","e6"))
            if tb is None:tb=get(t,c)
            if tb is None:unres[t].add(("vec",hex(lo)));continue
            f=(tb,t);cc=("e7","e6")
            if t>>13==5:cc=(tb,"e6")
            if t>>13==6:cc=("e7",tb)
            analyze(f,cc);names.setdefault(f,("NMI" if lo==0x318 else "IRQ")+"_handler_%04X"%t)
    print("ptr",{hex(k[1]):hex(v) for k,v in ptr.items()});print("cells",{hex(k):sorted(map(str,v)) for k,v in cells.items()})
    print("badby",{str(k):[str(x) for x in v][:3] for k,v in badby.items()})
    # physical overlaps
    by=collections.Counter()
    for (b,a),i in ins.items():by[b]+=i[3]
    own={};ov=0
    for (b,a),i in ins.items():
        for q in range(i[3]):
            if own.setdefault((b,a+q),a)!=a:ov+=1
    print("functions",len(fn),"instructions",len(ins),"bytes",sum(by.values()),dict(sorted(by.items())),"overlap",ov)
    print("bad",[(b,hex(a)) for b,a in bad]);print("vecs",{hex(k):sorted({hex(t) for t,_ in v}) for k,v in vecs.items()})
    print("unresolved",{hex(k):[str(x) for x in v][:4] for k,v in unres.items()});print("odd",odd)
    for k,(lb,la,ha,st,ts) in sorted(tabs.items()):print("table",hex(k[1]),lb,hex(la),hex(ha),st,len(ts),["%s:%04X"%(t[0],t[1]) for t in ts][:45])
    pickle.dump(dict(extra=extra,ins=ins,fn=set(fn),calls=dict(calls),tabs=tabs,names=names,body=dict(conf),edges=dict(edges),switch=dict(switch),vecs=dict(vecs)),open(sys.argv[2],"wb"))
t=threading.Thread(target=main);t.start();t.join()
