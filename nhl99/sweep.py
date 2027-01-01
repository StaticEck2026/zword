# find every function by a linear sweep, check against the calls
from mips import *
import collections
END={"m":0x8004d514,"a":0x800e34f8,"b":0x8011bfcc}
W={s:words(s) for s in "mab"}
def sx(x):return (x&0xffff)-((x&0x8000)<<1)
def sweep(s,start=None):
    w=W[s];b=SEG[s][0];n=(END[s]-b)//4;i=0;F=[]
    J=set()
    for t in ("m",s):
        for x in W[t][:(END[t]-SEG[t][0])//4]:
            if x>>26==3:
                a=0x80000000|(x&0x3ffffff)<<2
                if t!=s:
                    q=(a-b)//4
                    if not 0<=q<n or not(q==0 or w[q-1]==0 or w[q-2]==0x03e00008):continue
                J.add(a)
    while i<n:
        if s=="m" and 0x800012c8<=b+4*i<0x800053d0:i=(0x800053d0-b)//4;continue
        if w[i]==0:i+=1;continue
        st=i;mx=i;k=i;ty="ra"
        while 1:
            x=w[k];op=x>>26
            if op in(1,4,5,6,7,20,21,22,23) or (op==17 and (x>>21&31)==8):
                mx=max(mx,k+1+sx(x))
            if op==2:
                t=((x&0x3ffffff)<<2|0x80000000)
                q=(t-b)//4
                if st<q<k+3000 and q<n and not any((b+4*z) in J for z in range(k+1,min(q+1,n))):mx=max(mx,q)
            if x>>26==0 and x&63==8:
                r=x>>21&31
                if r!=31:
                    # table jump: find table via preceding lw / addiu
                    T=table(s,k)
                    if T:
                        for t in T[1]:mx=max(mx,(t-b)//4)
                    else:
                        if k>=mx:ty="jr";k+=1;break
                elif k>=mx:k+=1;break
            if (op==2 or x==0x1000ffff) and k>=mx:
                ty="j";k+=1;break
            k+=1
            if k>=n:break
            if (b+4*k) in J and k>mx and w[k-2]>>26 not in(3,):ty="fall";k-=1;break
        F.append((b+4*st,b+4*(k+1),ty));i=k+1
    return F
def table(s,k):
    w=W[s];b=SEG[s][0];x=w[k];r=x>>21&31;lo=None;hi={}
    for q in range(k-1,max(k-14,0),-1):
        y=w[q];op=y>>26
        if op==35 and (y>>16&31)==r:
            base=y>>21&31;lo=sx(y)
            for z in range(q-1,max(q-14,0),-1):
                v=w[z];o=v>>26
                if o==9 and (v>>16&31)==base and (v>>21&31)==base:lo+=sx(v)
                elif o==0 and (v&63)in(0x21,) and (v>>11&31)==base:
                    continue
                elif o==15 :
                    a=((v&0xffff)<<16)+lo&0xffffffff
                    T=[];N=9999
                    for z in range(q-1,max(q-14,0),-1):
                        if w[z]>>26==11:N=w[z]&0xffff;break
                    sg="m" if a<0x80096400 else s
                    if a<0x80000400:return None
                    o=(a-SEG[sg][0])//4
                    if a&3 or not 0<=o<len(W[sg]):return None
                    while o<len(W[sg]) and len(T)<N:
                        t=W[sg][o]
                        if t&3 or not (b<=t<END[s]) :break
                        if abs(t-(b+4*k))>0x8000:break
                        T.append(t);o+=1
                    return (a,T) if T else None
            return None
    return None
if __name__=="__main__":
    J=collections.defaultdict(set)
    for t in "mab":
        for i,x in enumerate(W[t][:(END[t]-SEG[t][0])//4]):
            if x>>26==3:
                a=0x80000000|(x&0x3ffffff)<<2
                for z in ("m" if a<0x80096400 else t if t!="m" else ""):J[z].add(a)
    for s in "mab":
        F=sweep(s);S={f[0] for f in F}
        c=collections.Counter(f[2] for f in F)
        print(s,len(F),dict(c),"called, not a start:",[hex(x) for x in sorted(J[s]-S)][:40],len(J[s]-S),"never called:",len(S-J[s]))
        print("  jr/j/fall:",[(hex(f[0]),hex(f[1]),f[2]) for f in F if f[2]!="ra"][:40])
        big=sorted(F,key=lambda f:f[0]-f[1])[:4];print("  biggest",[(hex(f[0]),(f[1]-f[0])//4) for f in big])
        b=SEG[s][0];n=0;bad=[]
        for i,x in enumerate(W[s][:(END[s]-b)//4]):
            if x>>26==0 and x&63==8 and (x>>21&31)!=31:
                T=table(s,i);n+=1
                if not T:bad.append(hex(b+4*i))
        print("  tables",n,"not found",bad)
