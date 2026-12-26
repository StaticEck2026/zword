# which packed pictures and maps the game loads, where to, and with which colours: tset.py JOB(0..3)
from visit import *
import pickle,sys
job=int(sys.argv[1]);G={};M={};new=[]
def grab(s,ctx):
    for z in s.bps():
        b=int(z["bank"]);h=int(z["hl"]);p=h if h<0x8000 else b*0x4000+(h&0x3fff)
        if z["pc"]==0x625:
            k=(p,int(z["de"])&0x3fff)
            if k not in G:G[k]=[ctx,None];new.append(k)
        else:M.setdefault(p,[ctx,None])
def fin(s):
    c=bytes(s.cram)
    for k in new:
        if G[k][1] is None:G[k][1]=c
    new.clear()
def run(s,ctx,n,pad=lambda f:0):
    s.bp([0x625,0x78b]);s.bps()
    for f in range(n):
        s.fast(1,pad(f));grab(s,ctx)
        if f%60==59:fin(s)
    fin(s)
if job==0:
    s=SMS();run(s,"start: notices, title, story",9000)
    s=SMS();run(s,"start of the game",3000,lambda f:B1 if f>300 and f%90<4 else 0)
s=boot();b=s.save();R=s.ram
if job==1:
    for L in(0,1):
        for W in range(8):s.load(b);R[0xb8]=L;R[0x90]=W;R[0x91]=0;R[0x60]=4;run(s,"story of round %d, %s"%(W+1,["English","French"][L]),900)
if job==2:
    for L in(0,1):
        for st in(1,6,7,8,10,12,13,16):s.load(b);R[0xb8]=L;R[0x8f]=1;R[0x60]=st;run(s,"game state %d, %s"%(st,["English","French"][L]),8000 if st==1 else 2500)
if job==3:
    for W in range(9):
        for A in range(NR[W]):
            for p in((0,1) if A<2 else (A&1,)):
                s.load(b);s.bp([0x625,0x78b]);s.bps();enter(s,W,A,140,0x40,p);
                grab(s,"round %d room %d"%(W+1,A+1));run(s,"round %d room %d"%(W+1,A+1),100)
pickle.dump((G,M),open("tset%d.pkl"%job,"wb"));print(job,len(G),len(M))
