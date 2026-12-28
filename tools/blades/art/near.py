"""The two scenes seen close: the shot at the goal, and the fight at the boards. 640 x 280, the old picture's left edge at 192."""
from stands import *;import stands,pickle
from big import *
W2,H2,LEFT=640,280,192
y,x=np.mgrid[0:H2,0:W2]
def base(top,foot,cap,edge,r):
    "ice from foot on; boards between cap and foot; returns picture and what"
    o=np.full((H2,W2),N["night"],"u1");s=lambda m,c:o.__setitem__(m,N[c]);w=np.zeros((H2,W2),"u1");ice=y>=foot
    s(ice,"ice");k=(x+y*2.1)%150;s(ice&((k>18)&(k<44)|(k>50)&(k<56)),"ice_l")
    for q in(18,44,50,56):s(ice&(np.abs(k-q)<1.6)&((x+y)%2==0),"ice_l")
    for a in range(64):
        X,Y,L_=int(r.integers(0,W2)),int(r.integers(foot+8,H2)),int(r.integers(6,22));c="ice_w" if a%3 else "ice_d";sl=r.choice([-.35,-.2,.2,.35])
        for t in range(L_):
            yy=int(Y+t*sl);
            if foot+4<yy<H2 and X+t<W2 and t%7!=5:o[yy,X+t]=N[c]
    w[ice]=16;return o,s,w,ice
def boards(o,s,cap,foot,adh,start,widths,r,scale=1):
    n=foot-cap;d=y-cap;b=(d>=0)&(d<n);s(b,"white");s(b&(d==0),"cap_l");s(b&(d>0)&(d<edge(scale)),"cap");s(b&(d==edge(scale)),"line");s(b&(d==edge(scale)+1),"grey");kk=n-edge(scale)*2-1
    s(b&(d>=kk),"kick");s(b&(d>=n-edge(scale)-1),"kick_d");s(b&(d>=n-1),"line");s(b&(d==kk-1),"grey_d");return b
def edge(s):return 2 if s==1 else 4
def big_text(t,z):
    m=text(t,1);return m.repeat(z,0).repeat(z,1)
def front():
    r=np.random.default_rng(5);o,s,w,ice=base(0,47,32,0,r)
    st=y<32;s(st,"night");s(st&(y%9==8),"step");s(st&(y%9==0),"line");w[st]=1
    for a in(64,216,424,576):k=st&(np.abs(x-a)<4);s(k,"step");s(k&(y%3==0),"step_l");w[k]=2
    g=(y>=17)&(y<32);p=g&(x%32==24);s(g&(y==31),"glass_l");s(p,"post");s(g&(x%32==25),"glass");w[g&((y==31)|(x%32==24)|(x%32==25))]=0
    q=(x+y)%64;sh_=g&((q>10)&(q<16)|(q>18)&(q<21))&((x+y*3)%4==0)&(y<31)&~p;s(sh_,"glass");w[sh_]=0
    boards(o,s,32,47,0,0,0,r)
    ad=["POLAR COLA","MOOSE OIL","TUNDRA TYRES","SNOWCAP TEA",None,None,"BIG TOOTH","NORTHSTAR FM","CHILL CHIPS","FROSTY'S"];A={a:(b,c) for a,b,c in ADS}
    X=42
    for t in ["FROSTY'S"][:0]+ad+["ICEPICK"]:
        if t is None:X+=36;continue
        m=text(t);wd=m.shape[1]+14;k=(y>=35)&(y<43)&(x>=X)&(x<X+wd);s(k,A[t][0]);s(k&((x==X)|(x==X+wd-1)),"grey_d");put(o,m,X+7,36,N[A[t][1]]);X+=wd+6
    s((y>=47)&(y<51)&((x+y)%2==0),"ice_d");s((y==47),"ice_s")
    # lines
    s(ice&(y>=208)&(y<213),"blue");s(ice&(y==208),"blue_l");s(ice&(y==72),"red");s(ice&(y==208)&(x%2==0),"blue")
    
    m=(y>72)&(y<80)&(np.abs(x-319.5)<33+(y-72)*.9);s(m,"crease");s(m&((x+y)%2==0),"ice_d");e=m&~nd.binary_erosion(m|(y<=72),S4);s(e,"red")
    for c in(LEFT-5,LEFT+260):
        d=((x-c)/61.)**2+((y-111.)/21.5)**2;m=d<=1;s(m&~nd.binary_erosion(m,S4),"red");k=((x-c)/6.)**2+((y-111.)/2.3)**2<=1;s(k,"red")
    # the net, dots of the game with new colours
    v=pickle.load(open(D+"/../scenes.pkl","rb"));e=[a for k,a in v.items() if k[:2]==(5,18) and k[3]==7][0];b,c=e[2],e[3]
    G=c[b[32:76,92:166]]&63;X0=LEFT+92;Y,Q=np.mgrid[32:76,X0:X0+74]
    pic=pickle_net(G,Y,Q);k=pic>0;o[32:76,X0:X0+74][k]=pic[k];w[32:76,X0:X0+74][k]=0
    stands.W=W2;stands.H=H2;L=[]
    S=w
    for j in range(-1,4):
        yy=8+j*9-8;off=(j%2)*4
        for xx in range(-4+off,W2,8):
            q=S[max(yy,0):max(yy+9,0),max(xx,0):xx+7]
            if q.size==0 or (q==1).sum()<14 or (q==2).any() or r.random()<.05:continue
            c_=(9 if xx<320 else 10) if r.random()<.42 else int(r.integers(0,9));L.append((xx,yy,int(r.choice(6,p=[.3,.2,.2,.14,.08,.08])),int(r.choice(4,p=[.45,.25,.15,.15])),c_,int(r.random()<.12)<<4))
    return o,w,L
