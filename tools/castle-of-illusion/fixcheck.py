# plays the situations of rust/game/src/fixes.rs; FIXES=1: the Rust version with the fixes, otherwise the original
import os,sys;os.environ["DIFFOK"]="1";os.environ["CMPLIB"]=os.environ.get("CMPLIB","libcmpr")
WS=open("whole2.py").read();sys.argv=["x","0"];exec(WS[:WS.index("for j,J in enumerate(jobs):")])
import ctypes as C
RR=np.ctypeslib.as_array((C.c_uint8*8192).in_dll(s.l,'ram'));LIVE=[0]
def V():return RR if LIVE[0] and "FIXES" in os.environ else s.ram
W=lambda a:int(V()[a])|int(V()[a+1])<<8
_gs=s.l.g_start
def start():LIVE[0]=1;return _gs()
def st():return int(V()[0x200])
def item(L,A,mx,ix,slot=None,settle=120,y=0x30):
    "Mickey on the ground at mx, a barrel lying at ix"
    LIVE[0]=0;s.load(b);enter(s,L,A,mx,y);restore(s);s.ram[0xc8]=9;s.ram[0xc7]=5
    for i in range(20):
        if s.ram[0x300+32*i] not in (0,0x24,0x1e):s.ram[0x300+32*i:0x320+32*i]=[0]*32
    s.run(settle,0)
    free=[q for q in range(20) if s.ram[0x300+32*q]==0];q=free[0] if slot is None else slot
    o=0x300+32*q;s.ram[o:o+32]=[0]*32;s.ram[o]=2
    for a in (0x0a,0x0b):s.ram[o+a]=int(s.ram[0x200+a])
    sx=(int(s.ram[0x20d])+(ix-W(0x215)));s.ram[o+0x0d]=sx&255
    s.ram[o+0x17]=sx&255
    return o
def go(n,pad,log=None,stop=None):
    for f in range(n):
        r=s.l.g_frame(0xff&~pad,0)
        if r not in (0,) and "DIFFOK" not in os.environ:print("DIFFERENT",hex(r&0xfffff));return -1
        if log is not None:log.append((st(),W(0x119),int(V()[0x20d]),int(V()[0x20b])))
        if stop and stop():return f
    return n
def runs(l):
    o=[]
    for v in l:
        if not o or o[-1][0]!=v:o.append([v,0])
        o[-1][1]+=1
    return " ".join("%02x%s*%d"%(a[0],"+item" if a[1] else "",n) for a,n in o)
Y0=0x70
def slope(L,A,x0,w,jd,show=True,d=RIGHT):
    o=item(L,A,x0,x0+(15 if d==RIGHT else -15));start();l=[]
    go(60,d,l,lambda:st()==0x0b);go(20,d|B1,l,lambda:W(0x119)!=0);go(30,0,l)
    if go(200,d,l,lambda:st() in range(0x3f,0x43))==200:return None
    go(w,d,l);go(70,0,l,lambda:st() in range(0x33,0x37));s0=st();go(20,0,l);k=len(l);go(14,B2|jd,l);go(60,jd,l);go(60,0,l)
    c=W(0x119);bad=bool(c) and st() not in (0x0d,0x0e,0x0f,0x33,0x34,0x35,0x36)
    if show:print((L,A,x0,w),"stood in",hex(s0),"| after jump:",runs([(a,bool(c)) for a,c,_,_ in l[k:]]),"| Mickey",(int(V()[0x20d]),int(V()[0x20b])),"item",(int(V()[o+0xd]),int(V()[o+0xb])),"FLOATING" if bad else "")
    return bad
def door(L,A,side,gap,slot,back=2,show=True,kind=2):
    "Mickey between a locked door and an item: door on one side, item on the other"
    dx={(1,1):1064,(5,2):136,(5,3):856}[L,A]
    mx=dx+side*(16+back);o=item(L,A,mx,mx+side*gap,slot,90,Y0);s.ram[o]=kind
    d=[i for i in range(20) if s.ram[0x300+32*i]==0x24]
    if not d:return "no door"
    D=0x300+32*d[0];x0=W(D+0x15);y0=int(s.ram[D+0xb]);x0s=int(s.ram[D+0xd]);start();l=[];to=RIGHT if side>0 else LEFT
    go(20,to,l,lambda:st()==0x0b);h=go(25,to|B1,l,lambda:W(0x119)!=0);c=W(0x119);k=int(V()[c-0xc000]) if c else 0;go(80,0,l)
    zip_=max([abs(l[i][2]-l[i-1][2]) for i in range(1,len(l)) if abs(l[i][2]-l[i-1][2])<200]+[0])
    if show:print((L,A,side,gap,slot,back),"door slot",d[0],"took",hex(k),"at","%x"%c,"fastest move",zip_,runs([(a,bool(c)) for a,c,_,_ in l])[:120])
    return k
bad=n=0
for L,A,x0 in ((0,2,560),(0,2,590),(2,2,150)):
    for w in (0,1,2,3,6):
        for jd in (RIGHT,LEFT,0):
            r=slope(L,A,x0,w,jd,w==0 and jd==RIGHT);n+=r is not None;bad+=bool(r)
print("slope: floating",bad,"of",n)
for L,A,sd in ((5,2,1),(5,2,-1),(1,1,-1),(1,1,1),(5,3,1),(5,3,-1)):
  R=Counter()
  for gap in (8,10,12,14,16,20):
    for slot in (0,19):
      for back in (-4,0,2):R[{0:"nothing",2:"the item",0x24:"THE DOOR"}.get(door(L,A,sd,gap,slot,back,False),"other")]+=1
  print((L,A,sd),dict(R))
