"""The figures on the rink: the game's own dots, each given what it belongs to (helmet, face, shirt, stick, boot, blade ...), flat tones, one dark line."""
from rink import D,np,nd;import sys,pickle;sys.path.insert(0,D+"/..");import os
_c=os.getcwd();os.chdir(D+"/..");from zoom import best;O=best();os.chdir(_c)
M=dict(no=0,line=1,a=2,ad=3,al=4,b=5,bd=6,bl=7,w=8,wd=9,skin=10,skind=11,wood=12,woodd=13,boot=14,bootl=15,steel=16,pad=17,padd=18,padl=19,tape=20,mask=21,black=22,blackl=23,red=24,gold=25,goldl=26,goldd=27,snow=28,snowd=29,snows=30)
STICK={3:"11,16 17,22 22,22",4:"12,16 18,22 23,22",5:"19,16 25,22 30,22",6:"14,24 17,22 17,17",8:"15,13 15,15 17,19 18,22 21,18",9:"9,14 7,19 5,23 3,28",0xa:"8,13 7,17 5,22 3,25 2,27",0xb:"11,14 10,17 9,20 8,24 5,27",
0xc:"12,12 14,18 17,24 22,25",0xd:"7,12 9,17 12,23 17,24",0xe:"12,12 14,18 17,24 21,25",0xf:"13,13 15,17 17,22 22,20",0x10:"9,15 11,19 12,22 17,20",0x11:"9,14 10,17 12,22 17,20",0x2b:"18,10 21,13 25,16 31,17",0x2c:"10,12 11,15 15,13",
0x2d:"11,12 8,15 4,19 2,22 0,24",0x2e:"9,14 10,17 14,15",0x2f:"11,11 12,16 13,21 15,26",0x30:"3,13 14,2 20,1",0x31:"8,10 5,16 3,20 0,24",0x32:"18,4 22,5 28,8",0x33:"2,0 0,4 1,7 3,12 5,18",0x35:"14,6 18,2 21,0",0x36:"10,9 13,14 13,17",
0x37:"2,26 21,26 22,23",0x38:"2,26 21,26 22,23",0x39:"1,14 7,14 14,15 21,16 23,13",0x55:"0,14 12,2 15,1 19,1",0x56:"15,0 11,1 6,10 3,16 1,20",0x21:"1,1 4,0 16,12",0x3a:"1,4 3,9|11,9 9,15 5,26",0x3b:"16,17 15,21|17,20 19,23 21,26|14,7 13,10",0x54:"1,23 5,27",
0x65:"0,9 2,9|16,9 20,9 23,6",0x66:"0,9 2,9|16,9 20,9 23,6",0x67:"0,9 2,9|16,9 20,9 23,6",0x6b:"0,8 4,11 10,10 16,9",0x6c:"0,8 4,11 10,10 16,9",0x6d:"0,8 4,11 10,10 16,9",0x6e:"19,10 23,10 26,8",0x6f:"14,10 18,10 21,8",0x70:"14,10 18,10 21,8"}
for n in(0x23,0x68,0x69,0x6a):STICK[n]="1,6 2,9 4,10 23,10"
FACE={0x31:[(11,1),(11,2),(12,2)],0x32:[(8,2),(9,2),(8,3),(9,3)],0x37:[(14,2),(13,3),(14,3)],0x38:[(17,2)],0x39:[(25,2),(24,3)],0x55:[(9,14),(10,14),(8,15)],0x21:[(9,17),(10,17)],0x36:[(9,3),(8,4),(9,4)]}
BACK={6,8,0x2c,0x33,0x34,0x35,0x56,0x65,0x66,0x67,0x30,*range(0x12,0x21)}
def clip(n,v=0):
    A=O[n][v][0];ys,xs=np.nonzero(A);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();return A[y0:y1+1,x0:x1+1],int(x0-80),int(y0-80)
def near(h,w,chain,rad=1.01):
    Y,X=np.mgrid[0:h,0:w];d=np.full((h,w),99.)
    for c in chain.split("|"):
        p=[tuple(map(float,q.split(","))) for q in c.split()]
        for (a,b),(c_,e) in zip(p,p[1:]):
            L=(c_-a)**2+(e-b)**2;t=np.clip(((X-a)*(c_-a)+(Y-b)*(e-b))/max(L,1e-6),0,1);d=np.minimum(d,np.hypot(X-a-t*(c_-a),Y-b-t*(e-b)))
    return d<=rad
S4=nd.generate_binary_structure(2,1);S8=np.ones((3,3))
def sh(a,dy,dx,f=False):
    o=np.full_like(a,f);h,w=a.shape;o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h-max(dy,0),max(-dx,0):w-max(dx,0)];return o
