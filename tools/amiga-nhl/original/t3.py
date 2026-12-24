# grow the trace: pointer tables, pushed addresses, and code that follows a terminator
from t2 import *
RNG=((0x76b2,0x1b000),(0xf6000,0xffb10))
inr=lambda a:any(l<=a<h for l,h in RNG) and not a&1
REJ={}
def rej(a,x,n):REJ[a]=(hex(x),n)
def valid(t,a,strict):
    """dry run from a: only sane instructions, agrees with known code"""
    s=T();s.run([a])
    if s.bad or len(s.ins)<strict:return rej(a,s.bad[0] if s.bad else a,1)
    starts=set(t.ins)
    for x,v in s.ins.items():
        if x not in starts and any(y in starts for y in ()):return rej(a,x if 's' in dir() and s.ins else a,2)
        if x in OWN and OWN[x]!=x:return rej(a,x if 's' in dir() and s.ins else a,3)
        if v[1].startswith(("ori.b",)) and v[2].startswith("#$0,"):return rej(a,x if 's' in dir() and s.ins else a,4)
        if "[" in v[2] or v[1] in("illegal","stop","reset","rtr","trapv","chk.w","chk2","cmp2.b") :return rej(a,x if 's' in dir() and s.ins else a,5)
        for r in re.findall(r"\$([0-9a-f]{5,8})\.l",v[2]):
            r=int(r,16)&0xffffff
            if N<=r<0xa00000 or 0xa20000<=r<0xc00000 or 0xc00020<=r<0xff0000 or r>0xffffff:return rej(a,x if 's' in dir() and s.ins else a,6)
            if r&1 and not v[1].endswith("b") and v[1][:3]not in("lea","pea"):return rej(a,x if 's' in dir() and s.ins else a,7)
        if v[1] in("jsr","jmp") and v[2].startswith("$") and v[2].endswith(".l"):
            if not inr(int(v[2][1:-2],16)) and int(v[2][1:-2],16)>0x400:return rej(a,x if 's' in dir() and s.ins else a,8)
    return s
def own(t):
    global OWN;OWN={}
    for a,v in t.ins.items():
        for k in range(a,a+v[0],2):OWN[k]=a
    for a,(n,_) in t.inl.items():
        for k in range(a,a+n):OWN[k]=-1
def grow(verbose=True):
    t=T();t.run(V+[0x117b2+W(0x117b2+2*i) for i in range(16)]+[0x1a60a+W(0x1a60a+2*i) for i in range(8)]+[0x1acc0],);own(t);why={}
    while 1:
        n0=len(t.ins)
        # runs of >=3 longs pointing at plausible code
        c=collections.Counter()
        for lo,hi in RNG:
            a=lo
            while a<hi:
                if a in OWN or a&1:a+=2;continue
                k=0
                while a+4*k+4<=hi and inr(L(a+4*k)):k+=1
                if k>=3:
                    for q in range(k):c[L(a+4*q)]+=1;why.setdefault(L(a+4*q),("table",a))
                    a+=4*k
                else:a+=2
        # long immediates
        for a,v in list(t.ins.items()):
            for r in re.findall(r"#\$([0-9a-f]{4,6})\b",v[2]):
                r=int(r,16)&0xffffff
                if v[1].endswith(".l") and inr(r):c[r]+=1;why.setdefault(r,("imm",a))
            if v[1][:3]=="pea" or v[1][:3]=="lea":
                m=re.match(r"\$([0-9a-f]+)(\.l|\(pc\))",v[2])
                if m and inr(int(m[1],16)):c[int(m[1],16)]+=1;why.setdefault(int(m[1],16),("lea",a))
        # after a terminator
        for a,v in list(t.ins.items()):
            if v[1].split(".")[0] in("rts","rte","jmp","bra"):
                e=a+v[0]
                if e not in OWN and inr(e):c[e]+=1;why.setdefault(e,("after",a))
        # code after a stretch of data: starts like a routine or runs long enough to a clean end
        a0=0
        for lo,hi in RNG:
            e=False
            for a in range(lo,hi,2):
                if a in OWN:e=True;continue
                if e or W(a) in(0x48e7,) or W(a-2)==0x4e75:c[a]+=1;why.setdefault(a,("gap",a))
                e=False
        for r in sorted(c,key=lambda r:("table imm lea after gap".split().index(why[r][0]),r)):
            if r in OWN:
                if OWN[r]==r and why[r][0]!="lea":
                    if why[r][0] not in("after","gap"):t.subs.add(r)
                continue
            s=valid(t,r,2 if why[r][0] not in("after","gap") else 3 if why[r][0]=="after" or W(r)==0x48e7 or W(r-2)==0x4e75 else 6)
            if s:t.run([r]);own(t);t.why=why
        if len(t.ins)==n0:break
    return t
def cover(t):
    cov=bytearray(N)
    for a,v in t.ins.items():cov[a:a+v[0]]=b"\1"*v[0]
    for a,(n,_) in t.inl.items():cov[a:a+n]=b"\2"*n
    return cov
if __name__=="__main__":
    t=grow();print({hex(k):v for k,v in REJ.items() if k not in OWN and t.why.get(k,('',))[0]!='x'} );print(len(t.ins),len(t.subs),[hex(x) for x in t.bad],"inline",len(t.inl));cov=cover(t)
    for lo,hi in RNG:
        print("covered",sum(x>0 for x in cov[lo:hi]),hi-lo)
        for m in re.finditer(rb"\0+",bytes(cov[lo:hi])):
            x,y=m.start()+lo,m.end()+lo
            if y-x>=40:print(hex(x),y-x,"rts",sum(W(q)==0x4e75 for q in range(x,y,2)),R[x:x+24].hex(),re.sub(rb"[^ -~]",b".",R[x:x+24]).decode())
    pickle.dump((t.ins,t.subs,dict(t.refs),t.inl,dict(t.calls)),open("t3.pkl","wb"))
