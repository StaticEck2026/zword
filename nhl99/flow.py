import sweep as SW
from sweep import *
def tab2(s,k):
    "switch whose table address sits in a register for a long time"
    w=W[s];b=SEG[s][0]
    r=w[k]>>21&31
    for q in range(k-1,k-14,-1):
        y=w[q]
        if y>>26==35 and (y>>16&31)==r:
            base=y>>21&31;off=sx(y);break
    else:return None
    N=None
    for z in range(q-1,q-14,-1):
        if w[z]>>26==11:N=w[z]&0xffff;break
    for z in range(q-1,q-8,-1):
        v=w[z]
        if v>>26==0 and v&63==0x21 and (v>>11&31)==base:
            for reg in ((v>>16&31),(v>>21&31)):
                lo=None
                for u in range(z-1,max(0,z-1500),-1):
                    e=w[u];o=e>>26
                    if o==9 and (e>>16&31)==reg and (e>>21&31)==reg and lo is None:lo=sx(e)
                    elif o==15 and (e>>16&31)==reg and lo is not None:
                        a=((e&0xffff)<<16)+lo+off
                        sg="m" if a<0x80096400 else s;o=(a-SEG[sg][0])//4
                        T=list(W[sg][o:o+N]) if N and 0<=o<len(W[sg]) else []
                        if T and all(b<=t<END[s] and t&3==0 for t in T):return (a,T)
                        break
                    elif lo is None and ((o==0 and (e>>11&31)==reg) or (8<=o<16 and (e>>16&31)==reg) or (o in(35,37,36,33,32) and (e>>16&31)==reg)):break
            return None
_o=(0x8011ebc0-0x80096400)//4
FIX={("b",0x800e9bec):(0x8011ebc0,list(W["b"][_o:_o+5]))}
def tb(s,k):
    a=SEG[s][0]+4*k
    return FIX.get((s,a)) or table(s,k) or tab2(s,k)
STARTS={s:{f[0]:f for f in SW.sweep(s)} for s in "mab"}
CALLED={s:set() for s in "mab"}
for t in "mab":
    for i,x in enumerate(W[t][:(END[t]-SEG[t][0])//4]):
        if x>>26==3:
            a=0x80000000|(x&0x3ffffff)<<2
            for z in ("m" if a<0x80096400 else t if t!="m" else ""):CALLED[z].add(a)
def isbr(x):
    o=x>>26
    return o in(1,4,5,6,7,20,21,22,23) or (o==17 and (x>>21&31)==8)
if __name__=="__main__":
    for s in "mab":
        b=SEG[s][0]
        print(s,[hex(b+4*i) for i,x in enumerate(W[s][:(END[s]-b)//4]) if x>>26==0 and x&63==8 and (x>>21&31)!=31 and not tb(s,i)])