def draw(n,v=None):
    v={2:1,7:1}.get(n,0) if v is None else v
    A,x0,y0=clip(n,v);A=np.pad(A,1);h,w=A.shape;s,c=A>>2,A&3;c=np.where(A>0,c,0);o=np.zeros((h,w),int)
    if n==2:o[c==3]=M["black"];o[c==1]=M["blackl"];return o[1:-1,1:-1],x0,y0
    out=nd.binary_propagation(np.pad(np.zeros((h-2,w-2),bool),1,constant_values=True),mask=A==0);hole=(A==0)&~out;lab,k=nd.label(hole)
    for i in range(1,k+1):
        if (lab==i).sum()>5:hole&=lab!=i
    if 0x57<=n<=0x5e:   # the referee: black trousers, striped shirt
        o[c==1]=M["black"];o[c==2]=M["skin"];o[c==3]=M["w"];top=np.nonzero((c>0).any(1))[0][0]
        k=(o==M["black"])&(np.arange(h)[:,None]<top+3);o[k]=M["black"]
        foot=(c==3)&(np.arange(h)[:,None]>top+16);o[foot]=M["steel"];l=(o==M["black"])&sh(o==0,0,1)&(np.arange(h)[:,None]>top+10);o[l]=M["blackl"];return o[1:-1,1:-1],x0,y0
    pad=(s==2)&(c>0);a,b,k3=(c==1)&~pad,(c==2)&~pad,(c==3);Y,X=np.mgrid[0:h,0:w]
    st=near(h,w,STICK[n],1.05)if 0 else np.zeros((h,w),bool)
    if n in STICK:st=np.pad(near(h-2,w-2,STICK[n]),1)
    if n in STICK:   # single dots at its ends
        lab,k=nd.label(b,S8)
        for i in range(1,k+1):
            q=lab==i
            if q.sum()<=3 and (np.hypot(*[c_[:,None]-e_[None,:] for c_,e_ in zip(np.nonzero(q),np.nonzero(np.pad(near(h-2,w-2,STICK[n]),1)))]).min()<2.9):st|=q
    wood=b&st
    # blades of the skates: small patches of the first colour among the black of the boots
    steel=np.zeros((h,w),bool);lab,k=nd.label(a,S8);nb=nd.binary_dilation(b|hole,S4)
    low=h*.52 if n not in(0x39,) else 3
    for i in range(1,k+1):
        q=lab==i
        if Y[q].min()>=low and (q&nb&~sh(k3,1,0)).sum()==0 and q.sum()<=14 and (nd.binary_dilation(q,S4)&k3).sum()>=1 and (n!=0x39 or X[q].max()<8 or Y[q].min()>9):steel|=q
        elif Y[q].min()<low and Y[q].max()>=h-3:steel|=q&(Y>=h-3)
    a&=~steel
    # face
    face=np.zeros((h,w),bool)
    if n in FACE:
        for q in FACE[n]:face[q[1]+1,q[0]+1]=True
        face&=b
    elif n not in BACK and n not in(0x3a,0x3b,0x54):
        r1=np.nonzero(a[2])[0];hx=int(r1[-1]) if len(r1) else 0
        face=b&(Y>=2)&(Y<=4)&(np.abs(X-hx)<=1)
    mask=np.zeros((h,w),bool)
    if n==0x3a:mask=(b|a)&(Y<=5)&(X>=12)
    if n==0x3b:mask=b&(Y<=3)&(X>=9)
    b&=~(wood|face|mask);o[a]=M["a"];o[b]=M["b"]
    # one tone of shade away from the light, one of light towards it; never both in a narrow place
    for q,m,d,l in((a,"a","ad","al"),(b,"b","bd","bl")):
        L_=q&~sh(q,1,0)&~sh(q,0,1)&sh(q,0,-1)&sh(q,-1,0);D_=q&~sh(q,-1,0)&~sh(q,0,-1)&(sh(q,1,0)&sh(q,0,1));o[L_]=M[l];o[D_]=M[d]
    o[pad&(c==1)]=M["padd"];o[pad&(c==2)]=M["pad"];o[hole]=M["w"]
    if 0x12<=n<=0x20:   # the cup
        cup=pad if n>0x14 else (Y<11)&(X>=w-7);o[cup&(c==1)]=M["goldd"];o[cup&(c==2)]=M["gold"];o[cup&(c==0)&nd.binary_fill_holes(A>0)]=M["goldl"]
        if n<=0x14:o[cup&(c==1)]=M["gold"];o[cup&(c==2)]=M["goldl"]
    o[face]=M["skin"];o[mask]=M["mask"]
    if n==0x3a:o[mask&a]=M["black"] if 0 else M["line"]
    o[wood]=M["wood"];o[steel]=M["steel"]
    # black: line outside, boots near the blades, inside the dark tone of what lies beside it
    o[k3]=M["line"];edge=nd.binary_dilation(~nd.binary_fill_holes(A>0)|((A==0)&~hole),S4)&k3;ds=nd.distance_transform_edt(~steel) if steel.any() else np.full((h,w),99.)
    block=nd.binary_opening(k3,np.ones((2,2)));boot=block&(ds<5.5)&(Y>h*.55 if n!=0x39 else X<10);
    inner=k3&~edge
    for y,x in np.argwhere(inner&~boot):
        if st[y,x] and n in STICK:continue
        q=o[y-1:y+2,x-1:x+2].ravel();ca=np.isin(q,(2,3,4)).sum();cb=np.isin(q,(5,6,7)).sum()
        if n in(0x3a,0x3b,0x54) and np.isin(q,(17,18)).sum()>2:o[y,x]=M["line"];continue
        if max(ca,cb)>=2:o[y,x]=M["ad"] if ca>=cb else M["bd"]
    o[boot&~edge]=M["boot"];o[boot&edge&sh(~(A>0),1,0)&(ds>1.5)]=M["bootl"]
    return o[1:-1,1:-1],x0,y0