def pickle_net(G,Y,Q):
    "red frame, white strings, dark behind"
    red=G==6;dark=G==0;bk=G==15;lt=G==16;P_=np.zeros(G.shape,"u1");h,w=G.shape
    lab,n=nd.label(red|bk,S8);z=[(lab==i).sum() for i in range(1,n+1)]
    fr=red|bk
    # inside: from the left post to the right one, above the goal line
    xs=np.nonzero(red[12])[0];a,b=xs.min(),xs.max();ys=np.nonzero(red.any(1))[0];top=2
    for j in range(h):
        if Y[j,0]>71 or Y[j,0]<34:continue
        q=np.nonzero(red[j]|bk[j])[0]
        if len(q)<2:continue
        l,r_=q.min(),q.max()
        if r_-l<40:l,r_=a,b
        for i in range(l,r_+1):
            P_[j,i]=N["net_l"] if ((Q[j,i]+Y[j,i])%4==0 or (Q[j,i]-Y[j,i])%4==0) else N["net_k"]
    P_[red]=N["red"];P_[bk&(P_>0)]=N["red_d"];up=np.zeros_like(red);up[1:]=red[:-1];P_[red&~up&(np.roll(red,1,1)|np.roll(red,-1,1))]=N["red_l"]
    P_[Y>71]=0;P_[(np.abs(Q-319.5)>30)&(Y<62)]=0;return P_
BIG="""
stand|....hhhhh....|...hhhhhhh...|...hhsssh....|...hsessee...|...hsssss....|....ssmss....|.....sss.....|...ccccccc...|..ccccccccc..|.ccdcccccdcc.|.ccdcccccdcc.|.ccdcccccdcc.|.ssdcccccdss.|...ccccccc...|...ddddddd...|...ddd.ddd...
cheer|.ss.hhhhh.ss.|.ss.hhhhhhss.|.cchhssshhcc.|.cc.sessescc.|.cc.sssss.cc.|.cccsmmmsccc.|..ccc.m.ccc..|..ccccccccc..|...ccccccc...|...ccccccc...|...dcccccd...|...dcccccd...|...dcccccd...|...ddddddd...|...ddddddd...|...ddd.ddd...
fist|....hhhhh.ss.|...hhhhhhhss.|...hhssshhcc.|...hsessescc.|...hssssshcc.|....smmmsccc.|...ccsssccc..|..cccccccc...|.cccccccc....|.ccdccccc....|.ccdccccc....|.sscccccc....|.sscccccd....|...ddddddd...|...ddddddd...|...ddd.ddd...
clap|....hhhhh....|...hhhhhhh...|...hhssshh...|...hsesses...|...hssssss...|....sssss....|...ccsssss...|..cccssscccc.|.ccccsssccccc|.ccdccsccdccc|..cccccccccc.|...ccccccc...|...dcccccd...|...ddddddd...|...ddddddd...|...ddd.ddd...
cap|....ccccc....|...ccccccc...|...cwwwccccc.|...hsesses...|...hsssss....|....ssmss....|.....sss.....|...ccccccc...|..ccwwwwwcc..|.ccdwwwwwdcc.|.ccdcccccdcc.|.ccdcccccdcc.|.ssdcccccdss.|...ccccccc...|...ddddddd...|...ddd.ddd...
"""
def big_people():
    D_={}
    for l in BIG.strip().split("\n"):n,*q=l.split("|");D_[n]=np.array([list((e+"."*13)[:13]) for e in q])
    return D_
