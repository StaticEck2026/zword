# the places to play: every object, every door, rooms from left to right, scenes
from rooms import *
import random
CH=[RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,B2,B2,B2|LEFT,B2|RIGHT,DOWN,UP,DOWN|B1,B1|B2,0,UP|B2,DOWN|B2]
ROUNDS={W:sorted({b for a,b,c,p in STAGE if a==W}) for W in range(9)}
def alljobs(seed):
    J=[]
    for W in range(9):
        for A in range(NR[W]):
            for p in(0,1):
                for z in zones(W,A):J+=[("z",W,A,p,z,m) for m in range(2)]
                for o in objs(W,A):J+=[("o",W,A,p,o[1:5])]
                J+=[("r",W,A,p,x) for x in range(60,WID[W,A]*16-60,420)]
    J+=[("s",k,q) for k in range(18) for q in range(6)]+[("c",W,p) for W in range(9) for p in range(4)]
    random.Random(seed).shuffle(J);return J
def alive(R):
    if R[0x9a]<3:R[0x9a]=3
    if R[0xa3]==0:R[0xa3]=4
def put(R,x,y):
    v=x-(int(R[0x71])|int(R[0x72])<<8);y=max(0,y)
    if 8<=v<248:R[0x20d]=v;R[0x20b]=max(16,min(y,184));R[0x212]=0;R[0x20e]=R[0x20f]=0
def play(s,j,rnd,each=lambda s:0,q0=1.0):
    R=s.ram;N=lambda n:max(1,int(n*q0))
    if j[0]=="z":
        _,W,A,p,z,m=j;enter(s,W,A,z[2],max(0,z[3]-8),p,rnd=rnd.choice(ROUNDS[W]) if m else None)
        if m==0:R[0x8c]=1;R[0x9e]=5
        v=s.save()
        for pads in([UP],[DOWN],[RIGHT],[LEFT],[UP|B1,B1,RIGHT,LEFT,DOWN]):
            s.load(v);put(R,z[2],z[3]-8)
            for f in range(N(150)):
                alive(R);s.fast(1,pads[f//12%len(pads)]);each(s)
                if f==40:put(R,z[2],z[3])
            if R[0x60]!=3 or R[0x92]!=A or pads[0]&1:
                for f in range(N(700)):s.fast(1,rnd.choice(CH) if f%20<10 else 0);each(s)
    elif j[0]=="o":
        _,W,A,p,(x,y,t,pr)=j;enter(s,W,A,x+rnd.choice([-60,60]),max(24,min(y-8,150)),p,rnd=rnd.choice(ROUNDS[W]+[None]));v=s.save()
        for q in range(5):
            s.load(v);R[0x9e]=rnd.choice([0,3,9]);R[0x8c]=q&1
            if q==1:put(R,x,y-24)
            if q==2:put(R,x-20,y)
            if q==3:put(R,x+20,y)
            for f in range(N(170)):
                if f%12==0:pad=rnd.choice(CH)
                if q==4 and f%60==0:put(R,x,y-40)
                alive(R);s.fast(1,pad);each(s)
    elif j[0]=="r":
        _,W,A,p,x=j;enter(s,W,A,x,rnd.choice([0x20,0x40,0x60,0x80]),p);v=s.save();R[0x9b]=3
        for q in(0,1):
            if q:s.load(v)
            R[0x9e]=rnd.choice([0,5,0x15]);h=rnd.choice([7,17,29])
            for f in range(N(400)):
                if f%h==0:pad=rnd.choice(CH[:12]+[RIGHT,RIGHT|B1])
                alive(R);s.fast(1,pad);each(s)
    elif j[0]=="s":
        _,k2,q=j;R[0x90]=q;R[0xb6]=q%3;R[0xb8]=q&1;R[0x8f]=[0,1,0x80,0x83,5,2][q];R[0xb7]=[0,1,3,7,0xff,0][q];R[0xd2]=[0,7,1,3,0,0][q];R[0x60]=k2
        for f in range(N(1500)):s.fast(1,(rnd.choice([0,0,0,B1,B2,RIGHT,LEFT,UP,DOWN]) if f%31<4 and q%3 else 0));each(s)
    else:
        _,W,p=j;enter(s,W,0,200,0x40,p&1);R[0x9b]=3
        if p<2:R[0xa2]=2;R[0xa3]=0;R[0x9d]=p
        else:R[0x224]=1+p%3
        for f in range(N(1500)):
            if f%17==0:pad=rnd.choice(CH)
            s.fast(1,pad);each(s)
