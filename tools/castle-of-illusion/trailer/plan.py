"what is seen when: pictures at 60 a second; the bars of the tunes are 144, 112, 80 and 144 pictures long"
import json,numpy as np
from make import run,film_,Sign
S=[];DARK=[];AT=[0]
def add(n,f,**o):S.append((n,f,o));AT.append(AT[-1]+n)
def best(c):r,k=c.split("/");return json.load(open("best_%s.json"%r))[int(k)]
def clip(c,d,n,**o):
    "n pictures of a run, d after the point the search chose"
    def f():
        q=best(c);a=run(q,q["i"]+d,n);return lambda i:a[i]
    add(n,f,**o)
def film(name,a,n):
    def f():
        v=film_(name,a,n);return lambda i:v[i]
    add(n,f)
# the story, with the tune of the title
film("st",760,144);film("st",1492,144);film("h4",60,144)
# before and after, with the tune of the forest
B=AT[-1];N0=138
def before():
    q=best("n0.3/0");i0=q["i"];new,old=run(q,i0,N0+224),run(q,i0,N0+224,True)
    def f(i):
        "the new look comes in from the left behind a bright edge"
        if i<N0:return old[i]
        if i>=N0+112:return new[i]
        p=np.array(old[i]);k=(i-N0)/111.;x=int(round(328*(k*k*(3-2*k))));p[:,:max(0,x)]=new[i][:,:max(0,x)]
        for d,c in((0,(255,255,255)),(1,(255,255,85)),(2,(255,170,0))):
            if 0<=x+d<320:p[:,x+d]=c
        return p
    return f
add(N0+224,before)
clip("n1.3/0",0,112);clip("n2.1/0",0,112);clip("n3.6/1",10,112);clip("n4.1/0",0,112)
SL=AT[-1]
def slide():
    q=best("n5.1/0");n2,o2=run(q,q["i"],112),run(q,q["i"],112,True)
    def f(i):
        x=int(round(160+108*np.sin(i/112*2*np.pi)));p=np.array(n2[i]);p[:,:x]=o2[i][:,:x];p[:,x:x+2]=(255,255,255);p[:,x-1:x]=p[:,x+2:x+3]=(0,0,85);return p
    return f
add(112,slide);W=AT[-1];clip("n5.4/3",13,112);TV=AT[-1];clip("n3.0/0",8,112,tv=28)
# all the bosses, with their tune
C=AT[-1]
for k,(r,d) in enumerate((("n1.0/0",0),("n0.1/0",10),("n3.5/1",10),("n2.2/0",0),("n4.4/1",10),("n5.6/0",8))):clip(r,d,40+10*(k==0))
BO=AT[-1]
for r in("b0/1","b1/0","b2/0","b3/0","b4/1"):clip(r,5,80)
def last(a):
    def f():
        q=best("b5/0");v=run(q,a if a else q["i"]+3,80);return lambda i:v[i]
    add(80,f)
clip("d/0",0,80);last(1186);last(0)
# the rainbow and the title, with the end of its tune
D=AT[-1];film("h3",684,144);LOGO=0
def title():
    import make;r=np.memmap("st.raw","u1",mode="r").reshape(-1,180,320);g=(r[3000:3100,10:50,70:250]&63)==(3|3<<2|0<<4);k=3000+int(np.argmax(np.count_nonzero((r[3001:3101,8:52,60:258]!=r[3000:3100,8:52,60:258]),(1,2))))+1;print("logo at",k)
    v=np.array(film_("st",k-144,421));v[144:,72:98,108:212]=v[143,72:98,108:212]   # without the blinking line: the sign hangs there
    return lambda i:v[i]
add(421,title);T=D+144
LEN=AT[-1]
SIGNS=[Sign(["1990"],B+10,B+126,3,y=27,x=240,top=True),Sign(["6 WORLDS REDRAWN"],B+N0+22,B+N0+108,y=23,top=True),Sign(["NOW IN WIDESCREEN"],B+N0+118,B+N0+220,y=23,top=True),
 Sign(["BEFORE"],SL+5,SL+108,2,x=66),Sign(["AFTER"],SL+5,SL+108,2,x=254,seed=5),Sign(["NEW WATER AND LIGHT"],W+27,W+109,y=23,top=True),Sign(["OLD TV MODE"],TV+48,TV+110),
 Sign(["ALL THE BOSSES"],BO+4,BO+76,y=25,top=True),Sign(["NO FLICKER"],BO+164,BO+236,y=25,top=True),Sign(["HD"],T+144+44,LEN+99,2,y=14,x=291,top=True,seed=8),Sign(["TABLET - PC - BROWSER"],T+144+72,LEN+99,1,y=60)]
DARK=[(D,D)]
