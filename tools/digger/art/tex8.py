"""All materials the 8-bit way: one dot is one dot of the game, five steps from the dark line to the bright spot, nothing in between.
Made 256 dots wide and doubled. k: kind of stone, dx dy: way to the middle of the stone."""
from stone import *
M=256
def out(L,DX,DY,K):
    d=lambda a:np.asarray(a).repeat(2,0).repeat(2,1);c=lambda a:np.clip(np.round(d(a)*2),-120,120).astype("i1")
    return dict(v=((d(L)+.5)/5*256).astype("u1"),k=d(K).astype("u1"),dx=c(DX),dy=c(DY))
def edge(I):
    "one dark dot where two stones meet"
    return (I!=np.roll(I,-1,1))|(I!=np.roll(I,-1,0))
def light(nx,ny,b,cut):
    nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.03,1));v=-.50*nx-.70*ny+.52*nz+b;L=np.ones(v.shape,int)
    for c in cut:L+=v>c
    return L
def marks(L,on,r,n,long,add):
    "short strokes, one step darker or lighter"
    H,W=L.shape
    for _ in range(n):
        x,y=r.integers(0,W),r.integers(0,H)
        if not on[y,x] or L[y,x]<2:continue
        for k in range(int(r.integers(1,long+1))):
            X=(x+k)%W;Y=(y+(k*int(r.integers(0,2)))//2)%H
            if on[Y,X] and 2<=L[Y,X]<4:L[Y,X]+=add
def rock(seed,sizes,flat=1.15,edgy=.5,corners=(6,9),gap=.70,kinds=2,cut=(.22,.66,.93),rough=.13,spots=160):
    r=np.random.default_rng(seed);P0=scatter(M,[(5.5,.5),(3.6,.3)],r,flat=1.1,gap=.66);A=stones(M,P0,r,flat=1.1,corners=(6,9),edgy=.4)
    P=scatter(M,sizes,r,flat=flat,gap=gap);B=stones(M,P,r,flat=flat,corners=corners,edgy=edgy);I=B[3];on=I>=0;J=np.where(on,I,A[3]+10000)
    b=tnoise(M,5,r,2)*rough;L=light(B[1],B[2],b,cut);l0=np.minimum(light(A[1],A[2],b,(.45,2,3)),2)
    marks(L,on,r,spots,4,-1);marks(L,on,r,spots//2,3,1)
    L=np.where(on,L,np.where(A[3]>=0,l0,0));e=edge(J);L[e]=0
    kind=r.integers(0,kinds,len(P)+1);return out(L,np.where(on,B[4],A[4]),np.where(on,B[5],A[5]),np.where(on,kind[I],0))
def soil(seed):
    "packed earth with pebbles, like the ground in the village"
    r=np.random.default_rng(seed);L=np.full((M,M),2);b=tnoise(M,16,r,2);L[b<-.42]=1
    for _ in range(620):
        x,y=r.integers(0,M,2);w=int(r.integers(2,6));c=int(r.choice([1,1,3]));L[y,(x+np.arange(w))%M]=c
        if w>4:L[(y+1)%M,(x+1+np.arange(w-3))%M]=c
    P=scatter(M,[(6,.05),(4.2,.06),(2.8,.05)],r,flat=1.6,gap=1.25);B=stones(M,P,r,flat=1.6,corners=(6,9),edgy=.4);on=B[3]>=0;S=light(B[1],B[2],0,(.12,.62,.95));e=on&edge(B[3]);L=np.where(on,S,L);rim=nd.binary_dilation(np.tile(on,(3,3)))[M:2*M,M:2*M]&~on;L[rim&(np.roll(on,1,0)|np.roll(on,1,1))]=0
    kind=1+r.integers(0,2,len(P)+1);return out(L,np.where(on,B[4],0),np.where(on,B[5],0),np.where(on,kind[B[3]],0))
def sand(seed):
    r=np.random.default_rng(seed);y,x=np.mgrid[0:M,0:M];w=tnoise(M,36,r,2)*9+tnoise(M,12,r,1)*1.5;p=((y+x*.25*4/4+w)%(M/20))/(M/20);L=np.full((M,M),3);brk=tnoise(M,14,r,2)
    L[(p<.10)&(brk>-.25)]=2;L[(p>.86)&(brk>-.05)]=4
    for _ in range(260):a,b=r.integers(0,M,2);L[a,b]=int(r.choice([2,2,4]));
    P=scatter(M,[(2.6,.010),(1.9,.012)],r,gap=2.6);B=stones(M,P,r,corners=(6,8));on=B[3]>=0;L=np.where(on,light(B[1],B[2],0,(.1,.7,2)),L);L[(np.roll(on,1,0)|np.roll(on,1,1))&~on]=1
    return out(L,np.zeros((M,M)),np.zeros((M,M)),np.where(on,1,0))
def ice(seed):
    t=facets(seed,[(17,.34),(12,.34),(8,.22),(5,.12)],.95,(5,8));return t
def facets(seed,sizes,edgy,corners):
    "cut stones: one flat tone for each side, and a bright edge up and left"
    r=np.random.default_rng(seed);P=scatter(M,sizes,r,flat=1.05,gap=.60);B=stones(M,P,r,flat=1.05,corners=corners,edgy=edgy);I=B[3];on=I>=0;a=np.arctan2(B[2],B[1]);T=B[6]
    L=np.full((M,M),2);v=-.55*np.cos(a)-.75*np.sin(a);rim=T>.60;L=np.where(rim,np.where(v>.35,4-(v<.72),np.where(v<-.30,1,2)),np.where(T>.3,2+(v>.1),3))
    y,x=np.mgrid[0:M,0:M];s=((x+y+(tnoise(M,30,r,1)*7).astype(int))%23)<2;L=np.where(on&~rim&s,np.minimum(L+1,4),L);P0=scatter(M,[(6,.6),(4,.3)],r,gap=.62);A=stones(M,P0,r,corners=(5,7),edgy=.9)
    L=np.where(on,L,np.where(A[3]>=0,1+(A[2]<-.3),0));J=np.where(on,I,A[3]+10000);L[edge(J)]=0
    kind=r.integers(0,2,len(P)+1);return out(L,np.where(on,B[4],A[4]),np.where(on,B[5],A[5]),np.where(on,kind[I],0))
def hewn(seed,bw=21,bh=16):
    r=np.random.default_rng(seed);L=np.zeros((M,M),int);DX=np.zeros((M,M));DY=np.zeros((M,M));K=np.zeros((M,M),int);y,x=np.mgrid[0:M,0:M];wob=np.round(tnoise(M,9,r,2)*.8).astype(int)
    for j in range(M//bh):
        cuts=[0]
        while M-cuts[-1]>bw*1.5:cuts.append(cuts[-1]+int(r.uniform(.75,1.3)*bw))
        off=int(r.integers(0,M));w=np.diff(cuts+[M])
        for c,q in zip(cuts,w):
            u=(x-off-c)%M;v=y-j*bh;k=(u<q)&(v>=0)&(v<bh);uu=u+wob*(v>1)*(v<bh-2);vv=v+wob*(u>1)*(u<q-2)
            l=np.full(k.shape,2);l[(vv<=1)|(uu<=1)]=3;l[(vv<=1)&(uu<q*.4)&(vv==0)]=4;l[(vv>=bh-3)|(uu>=q-3)]=1;l[(v==bh-1)|(u==q-1)]=0;l[((u==0)|(u==q-2))&((v==0)|(v==bh-2))]=0
            L[k]=l[k];DX[k]=(q/2-u)[k];DY[k]=(bh/2-v)[k];K[k]=int(r.integers(0,2))
    on=L>0;marks(L,on,r,420,4,-1);marks(L,on,r,160,3,1);return out(L,DX,DY,K)
def snow(seed):
    r=np.random.default_rng(seed);L=np.full((M,M),4);L[tnoise(M,12,r,2)<-.45]=3;return out(L,np.zeros((M,M)),np.zeros((M,M)),np.zeros((M,M),int))
ALL=dict(round=lambda:rock(3,[(15,.30),(10.5,.32),(7,.22),(4.4,.10)]),blunt=lambda:rock(8,[(17,.34),(11.5,.32),(7.5,.20),(4.6,.10)],flat=1.3,edgy=.82,corners=(5,8),spots=240),soil=lambda:soil(4),sand=lambda:sand(5),ice=lambda:ice(6),
 crystal=lambda:facets(7,[(13,.34),(9,.34),(6,.2)],.95,(5,7)),hewn=lambda:hewn(8),snow=lambda:snow(9))
def c3(s):return np.array([[int(ch)*85 for ch in c] for c in s.split()],"u1")
def R(*a):return [c3(s) for s in a]
# rock: two kinds near the open, two deep inside; earth and two pebbles, then the same deep inside; sand; wall behind (open, in shadow); what grows
def cave(rock,near,deep,soil,sand,back,moss,cover,trim):return dict(rock=rock,cover=cover,rock_r=R(*near,*deep),soil_r=R(*soil),sand_r=R(*sand),back_r=R(*back),moss_r=R(moss),trim=trim)
PEB=("000 111 222 332 333","000 110 220 331 333")
LOOK={
0:cave("round",("000 100 210 321 332","000 110 220 331 332"),("000 000 100 210 210","000 000 110 110 220"),("000 100 210 310 321",)+PEB,("100 210 321 332 333","000 111 222 333 333"),("000 000 001 011 011","000 000 000 001 001"),"010 010 120 230 331",1,"000 110 221 332 333"),
1:cave("round",("000 010 021 132 233","000 011 022 133 233"),("000 000 010 021 021","000 000 011 011 022"),("000 010 021 122 132","000 111 122 233 333","000 010 120 231 332"),("101 202 212 323 333","000 111 222 333 333"),("000 000 001 011 012","000 000 000 001 001"),"010 010 020 130 231",1,"000 011 122 233 333"),
2:cave("blunt",("000 100 200 310 321","000 100 210 321 332"),("000 000 100 200 200","000 000 100 100 210"),("000 100 200 210 310","000 100 211 322 333","000 110 210 320 331"),("110 210 320 331 333","000 111 222 333 333"),("000 000 001 001 101","000 000 000 001 001"),"100 110 220 320 331",1,"000 100 210 321 332"),
3:cave("round",("000 110 120 231 332","000 100 210 321 332"),("000 010 110 120 220","000 100 110 210 310"),("000 100 210 211 321",)+PEB,("100 210 320 331 333","000 111 222 333 333"),("000 000 000 100 100","000 000 000 000 100"),"010 010 120 230 332",1,"000 110 221 332 333"),
4:cave("blunt",("000 111 112 222 333","000 011 122 223 333"),("000 000 001 111 111","000 000 001 011 112"),("000 001 111 112 222","000 111 222 333 333","000 110 121 222 332"),("010 110 221 332 333","000 111 222 333 333"),("000 000 001 001 011","000 000 000 000 001"),"010 110 120 221 332",2,"000 111 222 333 333"),
5:cave("ice",("001 012 013 123 333","001 002 013 133 333"),("000 001 002 012 013","000 001 001 002 012"),("000 001 012 013 023","001 012 123 233 333","001 012 022 133 233"),("012 123 233 333 333","001 012 123 233 333"),("000 000 000 001 001","000 000 000 000 001"),"012 123 233 333 333",2,"001 012 123 233 333"),
6:cave("round",("000 110 210 321 332","000 101 211 322 333"),("000 000 100 110 210","000 000 001 101 101"),("000 100 210 211 321",)+PEB,("100 210 320 331 333","000 111 222 333 333"),("000 000 001 101 101","000 000 000 001 001"),"100 110 220 320 331",1,"000 100 210 321 332"),
7:cave("hewn",("000 210 321 332 333","000 111 222 332 333"),("000 000 110 210 210","000 000 111 111 222"),("000 100 210 211 321",)+PEB,("100 210 321 332 333","000 111 222 333 333"),("000 000 001 001 111","000 000 000 001 001"),"100 210 321 332 333",0,"000 111 222 332 333"),
8:cave("crystal",("100 201 302 313 333","100 101 202 313 333"),("000 100 101 201 202","000 001 101 101 202"),("000 101 201 212 313","100 201 312 323 333","100 101 202 313 333"),("201 312 323 333 333","100 201 312 323 333"),("000 000 001 101 101","000 000 000 001 001"),"201 302 313 323 333",0,"100 201 312 323 333")}
for l in LOOK.values():
    q=c3(l["trim"]);l["trim_r"]=[q[np.minimum(np.arange(13)*5//13,4)]]
if __name__=="__main__":
    from PIL import Image
    S=Image.new("RGB",(1548,1160));i=0
    for n in ("round","blunt","soil","sand","ice","crystal","hewn"):
        t=ALL[n]();v=(t["v"]//52).clip(0,4);k=[k for k in LOOK if LOOK[k]["rock"]==n];R_=LOOK[k[0] if k else 0][{"soil":"soil_r","sand":"sand_r"}.get(n,"rock_r")];im=np.zeros((512,512,3),"u1")
        for q in range(len(R_)):m=t["k"]==q;im[m]=R_[q][v[m]]
        S.paste(Image.fromarray(im[:380,:512]),(i%3*516,i//3*386));i+=1
    S.save("../v/a.png" if __import__("os").path.isdir("../v") else "v/a.png")
