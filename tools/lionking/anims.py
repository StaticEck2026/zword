from banks import *
LS=lists();bank={}
for a,b,N in LS:
    for i,n in enumerate(N): bank[b+i]=n
bank[1]="BARS"
CNT={}
SP={}
def sp(n):
    if n not in SP: SP[n]=mch("raw/"+n+".MCH")[0]
    return SP[n]
def frame(a):
    if not B<=a<B+len(D)-20: return None
    n=u(a)
    if not 1<=n<=24: return None
    box=struct.unpack_from("<4h",D,a-B+2);P=[]
    for i in range(n):
        x,y,w,h,ix,bk=struct.unpack_from("<hhHHBB",D,a-B+10+10*i)
        if bk not in bank or abs(x)>600 or abs(y)>600: return None
        f=sp(bank[bk])
        if ix>=len(f): return None
        P.append((x,y,w,h,ix,bk))
    return box,P
OPS={0x162fc:"set_anim",0x1630b:"step_anim",0x163bc:"set_path",0x163ce:"step_path",0x164d4:"branch",0x162df:"yield"}
def anim(a,maxn=400):
    """list of (kind,args) ; None when it is not an animation"""
    out=[];p=a;seen={}
    while len(out)<maxn:
        if not B<=p<B+len(D)-6: return None
        if p in seen: out.append(("loop",seen[p]));return out
        seen[p]=len(out);c=D[p-B];c2=D[p-B+1]
        if c<0x80:
            if p+1 not in fx: return None
            f=frame(fx[p+1])
            if not f: return None
            out.append(("frame",c,fx[p+1]));p+=5
        elif c==0xff and c2==0xff: out.append(("flipx",));p+=2
        elif c==0xff and c2==0xfe: out.append(("flipy",));p+=2
        elif c==0xfd: out.append(("set",c2));p+=2
        elif c in(0xfc,0xfb): out.append(("movex" if c==0xfc else "movey",struct.unpack("b",bytes([c2]))[0]));p+=2
        elif c==0xfa:
            if p+1 not in fx: return None
            out.append(("call",fx[p+1]));p+=5
        else:
            if p+2 not in fx: return None
            out.append(("goto",fx[p+2]));p=fx[p+2]
    return out
if __name__=="__main__":
    fr={v for a,v in fix if frame(v)};
    T=sorted({v for a,v in fix if B<=v}|{struct.unpack_from("<I",x,0)[0] for x in []})
    A={v:anim(v) for v in T};A={k:v for k,v in A.items() if v and any(x[0]=="frame" for x in v)}
    setp={fx[a+4] for a,v in fix if v==0x162fc and a+4 in fx}
    print("frames",len(fr),"anims",len(A),"set_anim args",len(setp),"parsed",len(setp&set(A)),"not",[hex(x) for x in sorted(setp-set(A))][:20])
    # frames reachable without a direct reference: walk tables
    mism=0
    for v in fr:
        for x,y,w,h,ix,bk in frame(v)[1]:
            s=sp(bank[bk])[ix]
            if (s[0],s[1])!=(w,h): mism+=1
    print("size mismatches",mism)
    import collections as c
    print("ops",c.Counter(x[0] for v in A.values() for x in v)); print("parts",c.Counter(len(frame(v)[1]) for v in fr))
    used={(bk,ix) for v in fr for *_,ix,bk in frame(v)[1]}; tot=sum(len(sp(n)) for n in bank.values()); print("pictures used",len(used),"of",tot)
    ends=c.Counter(v[-1][0] for v in A.values());print(ends,"delays",c.Counter(x[1] for v in A.values() for x in v if x[0]=="frame").most_common(12))
    sub={x[1] for v in A.values() for x in v if x[0]=="goto"};print("goto targets that are anims",len(sub&set(A)))
