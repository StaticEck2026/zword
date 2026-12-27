"""The game's own portraits with many tones, in front of the places they speak from.  Chapters 71 to 75, 93 to 95"""
import sys
from cockpit import *
from scn import all_,rgb
from pack import Out
SCR={n:(q,p) for n,q,p,_ in all_()[1]}
Image.MAX_IMAGE_PIXELS=None
def crop(l,x,y,dim=.42,tint=(1,1,1),z=1):
    c=np.asarray(Image.open("../v/c%02d.png"%l).convert("RGB").crop((x,y,x+W//z,y+H//z)).resize((W,H),0)).astype(float);g=c.mean(2,keepdims=True);return (c*.8+g*.2)*dim*np.array(tint)
def smooth(L,m,s):
    m=m.astype(float);return gauss(L*m,s)/np.maximum(gauss(m,s),1e-3)
def tones(q,pal,flat=1.):
    "brightness of the drawing with its chequered areas melted into half tones; lines stay sharp"
    c=rgb(q,pal).astype(float);L=(c@np.array([.3,.55,.15]))/255;m=q>0
    chk=np.zeros(q.shape);
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):chk+=(np.roll(q,(dy,dx),(0,1))!=q)
    dia=np.zeros(q.shape)
    for dy,dx in((1,1),(1,-1),(-1,1),(-1,-1)):dia+=(np.roll(q,(dy,dx),(0,1))==q)
    k=gauss(((chk>=3)&(dia>=3)).astype(float),1.0);k=np.clip(k*2.2,0,1)     # how chequered it is around here
    a=np.ones(q.shape,bool);s1=smooth(L,a,.95);s0=smooth(L,a,.55);return L*(1-k)*.62+s0*(1-k)*.38+s1*k,m,k
def rows(m,s=2.5,grow=0):
    "the shape between the leftmost and rightmost dot of each row"
    H_,W_=m.shape;l=np.full(H_,np.nan);r=np.full(H_,np.nan)
    for y in range(H_):
        x=np.flatnonzero(m[y])
        if len(x):l[y],r[y]=x[0],x[-1]
    ok=~np.isnan(l);y=np.arange(H_);l=np.interp(y,y[ok],l[ok]);r=np.interp(y,y[ok],r[ok]);l=np.minimum(gauss(l,s),l+3);r=np.maximum(gauss(r,s),r-3);X_=np.arange(W_)[None];o=(X_>=l[:,None]-grow)&(X_<=r[:,None]+grow);o[:y[ok][0]]=0;o[y[ok][-1]+1:]=0;return o
def body(m,cx,top,wid,seed,drop=.5):
    "shoulders in a cloak: a few broad folds that fall from the neck"
    h,w=m.shape;y,x=np.mgrid[:h,:w].astype(float);u=(x-cx)/wid;edge=top+40*abs(u)**1.9;k=(y>edge)&(abs(u)<1.05);r=G(seed);n=noise(h,w,30,r,2)
    ang=np.arctan2(x-cx,y-top+46)*5.2+n*.55;fold=np.cos(ang*2.1)*.5+np.cos(ang*4.7+1.3)*.22;l=.34-.16*u+fold*.17-.12*np.clip((y-edge)/60,0,1)+.22*np.exp(-(y-edge)/1.8)+noise(h,w,3,r)*.015
    collar=abs(y-edge-9-4*abs(u))<1.2;l=np.where(collar,l-.14,l);return k,l
def make(name,ch,back,dx,parts,fill,R,extra=None,front=None,dark=.75,textx=None,fx=None):
    q,pal=SCR[name];q=q.copy()[12:228];L,m,chk=tones(q,pal);sil=fill(q,m)|m
    big=lambda a,v=0:shift(a,dx,v)
    def shift(a,d,v):
        o=np.full((H,W),v,a.dtype);x0=max(0,d);x1=min(W,d+256);o[:,x0:x1]=a[:,x0-d:x1-d];return o
    c=back.copy();S_=big(sil,False);
    near=np.clip(gauss(S_.astype(float),16)*1.7,0,1)[...,None];c*=1-dark*near
    if textx is not None:t=np.clip((X-textx)/26,0,1)[...,None];c*=1-.42*t
    c=np.clip(c,0,255);n=8.;c=np.clip(np.floor((c+(by(H,W)-.5)[...,None]*n)/n)*n,0,255)
    p=Pic(W,H);p.set(np.ones((H,W),bool),c.astype("u1"));YY,XX=np.mgrid[:H,:256].astype(float)
    if extra:extra(p,"behind")
    mat,l=parts(q,L,m,sil,YY,XX,chk)
    P=Pic(256,H)
    for i,rr in enumerate(R):P.set(sil&(mat==i),tone(np.clip(l,.004,.99),rr,dith=.75))
    p.put(P,dx,0)
    if front:front(p)
    O=Out(p,room=(0,W,0,H))
    if fx:fx(O,p)
    O.save(ch);Image.fromarray(p.c).resize((W*2,H*2),0).save("../v/k%d.png"%ch)
GOLD=ramp("140804","4c2808","8c5410","c88c20","f0c848","fff0a0","fffce8",n=16)
def eye(m,l,YY,XX,x,y,r):
    d=np.hypot(XX-x,YY-y);k=d<r;l[k]=np.maximum(l[k],.55+.45*(1-d[k]/r))
def threepio(ch,back,crate):
    def parts(q,L,m,sil,YY,XX,chk):
        f=form(sil,16.);l=L*1.18+.02+f*.18;l=np.where(m,l,.05);u=(XX-60)/60;l=l+.07*np.cos((XX+YY*.6)*.5)*(YY>95)*(l>.3)*.12
        mat=np.zeros(q.shape,int);e=(np.hypot(XX-43,YY-(94-50+50-12))<0);return mat,l
    def front(p):
        M=Metal(W,H,7);a=M.mat(*crate,n=9);b=M.mat("020204","0c0e14","181c26",n=4);w=M.mat("180c02","7c4806","e89c20","ffe070",n=6)
        M.plate(98,162,64,60,a,.42,.2,True,4);M.plate(104,168,52,20,a,.34,-.14);M.vent(108,172,30,12,b,.3);M.lamp(143,173,4,3,w,.95,"ffb040",5);M.lamp(143,180,4,3,w,.4);M.rivets(98,162,64,54,10,.25);M.plate(104,192,52,30,a,.46,.14);M.plate(158,182,34,40,a,.36,.2,True,3);M.rivets(158,182,34,38,9,.2);M.grime(k=.09);M.paint(p,.5)
    make("p10_DDA0",ch,back,0,parts,lambda q,m:binary_closing_(m,5)|holes(m),[GOLD],front=front,textx=150,dark=.55)
def binary_closing_(m,n):P=np.pad(m,n+2);P[:, :n+2]|=False;return ero(dil(P,iterations=n),iterations=n)[n+2:-n-2,n+2:-n-2]
def holes(m):
    P=np.pad(m,((1,0),(1,1)),constant_values=False);P=np.concatenate([P,np.zeros((1,P.shape[1]),bool)]);
    lab,n=label(~P);return ~np.isin(lab,[lab[0,0]])[1:-1,1:-1]
def form(m,k):
    P=np.pad(m,((0,20),(20,20)),mode="edge");d=np.minimum(edt(P),k)/k;z=gauss(np.sqrt(np.clip(1-(1-d)**2,0,1))*k*.8,1.5);gy,gx=np.gradient(z);n=np.sqrt(gx*gx+gy*gy+1);r=((gx*.45)+(gy*.62))/n;return r[:-20,20:-20]*-1*-1
SKIN=ramp("180806","4c2010","8c4c28","c88050","ecb080","fcdcb4",n=15)
def ell(XX,YY,cx,cy,a,b):
    u,v=(XX-cx)/a,(YY-cy)/b;q=u*u+v*v;z=np.sqrt(np.clip(1-q,0,1));return u,v,q,z
def bhead(m,q):
    y,x=np.mgrid[:216,:256];pink=pinks(q);k=rows(m&(y<178)&~pink,3);e=((x-64)/50.)**2+((y-90)/84.)**2<1;return (k&((x<70)|e))|(e&(x>60)&(y>8)&(y<170))
def pinks(q):c=rgb(q,SCR["p12_DDD7"][1]).astype(int);return (c[...,2]>150)&(c[...,1]<90)
def ben(ch,back):
    WHITE=ramp("120c0a","443428","8c7860","c8b898","ece4cc","ffffff",n=14);CL=ramp("0a0604","2c180c","543420","84583a","b48858",n=11)
    # the drawing ends below the beard: the cloak goes on from there
    def fill(q,m):return bhead(m,q)|body(m,68,148,96,3)[0]
    def parts(q,L,m,sil,YY,XX,chk):
        u,v,qq,z=ell(XX,YY,64,96,52,84);li=np.clip(-u*.55-v*.18+z*.62,0,1);mat=np.zeros(q.shape,int);c=q&3;hue=q
        yellow=np.isin(rgbk(q,"p12_DDD7"),[1,2]);bk,bl=body(m,68,148,96,3);head=bhead(m,q)
        hair=(yellow|(~m))&((YY<48-0*XX)|(XX<22+0*YY)|(YY>118))|(m&((YY<36)|((YY>128)&(abs(XX-62)<48))));hair&=head
        m=m&~pinks(q);l=np.where(m,L*.86+li*.46-.12,.02+li*.10);l=np.where(yellow,np.maximum(l,.55+li*.35),l);l=np.where(m&~yellow&~hair,.10+li*.72+(L-.36)*.75+noise(216,256,3,G(4))*.02,l)
        mat[hair]=1;pink=(q>=1)&(rgb(q,SCR["p12_DDD7"][1])[...,2]>150)&(rgb(q,SCR["p12_DDD7"][1])[...,1]<90);m=m&~pink;l=np.where(pink,.04,l)
        ins=bk&~head;mat[ins]=2;l=np.where(ins,bl,l);
        l=np.where(head&~m&~hair,.03+li*.08,l);return mat,l
    make("p12_DDD7",ch,back,0,parts,fill,[SKIN,WHITE,CL],textx=150)
def rgbk(q,name):
    "0 black, 1 bright yellow or cream, 2 yellow, 3 other"
    c=rgb(q,SCR[name][1]).astype(int);r,g,b=c[...,0],c[...,1],c[...,2];o=np.full(q.shape,3);o[q==0]=0;o[(r>200)&(g>200)]=1;o[(r>150)&(g>170)&(b<90)]=2;return o
def hhead(m):
    y,x=np.mgrid[:216,:256];k=rows(m&(y<150),1);P=np.pad(k,14);P=ero(dil(P,iterations=11),iterations=11)[14:-14,14:-14];return P|rows(m&(y>=150)&(y<196)&(x<92),3)
def han(ch,back):
    HAIR_=ramp("0c0604","2c1409","54290f","80461c","b06c30","dca060",n=14);SH=ramp("0c0a0c","4c4038","a89880","ece0c4","fffdf0",n=10);RIM=ramp("04060c","0c1c40","2048a0","60a0f0",n=8);VE=ramp("040406","0e0e16","1c1c28","343442","565668",n=9)
    def fill(q,m):return hhead(m)|body(m,60,176,92,5)[0]
    def parts(q,L,m,sil,YY,XX,chk):
        c=rgb(q,SCR["p12_DAE3"][1]).astype(int);blue=(c[...,2]>c[...,0]+20)&m;u,v,qq,z=ell(XX,YY,64,102,33,62);li=np.clip(-u*.28-v*.20+z*.74,0,1);mat=np.zeros(q.shape,int)
        # the hair line: above the brow and at the temples
        line=47+((XX-63)/22.)**2*22*(XX<63)+((XX-63)/22.)**2*30*(XX>=63);face=(YY>line)&(XX>23)&(XX<88)&(YY<182)&(qq<1.35);neck=(YY>=140)&(YY<200)&(XX<70)&(XX>24)&m;face|=neck&~((c.sum(2)>560))
        shirt=(YY>138)&(XX<52)&(c.sum(2)>480)&m&(XX<YY*1.0-0)&((XX<30)|(YY>170));bk,bl=body(m,60,176,92,5)
        l=np.where(m,L*.95+li*.30-.06,.02);l=np.where(face&m,.06+li*.50+L*.80,l);l=np.where(face&~m,.05+li*.08,l);hair=~face;l=np.where(hair,np.where(m,L*1.05+.05,.05),l)
        mat[hair]=1;mat[shirt]=2;l=np.where(shirt,.30+L*.72,l);mat[blue]=3;l=np.where(blue,.72,l);ins=bk&~m&~hhead(m);mat[ins]=4;l=np.where(ins,bl*.9,l);return mat,l
    make("p12_DAE3",ch,back,0,parts,fill,[SKIN,HAIR_,SH,RIM,VE],textx=145)
def vader(ch,back):
    BL=ramp("010206","070a12","101826","20304a","4a78a8","a8dcff","ffffff",n=18);RD=ramp("100204","500810","c02030","ff8080",n=8);CA=ramp("010104","06070e","0e1220","1c2438","34486c",n=12)
    left=[(131,-4),(112,0),(97,13),(89,29),(87,50),(79,74),(69,98),(61,126),(54,150),(51,170)];pts=left+[(74,178),(100,176),(131,184)];pts=pts+[(262-x,y) for x,y in pts[::-1]]
    def poly():im=Image.new("1",(256,216));ImageDraw.Draw(im).polygon(pts,fill=1);return gauss(np.asarray(im).astype(float),1.6)>.5
    def fill(q,m):return poly()|body(m,131,158,122,9)[0]
    def parts(q,L,m,sil,YY,XX,chk):
        h=poly();bk,bl=body(m,131,158,122,9);d=edt(h);c=rgb(q,SCR["p12_DF15"][1]).astype(int);dome=np.clip(1-((XX-118)/40.)**2-((YY-36)/46.)**2,0,1);u=(XX-131)/80.
        l=.045+.11*np.exp(-d/1.6)*(1-.5*u)+.05*np.exp(-d/6.)+.07*dome**.7;g=gauss(np.where(m,L,0),2.4)*1.25;l=l+g*.75
        for x0,y0,x1,y1 in((87,50,99,74),(175,50,163,74)):pass
        l=np.where(m,np.maximum(.20+L*.88,l),l);mat=np.where(m&(c[...,0]>c[...,1]+30),1,0);k=bk&~h&~m;mat[k]=2;l=np.where(k,bl*.75,l);return mat,l
    make("p12_DF15",ch,back,61,parts,fill,[BL,RD,CA],dark=.30)
def bridge():
    "a great window at night, red light"
    p=space(77,"501010","301018",1.5);c=p.c.astype(float);c*=np.array([1.5,.8,.9]);M=Metal(W,H,21);a=M.mat("060204","1c0a10","3c141c","6c2028","b04038",n=9);b=M.mat("020103","0c0508","18090e",n=4);r=M.mat("200204","801018","e83828","ffb090",n=6)
    for x in(-10,86,182,278,374):M.pipe(x+10,0,x+10,150,5,a,.42,.3);M.fill(x+9,0,1,150,a,.85)
    M.plate(-4,60,W+8,7,a,.42,.2);M.plate(-4,146,W+8,12,a,.45,.2);M.rivets(0,146,W,12,10,.2);M.fill(0,158,W,58,b,.4)
    for x in range(-6,W,36):M.plate(x,160,35,26,a,.28,.14);M.sunk(x+5,165,25,12,b,.2)
    k=Kit(3,STEEL,DARK);g=G(4)
    for x in range(0,W,6):
        if g.random()<.5:M.fill(x,190+int(g.integers(0,3))*6,3,2,r,.6+.4*g.random())
    M.grime(k=.06);q=Pic(W,H);M.paint(q,.5);c[q.a]=q.c[q.a];return c
def artoo(ch,back):
    WH=ramp("0c1018","384050","7c8898","bcc6d0","eef4f8","ffffff",n=14);BU=ramp("040818","0c2060","1c48b8","4c90f0","b8e4ff",n=12);GR=ramp("06080c","202830","505c68","8c98a4","c8d0d8",n=10)
    def parts(q,L,m,sil,YY,XX,chk):
        c=rgb(q,SCR["p7_DF44"][1]).astype(int);bl=(c[...,2]>c[...,0]+60)&(c[...,2]>c[...,1]+30);gr=(abs(c[...,0]-c[...,2])<40)&(c.max(2)<140)&m;cy=(c[...,2]>200)&(c[...,0]<140);u=(XX-200)/21.;f=np.clip(.92-.55*(u+.35)**2,.2,1)
        l=np.where(m,L*.75*f+.18*f+.06,.05);mat=np.zeros(q.shape,int);mat[bl|cy]=1;mat[gr]=2;l=np.where(bl,.34*f+.12,l);l=np.where(cy,.82,l);l=np.where(gr,.52*f+.05,l);dome=(YY<44+12+0)&(YY<58);l=np.where(dome&gr,.62*f,l);return mat,l
    def floor(p,w):
        M=Metal(W,H,9);a=M.mat("0c0604","2c180c","5c3418","98602c","d8a058",n=9);b=M.mat("040202","100806","1c100a",n=4);M.plate(-3,190,W+6,5,a,.62,.2)
        for i in range(-9,30):M.plate(192+(i-9)*26-(0),195,25,24,a,.34+.05*((i*7)%3),.12)
        M.vent(300,200,40,10,b,.3);M.grime(k=.10);M.paint(p,.5);c=p.c.astype(float);y,x=np.mgrid[:H,:W].astype(float);d=((x-266)/30)**2+((y-202)/5)**2;s=d<1;c[s]*=.45;p.c=c.astype("u1")
    def fx(O,p):                                          # the beam of his lamp, trembling
        for i in range(2):
            a=np.zeros((120,170,4),"u1");y,x=np.mgrid[:120,:170].astype(float);t=(168-x)/168;w=3+38*t;d=abs(y-(24+44*t))/w;k=(d<1)&(t>0);v=np.clip((1-d)*1.5,0,1)*(.45+.55*(1-t));v=np.where((y.astype(int)+i)%3==0,v*1.35,v);v=np.clip(np.floor(v*6+by(120,170,i*2,i))/6,0,1);a[...,:3]=(np.array([70,150,255])*v[...,None]);a[...,3]=np.where(k&(v>.05),255,0);O.sprite("beam%d"%i,[a]);O.add("beam%d"%i,8,8,78,60,5+i*3,215)
    make("p7_DF44",ch,back,64,parts,lambda q,m:holes(m)|binary_closing_(m,2),[WH,BU,GR],extra=floor,textx=None,dark=.2,fx=fx)
JOB={71:lambda:threepio(71,crop(6,330,250,.50,(1.05,.95,.85)),("0c0604","341c10","6c4020","a47038","dcb070")),93:lambda:threepio(93,crop(14,500,300,.42,(.85,.95,1.1)),("06080c","1c2430","445060","7c8c9c","c0ccd8")),
 72:lambda:ben(72,crop(9,900,200,.55,(.9,1,1.1))),95:lambda:ben(95,crop(14,900,520,.40,(.9,1,1.1))),73:lambda:han(73,crop(5,560,40,.62,(1.05,.95,.9))),94:lambda:han(94,crop(13,300,60,.45,(.9,1,1.1))),
 74:lambda:vader(74,bridge()),75:lambda:artoo(75,crop(6,1200,520,.62,(1,.92,.85)))}
if __name__=="__main__":
    for a in sys.argv[1:] or JOB:JOB[int(a)]()
