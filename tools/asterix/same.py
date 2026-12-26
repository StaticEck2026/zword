# same buttons for the original and the fixed version: does the player ever do something different: same.py JOB OF SEED SECONDS
import sys,time,os;os.environ["FIXES"]="1";job,of,SD,TT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);sys.argv=["x"]
exec(open("fixcheck.py").read().split("if __name__")[0])
J=[j for j in alljobs(SD) if j[0] in "zor" and j[1:3]!=(7,2)];t0=time.time();c=Counter();ex=[]
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-t0>TT:break
    rnd=random.Random(k);s.load(b);restore(s);p=j[3];W,A=j[1],j[2]
    if j[0]=="o":enter(s,W,A,j[4][0]+rnd.choice([-60,60]),max(24,min(j[4][1]-8,150)),p)
    elif j[0]=="z":enter(s,W,A,j[4][2]+rnd.choice([-90,0,90]),max(0,j[4][3]-60),p)
    else:enter(s,W,A,j[4],rnd.choice([32,64,96]),p)
    O[0x9b]=5;O[0x9a]=5
    if not s.l.g_start():continue
    pad=0;c["runs"]+=1
    for f in range(400):
        if f%17==0:pad=rnd.choice(CH+[RIGHT]*3)
        r=frame(pad)
        if r<0:c["stopped"]+=1;break
        c["pictures"]+=1
        # everything but the lists of sprites, the stack and scratch
        d=np.flatnonzero(O[:0x700]!=RR[:0x700]);d=d[~((d>=0x65)&(d<0x69))]
        if len(d):
            c["different"]+=1;ex.append((W+1,int(O[0x92])+1,k,f,[hex(x) for x in d[:5]],int(O[0x200]),int(RR[0x200]),int(O[0x20b]),int(RR[0x20b])));break
print(job,dict(c));print(*ex[:9],sep="\n")
