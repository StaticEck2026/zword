from flow import *
from natives import N
def edges(s,a):
    "(calls, tails, blocks, problems) reachable from an entry"
    w=W[s];b=SEG[s][0];seen=set();todo=[a];calls=set();tails=set();bad=set();lead={a}
    while todo:
        p=todo.pop()
        while p not in seen:
            seen.add(p);x=w[(p-b)//4];op=x>>26
            if op==16 or (op==15 and 0xa400<=(x&0xffff)<=0xa480):bad.add(p)
            if op==3:calls.add(0x80000000|(x&0x3ffffff)<<2);seen.add(p+4);p+=8;lead.add(p);continue
            if op==0 and x&63==9:seen.add(p+4);p+=8;lead.add(p);continue
            if op==0 and x&63==8:
                seen.add(p+4)
                if x>>21&31!=31:
                    T=tb(s,(p-b)//4)
                    if not T:bad.add(p);break
                    for t in T[1]:lead.add(t);todo.append(t)
                break
            if op==2:
                seen.add(p+4);t=0x80000000|(x&0x3ffffff)<<2
                if t!=a and t in STARTS[s] or t not in range(b,END[s]):tails.add(t);break
                lead.add(t);p=t;continue
            if isbr(x):
                seen.add(p+4);t=p+4+4*sx(x)
                if t!=a and t in STARTS[s]:tails.add(t)
                else:lead.add(t);todo.append(t)
                if x>>16==0x1000:break
                p+=8;lead.add(p)
                if p in STARTS[s]:tails.add(p);break
                continue
            p+=4
            if p in STARTS[s] and p!=a:tails.add(p);break
    return calls,tails,lead,bad
# where the game's own code lies in the main part (the rest is the system's library, taken only where it is called)
SYS=[(0x80000400,0x80000860),(0x80001180,0x80001240),(0x800012c8,0x800053d0),(0x80019c20,0x8001d430),(0x8003b0a0,0x80041b30),(0x80048780,0x8004d514)]
game=lambda a:not any(x<=a<y for x,y in SYS)
if __name__=="__main__":
    ok={};nat=set();bad={}
    todo=[(s,a) for s in "mab" for a in STARTS[s] if s!="m" or game(a)]
    while todo:
        k=todo.pop()
        if k in ok:continue
        if k[0]=="m" and k[1] in N:nat.add(k[1]);ok[k]=None;continue
        e=edges(*k);ok[k]=e
        if e[3]:bad[k]=e[3]
        for t in e[0]|e[1]:
            z="m" if t<0x80096400 else k[0]
            if z=="m" and k[0]=="m" and t>=0x80096400:continue
            if t<0x84000000:todo.append((z,t))
    print(len(ok),"natives used",len(nat),"unused",[N[x] for x in N if x not in nat]);print("bad",{(k[0],hex(k[1])):[hex(x) for x in v][:5] for k,v in bad.items()})

