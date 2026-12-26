import collections,re,os
RO=[tuple(map(int,l.split())) for l in open("rooms.txt")];st=lambda W,A:[q[2] for q in RO if q[:2]==(W,A)][0]
C=collections.defaultdict(lambda:collections.Counter());T=collections.defaultdict(lambda:collections.Counter());O=collections.defaultdict(lambda:collections.Counter());N=collections.Counter();RM=collections.defaultdict(set)
for f in os.listdir("sv"):
    W,A=map(int,f.split("."));s=(W,st(W,A));t0=set()
    for l in open("sv/"+f):
        q=l.split()
        if not q:continue
        if q[0]=="C":C[s][int(q[1]),int(q[2])]+=int(q[3]);RM[s,int(q[1]),int(q[2])].add(A)
        if q[0]=="T":T[s][int(q[1])]=max(T[s][int(q[1])],int(q[2]))
        if q[0]=="O":O[s][int(q[2])]+=int(q[3])
        if q[0]=="N":N[W,A]+=int(q[1])
print("rooms never entered",[(q[0],q[1]) for q in RO if N[q[0],q[1]]<500])
for s in sorted(C.keys()|T.keys()):
    print(s,"changes",{k:(v,sorted(RM[s,k[0],k[1]])) for k,v in C[s].most_common(30)});print("   anim tiles",[(t,n) for t,n in sorted(T[s].items()) if n>1][:30]);print("   odd",O[s].most_common(12))