def ring():
    r=np.random.default_rng(9);cap,foot=124,160;o,s,w,ice=base(0,foot,cap,0,r)
    st=y<cap;s(st,"night");w[st]=1
    for j in range(8):s(st&(y==j*15+12),"step");s(st&(y==j*15+13),"line")
    boards(o,s,cap,foot,0,0,0,r,2)
    g=(y>=79)&(y<cap);pp=g&((x-LEFT)%64==20);s(g&(y>=cap-3),"glass_l");s(g&(y==cap-1),"grey_k");s(g&(y==79),"glass_l");w[g&((y>=cap-3)|(y==79))]=0
    for q in range(3):
        k=g&((x-LEFT)%64==20+q);s(k,["post","glass_l","grey_k"][q]);w[k]=0
    q=(x-LEFT-20)%64+(y-79);k=g&(((q>16)&(q<24))|((q>27)&(q<30)))&((x-LEFT-20)%64<60)&((x+y)%2==0)&(y<cap-3)&(w==1);s(k,"glass");w[k]=0
    A={a:(b,c) for a,b,c in ADS}
    for i,t in enumerate(["FROSTY'S","MOOSE OIL","POLAR COLA","TUNDRA TYRES","SNOWCAP TEA","BIG TOOTH"]):
        X=LEFT+20-172-64+i*128;m=big_text(t,2);b_=(y>=cap+8)&(y<foot-10)&(x>=X)&(x<X+126);s(b_,A[t][0]);s(b_&((x==X)|(x==X+125)),"grey_d");put(o,m,X+(126-m.shape[1])//2,cap+12,N[A[t][1]])
    s((y>=cap)&(y<foot)&((x-LEFT)%64==20)&(y>cap+4)&(y<foot-9)&((x-LEFT-20)%128!=0)&(y<cap+8),"grey_d")
    s((y>=foot)&(y<foot+7)&((x+y)%2==0),"ice_d");s(y==foot,"ice_s");s(y==foot+1,"ice_d")
    L=[]
    for j in range(8):
        yy=-3+j*15;
        for xx in range(-6+(j%2)*7,W2,14):
            if r.random()<.06:continue
            c_=(9 if r.random()<.5 else 10) if r.random()<.45 else int(r.integers(0,9));L.append((xx+int(r.integers(-1,2)),yy,int(r.choice(6,p=[.3,.2,.2,.14,.08,.08])),int(r.choice(4,p=[.45,.25,.15,.15])),c_,(int(r.random()<.16)<<4)))
    return o,w,L
def goalie(n):
    for q in pickle.load(open(D+"/../figs.pkl","rb")):
        if q[0]==(1,n) or q[0][0]==1 and q[0][1]==n and int(q[4][0x30])==0x11:A=q[1];break
    ys,xs=np.nonzero(A);x0,y0=xs.min(),ys.min();A=np.pad(A[y0:ys.max()+1,x0:xs.max()+1],1);h,w=A.shape;o=np.zeros((h,w),int);S_,C_=A>>2,A&3
    mat={(0,1):"a",(0,2):"b",(1,1):"w",(1,2):"pad",(2,1):"pad",(2,2):"b",(3,1):"pad",(3,2):"a"}
    if n in(1,8,0x14):pass
    o[C_==3]=M["line"]
    for (p,q),m in mat.items():o[(S_==p)&(C_==q)&(A>0)]=M[m]
    # lone dots of cloth on the pads are their seams
    pad=o==M["pad"]
    for t in("a","b"):
        lab,k=nd.label(o==M[t])
        for i in range(1,k+1):
            m=lab==i;ring_=nd.binary_dilation(m,S8)&~m
            if m.sum()<=4 and pad[ring_].sum()>=3:o[m]=M["padd"]
    # the stick: narrow light parts beside white
    pad=o==M["pad"]
    for m,d,l in(("a","ad","al"),("b","bd","bl"),("pad","padd","padl")):
        q=o==M[m];r_=lambda dy,dx:sh(q,dy,dx);D_=q&(~r_(-1,0)|~r_(0,-1))&r_(1,0)&r_(0,1);L_=q&(~r_(1,0)|~r_(0,1))&r_(-1,0)&r_(0,-1)&~D_;o[D_]=M[d];o[L_&r_(-1,-1)]=M[l]
    k3=o==M["line"];ed=nd.binary_dilation(A==0,S4)
    for j,i in np.argwhere(k3&~ed):
        q=o[j-1:j+2,i-1:i+2].ravel();v=[np.isin(q,g).sum() for g in((2,3,4),(5,6,7),(17,18,19))]
        if max(v)>=3:o[j,i]=(M["ad"],M["bd"],M["padd"])[int(np.argmax(v))]
    return o[1:-1,1:-1],int(x0)-80,int(y0)-80
def puck(n):
    o,x0,y0=goalie(n);o[o>0]=np.where(o[o>0]==M["line"],M["black"],M["blackl"]);return o,x0,y0
def show(o,L,ppl,size,home="4b30ff",away="c72e00",W_=427,S=None,seed=1):
    im=np.array(PAL,"u1")[o];r=np.random.default_rng(seed);names=list(ppl)
    for xx,yy,h_,s_,c,k in L:
        cl=hexc(CLOTH[c]) if c<9 else hexc(home if c==9 else away);n="cap" if k>>4 else names[int(r.integers(0,4))] if size>9 else ("sit" if r.random()<.6 else "up" if r.random()<.2 else "sit2");a=ppl[n]
        f=.8 if yy<24 and size<10 else .62+.38*min(1,max(0,yy+15)/90) if size>9 else 1
        C_={"h":hexc(HAIR[h_]),"s":hexc(SKIN[s_]),"c":cl,"d":cl*.62,"e":hexc("302018"),"m":hexc("802020"),"w":hexc("f0f0f8"),"t":cl,"a":cl,"g":hexc("e8e8f0")}
        for i in range(a.shape[0]):
            for j in range(a.shape[1]):
                v=a[i,j];Y,X=yy+i,xx+j
                if v!="." and 0<=Y<H2 and 0<=X<W2 and S[Y,X]==1:im[Y,X]=C_[v]*f
    return im
if __name__=="__main__":
    a,w,L=front();A=show(a,L,people(),7,S=w);b,w2,L2=ring();B_=show(b,L2,big_people(),13,S=w2)
    def on(im,f,X,Y,p,flip=0):
        o,x0,y0=f
        if flip:o=o[:,::-1];x0=-x0-o.shape[1]
        ys,xs=np.nonzero(o);im[ys+Y+y0,xs+X+x0]=p[o[ys,xs]]
    p,q=palette(0x16,0x12),palette(0x1a,0x28)
    on(A,goalie(0x14),280,24,p);on(B_,fighter(0xf),LEFT+100,144,p);on(B_,fighter(0x12),LEFT+152,144,q,1)
    for i,n in enumerate((1,2,3,4,5,6,7,8,9)):on(A,goalie(n),60+(i%5)*56+(i//5)*230 if i<5 else 60+(i-5)*110,90 if i<5 else 150,q if i%2 else p)
    I=np.vstack([A,B_]);Image.fromarray(I).resize((1680,1440),0).save(D+"/../v_m.png")
