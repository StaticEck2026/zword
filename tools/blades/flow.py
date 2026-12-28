"""Jumps -> if / loop / labelled blocks (after N. Ramsey, "Beyond Relooper"). Works on lists of items:
L label, S statement, IF condition target, G target, X condition statements (leave), R statements (leave), B if-block, IE if/else, DO loop until not condition"""
import re,collections
def neg(c):
    if re.fullmatch(r"!\w+(\.\w+)*",c):return c[1:]
    if re.fullmatch(r"\w+(\.\w+)*",c):return "!"+c if c not in("true","false") else {"true":"false","false":"true"}[c]
    for a_,b_ in((" == "," != "),(" != "," == "),(" >= "," < "),(" < "," >= ")):
        if c.count(a_)==1:return c.replace(a_,b_)
    raise SystemExit("neg "+c)
def refs(it,o):
    for x in it:
        if x[0]=="IF":o.append(x[2])
        elif x[0]=="G":o.append(x[1])
        elif x[0] in("B","DO"):refs(x[2],o)
        elif x[0]=="IE":refs(x[2],o);refs(x[3],o)
    return o
def labs(it):
    o=[]
    for x in it:
        if x[0]=="L":o.append(x[1])
        elif x[0] in("B","DO"):o+=labs(x[2])
        elif x[0]=="IE":o+=labs(x[2])+labs(x[3])
    return o
def struct(it):
    ch=True
    while ch:
        ch=False;al=collections.Counter(refs(it,[]))
        def closed(seg,extra=()):
            ls=set(labs(seg));rs=collections.Counter(refs(seg,[]))
            return all(al[x]==rs[x] for x in ls if x not in extra)
        i=0
        while i<len(it):
            x=it[i]
            if x[0]=="L" and al[x[1]]==0:it.pop(i);ch=True;continue
            if x[0]=="IF":
                j=next((j for j in range(i+1,len(it)) if it[j][0]=="L" and it[j][1]==x[2]),None)
                if j is not None and closed(it[i+1:j]):
                    seg=it[i+1:j]
                    if seg and seg[-1][0]=="G":
                        g=seg[-1][1];m=next((m for m in range(j,len(it)) if it[m][0]=="L" and it[m][1]==g),None)
                        if m is not None and m>j and closed(it[j:m],(x[2],)) and al[x[2]]==1:
                            it[i:m]=[("IE",neg(x[1]),seg[:-1],it[j+1:m])];ch=True;break
                    it[i:j]=[("B",neg(x[1]),seg)] if seg else [];ch=True;break
                j=next((j for j in range(i) if it[j][0]=="L" and it[j][1]==x[2]),None)
                if j is not None and closed(it[j+1:i]):
                    it[j+1:i+1]=[("DO",x[1],it[j+1:i])];ch=True;break
            if x[0]=="G":
                if i+1<len(it) and it[i+1][0]=="L" and it[i+1][1]==x[1]:it.pop(i);ch=True;continue
                j=next((j for j in range(i) if it[j][0]=="L" and it[j][1]==x[1]),None)
                if j is not None and closed(it[j+1:i]):
                    it[j+1:i+1]=[("DO","1",it[j+1:i])];ch=True;break
            i+=1
        for x in it:
            if x[0] in("B","DO","IE"):
                for s_ in x[2:]:struct(s_)
    return it
def leaves(it):
    """does control never reach the end of this list?"""
    if not it:return False
    x=it[-1]
    return x[0]=="R" or x[0]=="IE" and leaves(x[2]) and leaves(x[3]) or x[0]=="DO" and x[1]=="1"
def show(it,ind,o):
    T="    "*ind
    for i,x in enumerate(it):
        k=x[0]
        if k=="S":o.append(T+x[1])
        elif k=="X":o+=[T+"if %s {"%x[1]]+[T+"    "+y for y in x[2]]+[T+"    return;",T+"}"]
        elif k=="R":o+=[T+y for y in x[1]]+[T+"return;"]
        elif k=="B":o.append(T+"if %s {"%x[1]);show(x[2],ind+1,o);o.append(T+"}")
        elif k=="DO":
            o.append(T+"loop {");show(x[2],ind+1,o)
            if x[1]!="1":o+=[T+"    if %s {"%neg(x[1]),T+"        break;",T+"    }"]
            o.append(T+"}")
        elif k=="IE":o.append(T+"if %s {"%x[1]);show(x[2],ind+1,o);o.append(T+"} else {");show(x[3],ind+1,o);o.append(T+"}")
        else:raise SystemExit("show "+repr(x))
    return o
def blocks(it):
    B={};cur=("b",0);order=[cur];B[cur]=[[],None];n=1
    for x in it:
        k=x[0]
        if k=="L":
            nb=("l",x[1])
            if B[cur][1] is None:B[cur][1]=("G",nb)
            cur=nb;B[cur]=[[],None];order.append(cur);continue
        if B[cur][1] is not None:continue
        if k=="G":B[cur][1]=("G",("l",x[1]))
        elif k=="IF":nb=("b",n);n+=1;B[cur][1]=("I",x[1],("l",x[2]),nb);cur=nb;B[cur]=[[],None];order.append(cur)
        elif k=="R":B[cur][1]=("R",x[1])
        else:B[cur][0].append(x)
    if B[cur][1] is None:B[cur][1]=("R",[])
    return B,order[0]
