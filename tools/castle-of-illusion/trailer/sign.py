"the stone signs of the trailer, in the dots and 64 colours of the game"
import re,numpy as np
F={m[0]:re.findall(r'"([x.]+)"',m[1]) for m in re.findall(r"'(.)' => \[(.*?)\]",open("letters.txt").read())}
X=dict(J="..xxx ...x. ...x. ...x. ...x. x..x. .xx..",K="x...x x..x. x.x.. xx... x.x.. x..x. x...x",M="x...x xx.xx x.x.x x.x.x x...x x...x x...x",P="xxxx. x...x x...x xxxx. x.... x.... x....",Q=".xxx. x...x x...x x...x x.x.x x..x. .xx.x",X="x...x x...x .x.x. ..x.. .x.x. x...x x...x",Y="x...x x...x .x.x. ..x.. ..x.. ..x.. ..x..",Z="xxxxx ....x ...x. ..x.. .x... x.... xxxxx")
X.update({"3":".xxx. x...x ....x ..xx. ....x x...x .xxx.","5":"xxxxx x.... xxxx. ....x ....x x...x .xxx.","7":"xxxxx ....x ...x. ..x.. .x... .x... .x...","8":".xxx. x...x x...x .xxx. x...x x...x .xxx.","0":".xxx. x...x x..xx x.x.x xx..x x...x .xxx.","1":"..x.. .xx.. ..x.. ..x.. ..x.. ..x.. .xxx.","2":".xxx. x...x ....x ..xx. .x... x.... xxxxx","4":"...x. ..xx. .x.x. x..x. xxxxx ...x. ...x.","9":".xxx. x...x x...x .xxxx ....x ...x. .xx..","6":"..xx. .x... x.... xxxx. x...x x...x .xxx.",",":"..... ..... ..... ..... ..xx. ..x.. .x...",".":"..... ..... ..... ..... ..... .xx.. .xx..","'":"..x.. ..x.. .x... ..... ..... ..... .....","-":"..... ..... ..... .xxx. ..... ..... .....","!":"..x.. ..x.. ..x.. ..x.. ..x.. ..... ..x.."})
F.update({k:v.split() for k,v in X.items()});F[" "]=["....."]*7
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)]+[255],"u1")
DARK,STONE,PALE,DEEP,SHINE,GOLD,WHITE,CREAM,RED,BROWN=map(H,"000055 5555AA AAAAFF 000055 FFFF55 FFAA00 FFFFFF FFFFAA AA0000 AA5500".split());DEEP=H("550055")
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
    "a slab of castle stones in a golden frame, with letters; lines: text or (text, size)"
    L=[(l,z) if isinstance(l,str) else l for l in lines];w=max(len(s)*6*k-k for s,k in L)+28;h=sum(7*k+6 for s,k in L)+12;a=np.zeros((h,w,4),"u1");R=np.random.RandomState(seed)
    a[3:-3,3:-3]=DARK;y=3                             # the stones, in rows
    while y<h-3:
        rh=min(8,h-3-y);x=3-R.randint(0,9)
        while x<w-3:
            n=R.randint(11,20);x0,x1=max(3,x),min(w-3,x+n)
            if x1-x0>1:
                a[y:y+rh-1,x0:x1-1]=STONE;a[y,x0:x1-1]=PALE if R.rand()<.7 else STONE;a[y+rh-2,x0:x1-1]=H("5500AA") if rh>3 else STONE
                for _ in range(n*rh//22):a[y+R.randint(0,max(1,rh-1)),R.randint(x0,x1-1)]=PALE if R.rand()<.5 else H("5500AA")
            x+=n
        y+=rh
    for o,c in((1,DARK),(2,GOLD),(3,SHINE),(4,BROWN),(5,DARK)):  # the frame
        o-=1;a[o,1:w-1]=a[h-1-o,1:w-1]=c;a[1:h-1,o]=a[1:h-1,w-1-o]=c
        if o==2:a[h-1-o,2:w-2]=GOLD;a[2:h-2,w-1-o]=GOLD
    for cy in(0,h-7):                                  # a red stone in every corner
        for cx in(0,w-7):
            a[cy:cy+7,cx:cx+7]=DARK;a[cy+1:cy+6,cx+1:cx+6]=GOLD;a[cy+1,cx+1:cx+6]=SHINE;a[cy+2:cy+5,cx+2:cx+5]=RED;a[cy+2,cx+2]=H("FF5555")
            for q in((0,0),(0,6),(6,0),(6,6)):a[cy+q[0],cx+q[1]]=0
    y=9
    for s,k in L:
        n=len(s)*6*k-k;a[y-2:y+7*k+2,(w-n)//2-3:(w+n)//2+3][...]=np.where((np.indices((7*k+4,n+6)).sum(0)%2==0)[...,None],DARK,a[y-2:y+7*k+2,(w-n)//2-3:(w+n)//2+3])
        text(a,(w-n)//2,y,s,k);y+=7*k+6
    return a
def lay(p,s,x,y):
    "p: 180x320x3"
    h,w=s.shape[:2];y0,y1,x0,x1=max(0,y),min(180,y+h),max(0,x),min(320,x+w)
    if y1<=y0 or x1<=x0:return
    q=s[y0-y:y1-y,x0-x:x1-x];k=q[...,3]>0;p[y0:y1,x0:x1][k]=q[...,:3][k]
if __name__=="__main__":
    from PIL import Image
    p=np.zeros((180,320,3),"u1")+np.array([85,170,255],"u1");y=4
    for t in(["EVERY LEVEL REDRAWN"],["6 WORLDS REDRAWN"],["NOW IN WIDESCREEN"],["TABLET - PC - BROWSER"],["1990"],[("HD",4)]):
        s=sign(t,2,y);lay(p,s,160-s.shape[1]//2,y);y+=s.shape[0]+4
    Image.fromarray(p).resize((1280,720),0).save("a.png")
