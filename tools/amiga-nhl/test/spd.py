import sys,re
T=[[0]*11,[0]*11]
def show(n,v):
    if v[0]:print("%-10s pics %4d  frames/pic %.2f (%.0f%% of full speed) draw+blit lines %.0f  obj %.1f sprites %.1f blits %.0f | words clear %.0f copy %.0f cookie %.0f set %.0f restore %.0f"%((n,v[0],v[1]/v[0],100*v[0]/max(1,v[1]),v[10]/v[0],v[8]/v[0],v[9]/v[0],v[7]/v[0])+tuple(v[i]/v[0] for i in range(2,7))))
for p in sys.argv[1:]:
    L=[l for l in open(p+".ser",errors="replace") if " OP" in l and l.startswith("t ")]
    if not L:print(p,"no data");continue
    f=lambda l:[int(x,16) for x in re.findall("[0-9a-f]{8}",l.split("OP")[1].split("HI")[0])]
    v=f(L[-1])
    if len(v)<22:v=f(L[-2])
    # drop the time before the match
    for k in(0,1):
        for i in range(11):T[k][i]+=v[k*11+i]
H=[[0]*7,[0]*7]
for q in sys.argv[1:]:
    L=[l for l in open(q+".ser",errors="replace") if " HI" in l and l.startswith("t ")]
    v=[]
    for l in L[::-1][:2]:
        v=[int(x,16) for x in re.findall("[0-9a-f]{8}",l.split("HI")[1])]
        if len(v)>=14:break
    if len(v)>=14:
        for k in(0,1):
            for i in range(7):H[k][i]+=v[k*7+i]
T[0][1]=min(T[0][1],T[0][1]);show("open play",T[0]);show("stoppage",T[1])
for n,h in zip(("open play","stoppage"),H):
    t=sum(h[1:]) or 1;print("%-10s frames a picture stays: "%n+"  ".join("%s:%.0f%%"%(("6+" if i==6 else i),100*h[i]/t) for i in range(1,7)))
