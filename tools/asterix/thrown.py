# how often he is thrown to another height from one picture to the next, and the most sprites used: thrown.py JOB OF SEED SECONDS
import sys,time;job,of,SD,TT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);sys.argv=["x"]
exec(open("fixcheck.py").read().split("if __name__")[0])
J=[j for j in alljobs(SD) if j[0] in "zor" and j[1:3]!=(7,2)];t0=time.time();c=Counter();w=Counter();ex={};top=0
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-t0>TT:break
    rnd=random.Random(k);s.load(b);restore(s);p=j[3];W,A=j[1],j[2]
    if j[0]=="o":enter(s,W,A,j[4][0]+rnd.choice([-60,60]),max(24,min(j[4][1]-8,150)),p)
    elif j[0]=="z":enter(s,W,A,j[4][2]+rnd.choice([-90,0,90]),max(0,j[4][3]-60),p)
    else:enter(s,W,A,j[4],rnd.choice([32,64,96]),p)
    if not s.l.g_start():continue
    pad=0;q=None
    for f in range(500):
        if f%17==0:pad=rnd.choice(CH+[RIGHT]*3)
        alive(O);alive(RR)
        r=frame(pad)
        if r<0:c["stopped"]+=1;print(r,j,f,hex(s.l.g_lastbad()),O[0x60],RR[0x60],O[0x200],O[0x20b]);break
        c["pictures"]+=1;top=max(top,(int(RR[0x65])|int(RR[0x66])<<8)-0xde00)
        y=int(RR[0x20b])+192*int(np.int8(RR[0x212]));v=(int(RR[0x92]),y,int(RR[0x73]),int(RR[0x74]),int(RR[0x60]),int(RR[0x92]))
        if f>8 and q and v[0]==q[0] and v[2:]==q[2:] and v[4]==3 and abs(y-q[1])>20 and RR[0x135] and q[1]<186:
            c["thrown"]+=1;w[(W+1,v[0]+1)]+=1;ex.setdefault((W+1,v[0]+1),(k,f,q[1],y,int(RR[0x200]),int(RR[0x135])))
        q=v
print(job,"fixed" if "FIXES" in os.environ else "original",dict(c),"most sprites",top,w.most_common(9),list(ex.items())[:6])
