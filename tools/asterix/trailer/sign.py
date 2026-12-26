"the wooden signs of the trailer, in the dots and 64 colours of the game"
import re,numpy as np
F={m[0]:re.findall(r'"([x.]+)"',m[1]) for m in re.findall(r"'(.)' => \[(.*?)\]",open("letters.txt").read())}
X=dict(J="..xxx ...x. ...x. ...x. ...x. x..x. .xx..",K="x...x x..x. x.x.. xx... x.x.. x..x. x...x",M="x...x xx.xx x.x.x x.x.x x...x x...x x...x",P="xxxx. x...x x...x xxxx. x.... x.... x....",Q=".xxx. x...x x...x x...x x.x.x x..x. .xx.x",X="x...x x...x .x.x. ..x.. .x.x. x...x x...x",Y="x...x x...x .x.x. ..x.. ..x.. ..x.. ..x..",Z="xxxxx ....x ...x. ..x.. .x... x.... xxxxx")
X.update({"0":".xxx. x...x x..xx x.x.x xx..x x...x .xxx.","1":"..x.. .xx.. ..x.. ..x.. ..x.. ..x.. .xxx.","2":".xxx. x...x ....x ..xx. .x... x.... xxxxx","4":"...x. ..xx. .x.x. x..x. xxxxx ...x. ...x.","9":".xxx. x...x x...x .xxxx ....x ...x. .xx..","6":"..xx. .x... x.... xxxx. x...x x...x .xxx.",",":"..... ..... ..... ..... ..xx. ..x.. .x...",".":"..... ..... ..... ..... ..... .xx.. .xx..","'":"..x.. ..x.. .x... ..... ..... ..... .....","-":"..... ..... ..... .xxx. ..... ..... .....","!":"..x.. ..x.. ..x.. ..x.. ..x.. ..... ..x.."})
F.update({k:v.split() for k,v in X.items()});F[" "]=["....."]*7
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)]+[255],"u1")
DARK,WOOD,PALE,SHINE,GOLD,WHITE,CREAM,RED=map(H,"550000 AA5500 FFAA55 FFFF55 FFAA00 FFFFFF FFFFAA AA0000".split())
def text(a,x,y,s,z,up=SHINE,low=GOLD):
    for dark in(1,0):
        for n,c in enumerate(s):
            for j,r in enumerate(F[c]):
                for i,q in enumerate(r):
                    if q=="x":
                        X_,Y_=x+(n*6+i)*z,y+j*z
                        if dark:a[Y_-1:Y_+z+1,X_-1:X_+z+1]=DARK
                        else:
                            a[Y_:Y_+z,X_:X_+z]=up if j<4 else low
def sign(lines,z=2,seed=1):
    "a board of planks with letters; lines: text or (text, size)"
    L=[(l,z) if isinstance(l,str) else l for l in lines];w=max(len(s)*6*k-k for s,k in L)+26;hs=[7*k+9 for s,k in L];h=sum(hs)+4;a=np.zeros((h+2,w+8,4),"u1");R=np.random.RandomState(seed);y=1
    for (s,k),hh in zip(L,hs):
        hh+=4 if len(L)==1 else 2;x0,x1=2+R.randint(0,3),w+4-R.randint(0,3);P=np.zeros((hh,x1-x0,4),"u1");P[:]=WOOD
        for _ in range(hh*(x1-x0)//46):
            j,i,n=R.randint(1,hh-1),R.randint(0,x1-x0),R.randint(4,20);P[j,i:i+n]=PALE if R.rand()<.6 else DARK
        P[0]=PALE;P[-1]=DARK;P[0,R.rand(x1-x0)<.12]=WOOD;P[-2,R.rand(x1-x0)<.3]=DARK
        for e,o in((0,1),(-1,-1)):
            cut=np.repeat(R.randint(0,3,hh//2+1),2)[:hh]
            for j,c in enumerate(cut):
                P[j,e if e==0 else e]=DARK
                for q in range(c):P[j,(q if e==0 else -1-q)]=0
                P[j,(c if e==0 else -1-c)]=DARK
        a[y:y+hh,x0:x1]=P
        for i in(x0+6,x1-9):
            for j in(y+3,):a[j:j+2,i:i+2]=H("AAAAAA");a[j,i]=WHITE;a[j+1,i+1]=H("555555")
        text(a,(w+8-(len(s)*6*k-k))//2,y+(hh-7*k)//2,s,k);y+=hh-1
    return a
def lay(p,s,x,y):
    "p: 180x320x3"
    h,w=s.shape[:2];y0,y1,x0,x1=max(0,y),min(180,y+h),max(0,x),min(320,x+w)
    if y1<=y0 or x1<=x0:return
    q=s[y0-y:y1-y,x0-x:x1-x];k=q[...,3]>0;p[y0:y1,x0:x1][k]=q[...,:3][k]
if __name__=="__main__":
    from PIL import Image
    p=np.zeros((180,320,3),"u1")+np.array([85,170,255],"u1");y=4
    for t in(["EVERY LEVEL REDRAWN"],["PLAY AS OBELIX TOO!"],[("ASTERIX HD",4),("TABLET - PC - BROWSER",2)],["IN 1991"]):
        s=sign(t,2,y);lay(p,s,160-s.shape[1]//2,y);y+=s.shape[0]+4
    Image.fromarray(p).resize((1280,720),0).save("a.png")
