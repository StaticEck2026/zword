"what is seen when: pictures at 50 a second; the bars of the tunes are 96 and 101 pictures long"
import json,numpy as np
from make import run,job,Sign,P
T=np.array(np.load("title.npy",mmap_mode="r"));T[5600-1700:,84:102,60:260]=T[5715-1700,84:102,60:260]   # without the blinking line, the HD sign hangs there
S=[];DARK=[]
def clip(c,d,n,x=None,**o):
    "x: where he starts, if not where the search let him"
    r,k=c.split("/");q=json.load(open("best_%s.json"%r))[int(k)];q["x"]=q["x"] if x is None else x;a=run(q);assert q["i"]+d+n<=len(a),(c,len(a),q["i"]);S.append((n,lambda i:a[q["i"]+d+i],o));return q
def film(a,f,n):S.append((n,lambda i:a[f+i] if a.ndim==4 else P[a[f+i]],{}))
film(T,1790-1700,192);film(T,3590-1700,96);film(job("card0",240),84,96)
q=json.load(open("best_0.1.json"))[1];new,old=run(q),run(q,True);i0=q["i"]
S.append((96,lambda i:old[i0+i],{}))
def wipe(i):
    "the new look comes in from the left behind a bright edge"
    p=np.array(old[i0+96+i]);k=i/95.;x=int(round(328*(k*k*(3-2*k))));p[:,:max(0,x)]=new[i0+96+i][:,:max(0,x)]
    for d,c in((0,(255,255,255)),(1,(255,255,85)),(2,(255,170,0))):
        if 0<=x+d<320:p[:,x+d]=c
    return p
S.append((96,wipe,{}));S.append((96,lambda i:new[i0+192+i],{}))
clip("2.2/1",60,96);clip("5.0/0",40,96);clip("3.5/0",24,96);clip("4.2/0",0,96);clip("1.8/1",50,96);clip("6.9/0",70,96);clip("4.12/0",88,96)
clip("0.3/0",2,101);clip("5.5/0",84,101)
q2=json.load(open("best_2.6.json"))[1];n2,o2=run(q2),run(q2,True)
def slide(i):
    x=int(round(160+120*np.sin(i/101*2*np.pi)));j=q2["i"]+20+i;p=np.array(n2[j]);p[:,:x]=o2[j][:,:x];p[:,x:x+2]=(255,255,255);p[:,x-1:x]=p[:,x+2:x+3]=(85,0,0);return p
S.append((101,slide,{}));clip("5.7/0",60,101,tv=26)
c=[round(25.25*k) for k in range(9)]
for k,(r,d) in enumerate((("0.3/1",60),("1.0/1",130),("3.11/0",20),("1.1/0",20),("2.8/1",50),("3.1/1",40),("6.1/0",60),("4.4/0",150))):clip(r,d,c[k+1]-c[k])
clip("7.0/0",80,101,x=90)   # so he lands in the middle of the chariot, not on its edge
film(T,5397-1700,470)
LEN=sum(s[0] for s in S)
SIGNS=[Sign(["1991"],390,486,3),Sign(["EVERY LEVEL REDRAWN"],580,668),Sign(["NOW IN WIDESCREEN"],772,860),Sign(["124 ROOMS"],964,1052),Sign(["PLAY AS OBELIX TOO!"],1348,1442),Sign(["NEW WATER AND LIGHT"],1449,1543),
 Sign(["BEFORE"],1550,1644,2,x=66),Sign(["AFTER"],1550,1644,2,x=254,seed=5),Sign(["OLD TV MODE"],1671,1744),Sign(["NO SLOWDOWN"],1954,2047,2,y=46,top=True),Sign(["HD"],2051+216,LEN+99,4,y=57,top=True),Sign(["TABLET - PC - BROWSER"],2051+252,LEN+99,2,y=147)]
DARK=[(2051,2051)]
