"""Docking bay with the freighter: level 4."""
from works import *
FAL=set(range(0x17,0x34))|set(range(0x34,0x3e))|{0x5e,0x5f,0x60,*range(0x61,0x66),*range(0x6a,0x6f),*range(0x77,0x7c),0xa7,0xa8,*range(0xe8,0xf2)}
SH=set(range(0xbc,0xd1))|set(range(0xd3,0xe8))-{0xdb}
def bay(l=4):
    L=lev(l);m=L["m"];H,W=L["h"],L["w"];h,w=H*32,W*32;r=G(44);k=kinds(L);M=Metal(w,h,4);t=mats(M)
    P=M.mat("080a14","121828","1e2a40","2e3e58","445874","6480a0","9cb8cc",n=9);C=M.mat("201018","583028","946040","c89860","ecca90","fcecc4",n=9);out=outside(m);sol=k==1
    solid={0x94,0x95,0xa6,0x9c,0xa4,0x9e};wall=~out&~np.isin(m,[0x95,0x9e]);lights=wallpanels(M,wall,r,P,t,.8)
    # windows where the wall is bare
    bare=np.isin(m,[0,0xb0,0xb1,0xb2,0xb5,0xb6,0xaf,0xab,0x57,0xb7,0xb8,0xb9,0xbb,0xac,0x59]);used=np.zeros((H,W),bool);win=[]
    for y in range(1,H-3):
        for x in range(1,W-3):
            for a,b in((3,2),(2,1)):
                if y+b<H and x+a<W and bare[y:y+b,x:x+a].all() and not out[y:y+b,x:x+a].any() and not used[max(0,y-1):y+b+1,max(0,x-2):x+a+2].any() and np.isin(m[y+b:y+b+3,x:x+a],list(range(0x94,0xa7))+[0x9e]).any() and r.random()<(.75 if b==2 else .5):
                    used[y:y+b,x:x+a]=True;win.append((x*32+8,y*32+7,a*32-16,b*32-14));break
    for q in win:window(M,*q,C,t,1 if q[2]>60 else 0)
    # cables from beam to beam
    for x,y,n in runs(np.isin(m,[0xad,0xae,0xb3,0xb4])):
        for q in range(n*2):cable(M,x*32+q*16-4,x*32+q*16+22,y*32+1+q%2*2,r.uniform(9,20),t.D,.55)
        cable(M,x*32,x*32+n*32,y*32+1,16,t.R,.45)
    M.shade(up8(sol),20,.42);M.grime(k=.05)
    def frm(ids):return np.argwhere(np.isin(m,ids))
    # the freight, back to front
    for y,x in frm([0x96]):[longbox(M,x*32,y*32+j,t.S,r) for j in(0,16)]
    for y,x in frm([0x97]):[box16(M,x*32+i,y*32+j,t.B if j==0 else P,r,1 if j==0 else 0) for i in(0,16) for j in(0,16)]
    for y,x in frm([0x99,0x9b,0x9d]):[box16(M,x*32+i,y*32+j,P if (i and not j) or m[y,x]==0x9d else (t.O if r.random()<.18 else t.S),r) for i in(0,16) for j in(0,16)]
    for y,x in frm([0x9a]):[tank(M,x*32+i,y*32,t.B,t,r) for i in(0,16)]
    for y,x in frm([0xa3]):[box16(M,x*32+i,y*32+16-0,t.S,r,1) for i in(0,16)];
    for y,x in frm([0xa3]):M.plate(x*32,y*32+8,32,9,t.S,.5,.2,True,2)
    for y,x in frm([0x98]):bigbox(M,x*32,y*32,t.S,t,r)
    for y,x in frm([0x9f]):X,Y=x*32,y*32;M.plate(X,Y,64,32,t.O,.50,.22,True,5);M.sunk(X+6,Y+6,52,18,t.O,.30,.2);[M.add(X+9+j*6,Y+8,3,13,.16) for j in range(8)];[M.fill(X+a,Y+26,8,3,t.K,.3) for a in(8,48)]
    # pillars
    for x,y,n in runs(np.isin(m,[0x95]),True):
        side=np.isin(m[y,max(0,x-1)],[0x95]) or (x+1<W and m[y,x+1]==0x95);pillar(M,x*32,y*32-8,32,n*32+8,C,t.O,t,r)
    for y,x in frm([0x94,0x9c]):
        if y+1<H and m[y,x]==0x94:pillar(M,x*32,y*32+16,32,16,C,t.O,t,r)
    # floors
    for y in range(H):
        for x,_,n in runs(np.isin(m[y:y+1],[0x94,0xa6,0x9c,0xa4])):beam(M,x*32,y*32,n*32,24,t.Y,t)
    q=(M.m==t.Y)|(M.m==t.O);M.l=np.where(q,M.l+M.n9*.10+M.n3*.05-np.clip(noise(h,w,9,r,2)-.35,0,1)*.30,M.l)
    # ladders and the lift
    for x,y,n in runs(np.isin(m,[0xa1,0xa4,0x9c]),True):
        X=x*32+ (8 if True else 0);M.fill(X,y*32+(0),24-0,n*32,t.K,.28) if False else None;ladder(M,X+1,y*32,20,n*32,t.G)
    for x,y,n in runs(np.isin(m,[0xa2,0xa5]),True):
        X,Y,N=x*32+5,y*32,n*32;M.fill(X,Y,22,N,t.K,.4)
        for a in(0,20):M.pipe(X+a+1,Y,X+a+1,Y+N,1.8,t.S,.5,.4)
        for j in range(N):M.fill(X+3,Y+j,16,1,t.B,.16+.14*(1-abs((j%32)-16)/16))
        for yy in range(Y+6,Y+N-12,32):
            for j in range(6):M.fill(X+10-j,yy+j,2*j+2,1,t.O,.62)
            M.fill(X+8,yy+6,6,8,t.O,.45)
        if m[y,x]==0xa5:M.plate(X-4,Y-1,30,5,t.S,.7,.2)
    # the floor of the bay
    Y0=(H-1)*32;Y,X=np.mgrid[:32,:w];z=.62+noise(32,w,3,r,1,20)*.06+noise(32,w,16,r,2,60)*.08-np.clip(Y-3,0,40)*.012;z=np.where(Y==0,.93,np.where(Y==1,.99,np.where(Y==2,.72,z)));z=np.where((X%96==0)&(Y>2),z-.25,z);z=np.where((X%96==1)&(Y>2),z+.08,z);M.l[Y0:]=z;M.m[Y0:]=C
    for x in range(0,w,96):M.fill(x+4,Y0+13,88,6,t.Y,.62);[M.fill(x+4+j*12+i,Y0+13+i//1%6,6,1,t.K,.3) for j in range(7) for i in range(6)]
    # doors
    for y,x in frm([0xa9]):X,Yt=x*32,y*32+16;M.plate(X,Yt,32,48,t.S,.6,.2,True,5);M.sunk(X+5,Yt+6,22,42,t.K,.2);[M.fill(X+6,Yt+8+j,20,1,t.B,.08+j*.006) for j in range(40)];M.fill(X+8,Yt+2,16,3,t.Y,.95)
    M.n60*=.3;p=Pic(w,h);M.paint(p,.5)
    # the craft
    R=ramp("08080e","1c2028","343a44","555c64","808890","b0b6b8","dce0dc","fcfcf4",n=12);R2=ramp("040a18","0c2444","1c4c80","3c84b8","90d0e8","ecfcff",n=9)
    def under(x0,x1,y,k=.45):                              # the shadow on the ground
        a=p.c[y:y+9,x0:x1].astype(float);xx=np.linspace(-1,1,x1-x0);e=np.clip((1-xx**2)*3,0,1)[None,:,None]*np.clip(1-np.arange(9)/9,0,1)[:,None,None];p.c[y:y+9,x0:x1]=(a*(1-k*e)).astype("u1")
    for a in((40,280),(352,552),(640,832),(896,1090),(1170,1600)):under(*a,992)
    ship(p,L,(32,928,288,992),SH,R,R2,(0,45));
    for a in((352,928,560,992),(640,928,836,992),(896,928,1090,992)):ship(p,L,a,SH,R,R2,(0,44),7)
    fm=ship(p,L,(1152,832,1648,992),FAL,R,R2,(0,111),9,.16)
    O=Out(p,(0,0),(0,w,0,h));O.solid=(k==1)|(k==2)|(k==3)&~np.roll(k==3,1,0);back_town(O,r,420,20);common(O,r);far_n=3
    for i,(n_,y,v) in enumerate((("a",90,.34),("b",120,-.55),("c",70,.16),("b",150,.7))):O.add(n_,2,1+i%2,i*260,y,v,.1,2.)
    for i in range(5):O.add("bird",2,2,i*130+r.uniform(0,40),r.uniform(60,130),.45+r.uniform(-.1,.2),.2,5.,7.)
    for i in range(12):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.03,.10),r.uniform(4,12),232.,1.)
    im=L["im"].astype(int);ye=(im[...,0]>180)&(im[...,1]>180);
    # lamps: those of the original on hulls and floor
    v=im.max(2);wh=(v>=250)
    for y,x in np.argwhere(np.isin(m,list(FAL|SH|{0x56,0xdb}))):
        b=im[y*32:y*32+32,x*32:x*32+32];q=(b.min(2)>=180);
        for yy,xx in np.argwhere(q[1:-1,1:-1])+1:
            c=b[yy-1:yy+2,xx-1:xx+2].max(2)
            if 1<yy<30 and 1<xx<30 and (b[yy-2,xx]==0).all() and (b[yy+2,xx]==0).all() and (b[yy,xx-2]==0).all() and (b[yy,xx+2]==0).all() and (c>0).sum()>=5:
                X_,Y_=x*32+xx,y*32+yy;fl=Y_>980;p.c[Y_-1:Y_+1,X_-1:X_+1]=hx("ffe890" if fl else "d8f0ff");O.add("warm" if fl else "cold",8,8,X_-(26 if fl else 24),Y_-(26 if fl else 24),r.uniform(12,30),44 if fl else 34)
    for x_,y_ in lights:
        if r.random()<.8:O.add(("tipb","tipy","tip","tipg")[int(r.integers(4))],7,8,x_+19+5*int(r.integers(4)),y_-3,r.uniform(20,70),r.uniform(20,90))
    # lamps under the ceilings
    cnt=0
    for y in range(H-2):
        for x in range(1,W-1):
            if m[y,x]==0xa6 and wall[y+1,x] and wall[y+2,x] and not np.isin(m[y+1,x],[0x95,0xa1,0xa2]) and (x+y*2)%5==0:
                X_,Y_=x*32+16,y*32+24;p.c[Y_:Y_+3,X_-7:X_+7]=hx("3a3e4c");p.c[Y_+3:Y_+5,X_-6:X_+6]=hx("fff4c0");O.add("cone",8,8,X_-46,Y_+3,40.,60.);cnt+=1
    # steam at the ships
    for x,y in((75,975),(470,972),(1010,972),(1195,960),(1420,958)):O.add("steam",0,8,x,y-36,7.,x*.3)
    for x,y in((1300,955),(700,968)):O.add("spark",0,8,x,y,3.,0)
    O.save(l);return p,O
if __name__=="__main__":
    p,O=bay();show(p,O,"c04.png");show(p,O,"c04b.png",780,1024,2,1)
