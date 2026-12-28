"captions on strips of stick tape, in the dots of the game; pictures are 270 x 480 x 3"
import sys,numpy as np
sys.path.insert(0,"art")
import re
src=open("art/font_ui.py").read().split("ADS=[")[0]+"\n"+"F7.update("+open("art/font_ui.py").read().split("F7.update(",1)[1]
ns={}
try:exec(src,ns)
except Exception:
    import runpy;ns=runpy.run_path("art/font_ui.py")
F7=ns["F7"]
A,B,C=[np.array(c) for c in((240,243,248),(212,219,230),(160,172,192))]
INK={"n":(28,44,96),"r":(176,28,40)}
def width(s):return sum((len(F7[c][0]) if c!=" " else 3)+1 for c in s)-1
def tape(text,z=2,seed=1,ink="n",small=None):
    R=np.random.RandomState(seed);w=width(text)*z+22;h=7*z+10
    if small:w=max(w,width(small)+22);h+=11
    a=np.zeros((h+1,w+3,4),"u1")
    for j in range(h):
        l,r=R.randint(0,5),R.randint(0,5);i=np.arange(l,w-r);c=np.where((((i+j)&3)==0)[:,None],B,A)
        if j==h-1:c[:]=C
        c[0]=c[-1]=B;a[j,l:w-r,:3]=c;a[j,l:w-r,3]=255
    a[h,6:w-2:2,3]=130                                   # the shadow, one dot in two
    a[1:h,0:0]=0
    def put(s,x,y,z,col):
        for c in s:
            if c==" ":x+=4*z;continue
            g=F7[c]
            for j,row in enumerate(g):
                for i,b in enumerate(row):
                    if b=="1":a[y+j*z:y+j*z+z,x+i*z:x+i*z+z,:3]=col
            x+=(len(g[0])+1)*z
    put(text,(w-width(text)*z)//2,5,z,INK[ink])
    if small:put(small,(w-width(small))//2,7*z+8,1,INK["r" if ink=="n" else "n"])
    return a
def lay(p,s,x,y,part=1.):
    h,w=s.shape[:2];w1=max(0,min(w,int(round(w*part))));s=s[:,:w1];y0,y1,x0,x1=max(0,y),min(270,y+h),max(0,x),min(480,x+w1)
    if y1<=y0 or x1<=x0:return
    q=s[y0-y:y1-y,x0-x:x1-x];k=q[...,3:]/255.;p[y0:y1,x0:x1]=(p[y0:y1,x0:x1]*(1-k)+q[...,:3]*k).astype("u1")
if __name__=="__main__":
    from PIL import Image
    p=np.zeros((270,480,3),"u1")+np.array([200,224,240],"u1");y=4
    for t in(("THE NES CLASSIC",2,1,"n",None),("EVERY PICTURE REDRAWN",2,2,"n",None),("THE GLASS BREAKS",3,3,"r",None),("NEW FIGHTS",3,4,"r","24 MOVEMENTS, GRAPPLE, SHIRT OVER THE HEAD"),("BLADES OF STEEL HD 0.7",2,5,"n","ANDROID TABLET, TOUCH OR CONTROLLER")):
        s=tape(*t);lay(p,s,240-s.shape[1]//2,y);y+=s.shape[0]+6
    Image.fromarray(p).resize((1440,810),0).save("trl/a.png")