COPIES=[0]
def ramsey(it):
    B,ent_=blocks(it);n=0
    while True:      # a loop entered in its middle: the block there is written twice
        try:return ramsey1(B,ent_)
        except Split as x:
            p,q=x.args;n+=1
            if n>12:raise SystemExit("too many copies")
            suc=lambda k:[y for y in B[k][1][1:] if isinstance(y,tuple)] if B[k][1][0] in "GI" else []
            def reach(a,ban=()):
                S=set();W=[a]
                while W:
                    k=W.pop()
                    if k in S or k in ban:continue
                    S.add(k);W+=suc(k)
                return S
            alive=reach(ent_);gone=set()
            while True:
                R={k for k in reach(q,gone) if q in reach(k,gone)}
                E={m for k in alive-R for m in suc(k) if m in R}|({ent_}&R)
                if len(E)!=1 or q in E:break
                gone|=E          # a proper loop round it: look inside
            best=None
            for h in R:
                en={m for k in alive-R for m in suc(k) if m in R and m!=h}|({ent_}&R-{h})
                if ent_ in R and h!=ent_:continue
                C=set().union(*(reach(m,{h})&R for m in en)) if en else set()
                w=sum(len(B[k][0])+1 for k in C)
                if best is None or w<best[0]:best=(w,h,C,en)
            w,h,C,en=best;COPIES[0]+=w;cp={k:(k[0],("copy",k[1],n)) for k in C}
            mv=lambda t:t if t[0]=="R" else (t[0],)+tuple(cp.get(y,y) if isinstance(y,tuple) else y for y in t[1:])
            for k in C:B[cp[k]]=[list(B[k][0]),mv(B[k][1])]
            for k in alive-R:B[k][1]=mv(B[k][1])
class Split(Exception):pass
def ramsey1(B,ent_):
    suc=lambda n:list(B[n][1][1:2]) if B[n][1][0]=="G" else list(dict.fromkeys(B[n][1][2:4])) if B[n][1][0]=="I" else []
    seen={ent_};po=[];st=[(ent_,iter(suc(ent_)))]
    while st:
        n,i=st[-1]
        for q in i:
            if q not in seen:seen.add(q);st.append((q,iter(suc(q))));break
        else:po.append(n);st.pop()
    rpo=po[::-1];num={n:i for i,n in enumerate(rpo)};pre=collections.defaultdict(list)
    for n in rpo:
        for q in suc(n):pre[q].append(n)
    dom={ent_:ent_};ch=True
    while ch:
        ch=False
        for n in rpo[1:]:
            nd=None
            for p in pre[n]:
                if p not in dom:continue
                if nd is None:nd=p
                else:
                    a_,b_=p,nd
                    while a_!=b_:
                        while num[a_]>num[b_]:a_=dom[a_]
                        while num[b_]>num[a_]:b_=dom[b_]
                    nd=a_
            if dom.get(n)!=nd:dom[n]=nd;ch=True
    def dominates(x,n):
        while True:
            if x==n:return True
            if n==ent_:return False
            n=dom[n]
    for n in rpo:
        for q in suc(n):
            if num[q]<=num[n] and not dominates(q,n):
                raise Split(n,q)
    loop={q for n in rpo for q in suc(n) if num[q]<=num[n]}
    merge={n for n in rpo if sum(1 for p in pre[n] if num[p]<num[n])>=2 or any(B[p][1][0]=="I" and B[p][1][2]==B[p][1][3]==n for p in pre[n])}
    kids=collections.defaultdict(list)
    for n in rpo[1:]:kids[dom[n]].append(n)
    def lb(n):
        k=n[1];c=""
        while isinstance(k,tuple) and k[0]=="copy":c+="_%d"%k[2];k=k[1]
        return ("'at_%04x"%(k[1] if isinstance(k,tuple) else k) if n[0]=="l" else "'part_%d"%k)+c
    used=set()
    def tree(n,ind,nxt,o):
        ms=sorted([k_ for k_ in kids[n] if k_ in merge],key=lambda k_:-num[k_])
        if n in loop:
            T="    "*ind;i=len(o);o.append(None);within(n,ms,ind+1,("again",n),o);o.append(T+"}")
            o[i]=T+("%s: loop {"%lb(n) if n in used else "loop {")
        else:within(n,ms,ind,nxt,o)
    def within(n,ms,ind,nxt,o):
        T="    "*ind
        if ms:
            y=ms[0];i=len(o);o.append(None);within(n,ms[1:],ind+1,("next",y),o)
            if y in used:o[i]=T+"%s: {"%lb(y);o.append(T+"}")
            else:
                o.pop(i)
                for j in range(i,len(o)):o[j]=o[j][4:]
            tree(y,ind,nxt,o);return
        show(B[n][0],ind,o);t=B[n][1]
        if t[0]=="R":o+=[T+y for y in t[1]]+[T+"return;"]
        elif t[0]=="G":go(n,t[1],ind,nxt,o)
        else:
            A=[];go(n,t[2],ind+1,nxt,A);C=[];go(n,t[3],ind+1,nxt,C);end=r"\s*(break|continue|return)"
            if not A and not C:pass
            elif A and not C:o+=[T+"if %s {"%t[1]]+A+[T+"}"]
            elif C and not A:o+=[T+"if %s {"%neg(t[1])]+C+[T+"}"]
            elif len(A)<=len(C):o+=[T+"if %s {"%t[1]]+A;o+=[T+"}"]+[z[4:] for z in C] if re.match(end,A[-1]) else [T+"} else {"]+C+[T+"}"]
            else:o+=[T+"if %s {"%neg(t[1])]+C;o+=[T+"}"]+[z[4:] for z in A] if re.match(end,C[-1]) else [T+"} else {"]+A+[T+"}"]
    def go(n,q,ind,nxt,o):
        T="    "*ind
        if num[q]<=num[n]:
            if nxt!=("again",q):used.add(q);o.append(T+"continue %s;"%lb(q))
        elif q in merge:
            if nxt!=("next",q):used.add(q);o.append(T+"break %s;"%lb(q))
        else:tree(q,ind,nxt,o)
    o=[];tree(ent_,1,("end",None),o);return o