def hx(s):return [int(s[i:i+2],16) for i in(0,2,4)]
TV=[0x626262,0x001fb2,0x2404c8,0x5200b2,0x730076,0x800024,0x730b00,0x522800,0x244400,0x005700,0x005c00,0x005324,0x003c76,0,0,0,0xababab,0x0d57ff,0x4b30ff,0x8a13ff,0xbc08d6,0xd21269,0xc72e00,0x9d5400,0x607b00,0x209800,0x00a300,0x009942,0x007db4,0,0,0,0xffffff,0x53aeff,0x9085ff,0xd365ff,0xff57ff,0xff5dcf,0xff7757,0xfa9e00,0xbdc700,0x7ae700,0x43f611,0x26ef7e,0x2cd5f6,0x4e4e4e,0,0,0xffffff,0xb6e1ff,0xced1ff,0xe9c3ff,0xffbcff,0xffbdf4,0xffc6c3,0xffd59a,0xe9e681,0xcef481,0xb6fb9a,0xa9fac3,0xa9f0f4,0xb8b8b8,0,0]
def tone(c):
    v=np.array([c>>16,c>>8&255,c&255],float);l=v@[.3,.59,.11]
    if l>200:return v,v*.74+[0,2,10],np.minimum(v*1.06+8,255)
    return v,v*.58,np.minimum(v*.80+66,255)
def palette(A,B):
    P=np.zeros((32,3));s=lambda k,c:P.__setitem__(M[k],hx(c) if isinstance(c,str) else c)
    a,ad,al=tone(TV[A]);b,bd,bl=tone(TV[B]);[s(k,v) for k,v in dict(a=a,ad=ad,al=al,b=b,bd=bd,bl=bl).items()]
    for k,c in dict(line="0c0e1a",w="f0f4fa",wd="b8c4d8",skin="f8b888",skind="c07848",wood="d8a050",woodd="8c5c28",boot="343c58",bootl="5c6888",steel="7c90b0",pad="d8a868",padd="8c5430",padl="f0d8a0",tape="282c40",mask="f0f4fa",black="20222e",blackl="4c5470",red="e03838",gold="f0c040",goldl="fff0a0",goldd="a87018",snow="f0f4fa",snowd="b8c4d8",snows="7c90b0").items():s(k,c)
    return P.clip(0,255).astype("u1")
if __name__=="__main__":
    from PIL import Image,ImageDraw
    ids=[int(x,16) for x in sys.argv[1:]] or [n for n in sorted(O) if n not in(0x3c,0x44,0x2a,0x52,0x53,0x60,0x61)];z=4;W_=14;S=Image.new("RGB",(W_*36*z,-(-len(ids)//W_)*50*z),(211,233,246));d=ImageDraw.Draw(S)
    for i,n in enumerate(ids):
        o,x0,y0=draw(n);p=palette(0x14,0x37) if i%3==0 else palette(0x16,0x12) if i%3==1 else palette(0x1a,0x28);im=Image.fromarray(p[o]).resize((o.shape[1]*z,o.shape[0]*z),0);m=Image.fromarray(((o>0)*255).astype("u1")).resize(im.size,0);x,y=i%W_*36*z,i//W_*50*z;S.paste(im,(x+2,y+12),m);d.text((x,y),"%x"%n,fill=(0,0,0))
    S.save(D+"/../v_m.png");print(S.size)
