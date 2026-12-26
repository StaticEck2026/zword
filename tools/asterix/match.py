import pickle,collections,difflib
a=pickle.load(open("sig_a.pkl","rb"));c=pickle.load(open("sig_c.pkl","rb"))
ia=collections.defaultdict(list);ic=collections.defaultdict(list)
for e,(n,s,k) in a.items():ia[s].append(e)
for e,(n,s,k) in c.items():ic[s].append(e)
M={};R={}
def put(x,y,why):
    if x in M or y in R:return False
    M[x]=y;R[y]=x;W[x]=why;return True
W={}
for s in ia:
    if s in ic and len(s)>2 and len(ia[s])==len(ic[s])==1:put(ia[s][0],ic[s][0],1)
def ratio(x,y):return difflib.SequenceMatcher(None,a[x][1],c[y][1],autojunk=False).ratio()
for turn in range(6):
    n=len(M)
    for x in list(M):
        ka,kc=a[x][2],c[M[x]][2]
        if len(ka)==len(kc):
            for p,q in zip(ka,kc):
                if p in a and q in c and p not in M and q not in R:
                    r=ratio(p,q)
                    if r>.6:put(p,q,r)
    if len(M)==n:break
# close ones by bag of instructions, unique best
big=[e for e in a if e not in M and len(a[e][1])>=8];cb=[e for e in c if e not in R and len(c[e][1])>=8]
bag={("a",e):collections.Counter(a[e][1]) for e in big};bag.update({("c",e):collections.Counter(c[e][1]) for e in cb})
for x in big:
    b=[];A=bag["a",x];n=len(a[x][1])
    for y in cb:
        if y in R or not .75<n/len(c[y][1])<1.33:continue
        o=sum((A&bag["c",y]).values())*2/(n+len(c[y][1]))
        if o>.85:b.append((o,y))
    b.sort(reverse=True)
    if b and (len(b)==1 or b[0][0]-b[1][0]>.05):
        r=ratio(x,b[0][1])
        if r>.85:put(x,b[0][1],r)
L=[(x,a[x][0],c[M[x]][0],round(W[x],2),len(a[x][1])) for x in sorted(M) if not c[M[x]][0].startswith("sub_") and a[x][0].startswith("sub_")]
print(len(M),len(L))
for l in L:print("%05x %s <- %s %s len%d"%l)
