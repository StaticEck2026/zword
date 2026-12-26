"seen.py WORLD ROOM…: crops of every kind of object seen, old look (left) and new"
import sys,os,subprocess,pickle,numpy as np,csv
os.chdir(os.path.dirname(os.path.abspath(__file__))+"/../hd2");os.environ["ROOMS"]="rooms.bin"
sys.path.insert(0,"../hd3");REF=pickle.load(open("../hd3/refs.pkl","rb"))
PL={}
for r in csv.DictReader(open("../w/pkg/levels/placements.csv")):
    try:PL.setdefault((int(r["world"][0])-1,int(r["room"])),[]).append((int(r["x"]),int(r["y"])))
    except Exception:pass
def run(W,A,x,y,s,n=260):
    t="../hd3/t%d_%d_%d"%(W,A,os.getpid());o=subprocess.run(["./../hd3/ht_obj","%d.%d"%(W,A),str(x),str(y),str(s%2),str(n),t,"seed:%d"%s,"god","free","log"],capture_output=True,text=True,errors="replace",timeout=9).stdout
    a=np.fromfile(t,"u1").reshape(-1,180,320);os.remove(t);return o,a
def job(k):
    W,A,x,y,s=k;out={};
    try:o,a=run(W,A,x,y,s)
    except Exception:
        for f in __import__('glob').glob('../hd3/t%d_%d_%d'%(W,A,os.getpid())):os.remove(f)
        return out
    for l in o.split("\n"):
        if not l.startswith("OBJ"):continue
        q=l.split();n=int(q[1]);kd=int(q[2],16);an=int(q[3],16);f,d,X,Y,w,h=map(int,q[4:])
        v=REF.get((kd,an,f,d));li=v["list"] if v else 0;key=(kd,li)
        if key in out or n>=len(a) or n<62:continue

        if X<6 or Y<22 or X+w>314 or Y+h>178:continue
        out[key]=(W,A,a[n,max(0,Y-8):Y+h+8,max(0,X-10):X+w+10].copy())
    return out
if __name__=="__main__":
    from multiprocessing import Pool;import random
    J=[];r=random.Random(3)
    for l in open("rooms.txt"):
        q=l.split();W,A,n=int(q[0]),int(q[1]),int(q[5])
        if W not in map(int,sys.argv[1].split(",")):continue
        p=PL.get((W,A),[])or[(r.randrange(60,n*16-60),80)]
        xs=sorted(p);k=max(1,len(xs)//3)
        for x,y in xs[::k][:4]:J.append((W,A,max(40,min(n*16-40,x-40)),max(30,min(120,y-30)),r.randrange(99)))
    S={}
    with Pool(4) as P:
        for o in P.imap_unordered(job,J):
            for k,v in o.items():S.setdefault(k,v)
    pickle.dump(S,open("../hd3/seen%s.pkl"%sys.argv[1].replace(",","_"),"wb"));print(len(J),len(S))
