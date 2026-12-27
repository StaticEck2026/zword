import random,sys
seed,n,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];r=random.Random(seed);t=20;L=[]
U,D,LL,R,B,C,A,S=1,2,4,8,16,32,64,128
while t<n:
    x=r.random()
    if x<.25:k=S
    elif x<.5:k=r.choice([B,C,A])
    else:k=r.choice([U,D,LL,R,U|LL,D|R,U|R,D|LL])|r.choice([0,0,B,C,A])
    if r.random()<.02:k=r.randrange(256)
    p2=0 if r.random()<.7 else r.choice([U,D,LL,R,B,C,A,S,R|B])
    h=r.choice([2,4,8,20,40]);L.append("%d %d %d"%(t,k,p2));L.append("%d 0 0"%(t+h));t+=h+r.choice([2,6,15,30])
if seed%2==0:
    for q in range(600,n,r.choice([400,900,1500])):L.append("p %d c468 %x"%(q+r.randrange(200),r.choice([3,8,12,65])))
if seed>=40:
    m=seed%6
    for q in range(150,2500,7):L.append("p %d d048 %x"%(q,m))
    for a,k in(("d050",4),("d056",3),("d058",3),("d054",2),("d04e",8),("d052",3)):
        v=r.randrange(k)
        if a!="d052":
            for q in range(150,2500,31):L.append("p %d %s %x"%(q,a,v))
if seed>=60:
    # slow and steady through the pages: mostly up, down and the buttons
    L=[l for l in L if l[0]=="p"];t=300
    while t<n:
        k=r.choice([U,D,D,D,LL,R,R,B,C,C,A,S,S]);L.append("%d %d 0"%(t,k));L.append("%d 0 0"%(t+3));t+=r.choice([12,20,40,90])
open(out,"w").write("\n".join(L)+"\n")
