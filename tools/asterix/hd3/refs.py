"""The game's own pictures of the objects, as a reference for size and place: refs.pkl"""
import sys,os,pickle;W=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../w");os.chdir(W);sys.path.insert(0,W);sys.argv=sys.argv[:1]
s=open("exp_spr.py").read();s=s[:s.index("import shutil")];exec(s)
R={};T=anims()
for t in sorted(N):
    g,name=N[t]
    if g in("story","bosses"):continue
    for p in sorted(T.get(t,{})):
        if sum(OB[q]["n"] for q in OB if q[0]==t and q[1]==p)<20:continue
        cx=ctx_of(t,p);la=max(q[2] for q in OB if q[0]==t and q[1]==p)
        for c in(1,0):
            for f in range(la+1):
                try:r=frame(t,p,f,c,cx)
                except Exception as e:continue
                if r is None:continue
                b=bbox([r[1]]);im=draw(r[0],r[1],r[2],b)[0];a=w(B7(p)+4*f+2*c)
                R[t,p,f,c]=dict(list=a,box=b,im=im,name=name,group=g,seen=(t,p,f,c) in OB)
pickle.dump(R,open("../hd3/refs.pkl","wb"));print(len(R),len({(k[0],v["list"]) for k,v in R.items()}))
