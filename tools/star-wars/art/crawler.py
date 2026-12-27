"""Inside the crawling fortress of the desert traders: levels 6 and 12."""
from works import *
TH={6:dict(P=("0c0608","20100e","3c1e16","643420","905030","bc7c4c","e8b888"),F=("140608","3c1210","782418","b44828","e08850","fcd0a0"),C=("140a06","402010","7c4418","b87828","e8b850","fff0b0"),B=("100808","301c14","5c3c24","8c6440","c09c6c","ecd8a8"),far=("0a0406","1c0a0c","3c1410","742814","b84c18","f09030","ffe080"),cap=("180c0c","50302c","94685c","ccaca0","f8ece0"),N=("30040c","a01828","f85038","ffb060","fff4c8"),glow="ff8030",acc="40d0ff"),
 12:dict(P=("060814","0e1428","1a2444","2a3c68","445c90","7088b8","b0c8e8"),F=("080a20","1c1c54","30348c","5058c0","8894e8","d8e0ff"),C=("081020","143054","24588c","4490c4","88ccec","e8fcff"),B=("080814","1c2040","343c68","586494","8c9cc4","ccdcf4"),far=("060614","100c2c","24144c","4c2078","8c34a0","d868c0","ffc0e0"),cap=("0c1018","344058","7084a0","b4c4d8","f4fcff"),N=("04103c","1050b0","30a8f0","a0f0ff","ffffff"),glow="c050ff",acc="ff7040")}
def gear(r,n,R,frames=4,hole=.28,spokes=5,k=.52):
    "a toothed wheel, turned by one tooth over its pictures"
    o=[];S=r+3
    for t in range(frames):
        a0=2*np.pi*t/n/frames;Y,X=np.mgrid[-S:S+1,-S:S+1].astype(float);d=np.hypot(X,Y);an=np.arctan2(Y,X)-a0;tooth=np.cos(an*n)>-.15;m=(d<r*.80+.5)|(d<r+.6)&tooth;m&=d>r*hole*.45;z=k-(X*.45+Y*.7)/r*.26;z=np.where(d>r*.62,z+.10,z);z=np.where(abs(d-r*.62)<.8,z-.22,z)
        if r>9:
            sp=(np.cos(an*spokes)<.35)&(d<r*.60)&(d>r*hole+1);z=np.where(sp,.10,z);m2=m
            if r>16:m=m&~((np.cos(an*spokes)<.25)&(d<r*.58)&(d>r*hole+2))
        z=np.where(d<r*hole,z+.14,z);e=m&~np.roll(np.roll(m,1,0),1,1);z=np.where(e,z+.20,z);e=m&~np.roll(np.roll(m,-1,0),-1,1);z=np.where(e,z-.22,z);a=np.zeros((*m.shape,4),"u1");a[m,:3]=tone(np.clip(z,.02,.98),R,dith=.4)[m];a[m,3]=255;o.append(a)
    return o
def belt(R,Rc,w=32,h=9,dir_=1,rollers=True,frames=5):
    "a strip of a conveyor: treads that run, wheels under them"
    o=[]
    for t in range(frames):
        a=np.zeros((h+7,w,4),"u1");Y,X=np.mgrid[:h+7,:w];mv=round(t*3.2);q=(X-dir_*mv)%16;l=np.where(Y<1,.80,np.where(Y<2,.62,np.where(Y<4,.40,.22)));l=np.where((q%8<2)&(Y<4),l+np.where(q<2,.26,.10),l);l=np.where((q%8==2)&(Y<4),l-.18,l);l=np.where(Y>=4,.07,l)
        for cx in(4,12,20,28):
            d=np.hypot(X-cx+.5,Y-8.5);an=np.arctan2(Y-8.5,X-cx+.5)-dir_*t*np.pi/10;l=np.where(d<4,.45-(X-cx+Y-8.5)*.045,l);l=np.where((d<4)&(d>1.2)&(abs(np.sin(an*2))<.32),l-.22,l);l=np.where(d<1.2,.9,l)
        l=np.where(Y>=13,np.where(Y==13,.40,.24),l);q2=(X+dir_*mv)%16;l=np.where((Y>=13)&(q2<2),l+.16,l);m=np.ones(l.shape,bool);c=tone(np.clip(l,.02,.98),R,dith=.2);a[...,:3]=c;a[...,3]=255;o.append(a)
    return o
def works_far(w,h,R,r):
    "the depth of the machine: furnaces, shafts, wheels standing in the glow; repeats sideways"
    M=Metal(w,h,2);A=M.mat(*R,n=12);Y,X=np.mgrid[:h,:w];l=np.full((h,w),.26)
    for gx,gy,s in((.12,.35,80),(.40,.7,90),(.66,.3,84),(.9,.7,70)):
        d=np.minimum(abs(X-gx*w),w-abs(X-gx*w));l=np.maximum(l,.26+.56*np.exp(-((d/s)**2+((Y-gy*h)/(s*.8))**2)))
    M.fill(0,0,w,h,A,0);M.l[:]=l+noise(h,w,3,r)*.012
    def dark(m,v):
        e=edt(m);M.l[m]=(v+np.clip(l*.30-.03,0,.16))[m];q=m&(e<1.6)&(l>.24);M.l[q]+=.10
    for v,n in((.20,8),(.12,7),(.06,5)):
        m=np.zeros((h,w),bool)
        for i in range(n):
            x=(i+.5+r.uniform(-.3,.3))*w/n;ww=r.uniform(4,15);d=np.minimum(abs(X-x),w-abs(X-x));m|=d<ww;yy=r.uniform(20,h-20)
            for j in range(3):q=int(r.uniform(10,h-20));m|=(d<ww+4)&(Y>q)&(Y<q+8)
            if r.random()<.6:
                R0=r.uniform(16,38);cx,cy=x+r.uniform(-30,30),yy;dd=np.minimum(abs(X-cx),w-abs(X-cx));q=np.hypot(dd,Y-cy);an=np.arctan2(Y-cy,dd);m|=(q<R0*.85)&~((q>R0*.35)&(q<R0*.68)&(np.cos(an*5)<.4))|(q<R0)&(np.cos(an*round(R0*.7))>0)
        for i in range(3):yy=r.uniform(0,h);m|=(abs(Y-yy)<r.uniform(3,7))
        dark(m,v)
    p=Pic(w,h);M.paint(p,.8);return p.c
def crawler(l):
    T=TH[l];L=lev(l);m=L["m"].copy();H,W=m.shape;h,w=H*32,W*32;r=G(l*7);k=kinds(L);M=Metal(w,h,l);t=mats(M);P=M.mat(*T["P"],n=11);F=M.mat(*T["F"],n=10);C=M.mat(*T["C"],n=10);Bm=M.mat(*T["B"],n=10);Cp=M.mat(*T["cap"],n=9);N=M.mat(*T["N"],n=8)
    emp=0 if l==6 else 0x13;blk_=m==emp;lab,n=label(blk_);out=np.zeros_like(blk_)
    for i,o in enumerate(find_objects(lab),1):
        q=lab==i
        if q.sum()>9 and (q[0].any() or q[-1].any() or q[:,0].any() or q[:,-1].any()):out|=q
    B=lambda *b:np.isin(m,b)
    wall=~out&~B(1,2,3,0x1b);lights=wallpanels(M,wall,r,P,t,.9);M.l=np.where(up32(wall),M.l*.92-.02,M.l)
    # openings into the depth, round-cornered, where nothing else is
    plain=B(0x14,0x15,0x16,0x17,0x18,0x13)&wall if l==12 else B(0x15,0x16,0x17,0x18)&wall
    used=np.zeros((H,W),bool);win=[];sizes=((5,2),(4,3),(3,2),(3,1),(2,2))
    for y in range(1,H-1):
        for x in range(1,W-2):
            a,b=sizes[int(r.integers(len(sizes)))]
            if y+b<=H and x+a<=W and plain[y:y+b,x:x+a].all() and not used[max(0,y-1):y+b+1,max(0,x-1):x+a+1].any() and r.random()<.16:used[y:y+b,x:x+a]=True;win.append((x*32+7,y*32+7,a*32-14,b*32-14))
    # pipes along the wall
    pm=B(*(range(0x25,0x40))) if l==6 else B()
    for y,x in np.argwhere(pm):
        X,Y=x*32,y*32;b=int(m[y,x]);M.fill(X,Y,32,32,t.D,.12)
        if b in(0x2e,0x3c,0x3e,0x34,0x35,0x31,0x2b,0x28):
            for i in range(4):M.pipe(X+4+i*8,Y,X+4+i*8,Y+32,3.4,C if (x*3+i)%5==0 else Bm,.27,.30)
        elif b in(0x2f,0x3b,0x3d,0x27,0x2d):
            for i in range(4):M.pipe(X,Y+4+i*8,X+32,Y+4+i*8,3.4,C if (y*3+i)%4==0 else Bm,.27,.30)
        else:
            for i in range(3):M.pipe(X+5+i*10,Y,X+5+i*10,Y+18-i*5,3.4,Bm,.27,.30);M.pipe(X+5+i*10,Y+18-i*5,X+32,Y+18-i*5,3.4,Bm,.27,.30);M.disc(X+5+i*10,Y+18-i*5,3.6,Bm,.29,.25)
            M.plate(X+2,Y+22,16,9,C,.30,.16,True,2)
        if r.random()<.35:M.plate(X+int(r.integers(2,14)),Y+int(r.integers(4,20)),14,7,Cp,.32,.16,True,2)
    for y,x in np.argwhere(B(0x19,0x1a) ):
        X,Y=x*32,y*32;hh=32
        M.plate(X+3,Y,26,hh,Bm if l==6 else F,.34,.16,True,0);M.sunk(X+8,Y+4,16,24,P,.20);M.pipe(X+16,Y+3,X+16,Y+29,4,C,.46,.42,rings=8)
        for a in(5,25):M.fill(X+a,Y+4,2,2,C,.8);M.fill(X+a,Y+24,2,2,C,.8)
    for q in win:window(M,*q,Bm,t,0);
    sol=(k==1);M.shade(up8(sol|(k==5)|(k==6)),20,.42);M.grime(k=.06);rust=np.clip(noise(h,w,14,r,2)-.55,0,1);M.l-=rust*.22*(M.m==P)
    # the hull outside
    o8=up32(out);M.m[o8]=t.D;d=edt(o8);M.l[o8]=(.30-np.clip(d/60,0,1)*.22)[o8]
    for y,x in np.argwhere(out):
        X,Y=x*32,y*32
        for j in range(32):
            for q in(0,1):M.l[Y+j,X+min(31,j+q)]+=.05;M.l[Y+j,X+max(0,31-j-q)]+=.03
        M.plate(X+10,Y+10,12,12,t.D,float(M.l[Y+16,X+16])+.02,.05,True,2);M.add(X,Y,32,1,.05);M.add(X,Y,1,32,.05)
    # walls of the hull
    for x,y,n in runs(B(2,3,0x1b),True):
        X,Y,N_=x*32,y*32,n*32;M.fill(X,Y,32,N_,F,.4)
        for a in(0,17):
            M.pipe(X+a+7,Y,X+a+7,Y+N_,7.4,F,.44,.44,rings=0)
            for yy in range(Y+2,Y+N_-5,16):M.plate(X+a+1,yy,13,6,Cp,.50,.2,True,2);M.fill(X+a+5,yy+2,5,2,t.K,.3)
        M.fill(X+15,Y,2,N_,t.K,.3)
    # floors
    for y in range(H):
        for x,_,n in runs(B(1)[y:y+1]):
            X,Y,N_=x*32,y*32,n*32;M.fill(X,Y,N_,32,F,.3)
            for j,v in enumerate((.86,.99,.80,.62)):M.fill(X,Y+j,N_,1,Cp,v)
            for j,v in enumerate((.12,.42,.36,.32,.30,.28,.26,.14)):M.fill(X,Y+4+j,N_,1,F,v)
            for q in range(X+4,X+N_-3,8):M.fill(q,Y+7,3,2,F,.72);M.add(q,Y+9,3,1,-.14)
            M.pipe(X,Y+17,X+N_,Y+17,4.8,C,.46,.46,rings=48);M.pipe(X,Y+25,X+N_,Y+25,3.6,Bm,.40,.42,rings=32);M.fill(X,Y+30,N_,2,t.K,.2)
            for q in range(X+20,X+N_-12,64):M.plate(q,Y+11,11,20,F,.46,.2,True,2);M.fill(q+4,Y+15,3,3,Cp,.8)
    # machines one stands on
    body=sol&~up32(B(1,2,3,0x1b))[::8,::8];bt=[]
    sp=np.zeros((H,W),bool)
    for x in range(W):
        for yy,_,n in [(a,b,c) for (a,b,c) in runs(body[:,x*4:x*4+4].all(1)[None])]:
            X,Y,N_=x*32,yy*8,n*8
            hang=yy>0 and sol[yy-1,x*4+1]
            if N_>16:
                M.plate(X,Y+12,32,N_-12,Bm,.42,.16,True,0);M.sunk(X+5,Y+20,22,max(4,N_-25),C,.40,.18)
                for q in range(Y+23,Y+N_-9,5):M.add(X+8,q,16,2,-.18);M.add(X+8,q+2,16,1,.14)
                if N_>60:M.lamp(X+13,Y+N_//2,6,3,N,.9)
            if hang and N_<=16:                            # lamp housings under the roof
                M.plate(X+2,Y,28,8,Cp,.45,.2,True,2);M.plate(X+5,Y+7,22,7,C,.5,.2,True,2);M.fill(X+8,Y+13,16,3,N,.95);sp[yy//4,x]=True;bt.append((X+16,Y+15));continue
            M.plate(X,Y,32,16,Cp,.56,.24,True,3);M.sunk(X+6,Y+6,20,6,t.K,.2,.1);M.fill(X+8,Y+8,16,2,N,.80);M.fill(X+3,Y+4,2,2,Cp,.95);M.fill(X+27,Y+4,2,2,Cp,.95);M.add(X,Y+15,32,1,-.2)
            if N_<=16 and not (yy+n<k.shape[0] and sol[yy+n,x*4+1]):  # it hangs free: brackets
                M.pipe(X+5,Y+16,X+12,Y+26,1.6,Cp,.42,.3);M.pipe(X+27,Y+16,X+20,Y+26,1.6,Cp,.42,.3);M.plate(X+10,Y+24,12,5,Bm,.42,.18,True,2)
    for y,x in np.argwhere(B(0x1f)):                       # platforms fixed under their upper half
        X,Y=x*32,y*32
    # belts: their bed (the running part is a moving picture)
    belts=[]
    for kd in(5,6):
        for x,y,n in runs(k==kd):belts.append((x*8,y*8,n*8,kd));M.fill(x*8,y*8,n*8,16,t.D,.3)
    # spikes
    sk=k==4;lab,n=label(up32(B(0x11,0x12))[::8,::8]&(up32(B(0x11))[::8,::8]))
    for y,x in np.argwhere(B(0x11)):
        X,Y=x*32,y*32;M.fill(X,Y+27,32,5,t.D,.35);M.fill(X,Y+27,32,1,Cp,.7)
        for i,(xx,hh) in enumerate(((3,20),(9,26),(16,22),(22,27),(28,21))):
            for j in range(hh):
                b=(j/hh)*3.6+.3
                for q in range(int(-b),int(b)+1):
                    if 0<=X+xx+q<w:u=q/(b+.4);M.m[Y+27-hh+j,X+xx+q]=N if j<4 else Cp;M.l[Y+27-hh+j,X+xx+q]=(.70 if u<-.2 else .95 if u<.25 else .40) if j>=4 else .75
    for y,x in np.argwhere(B(0x12)):
        X,Y=x*32,y*32;M.fill(X+27,Y,5,32,t.D,.35)
        for i,(yy,hh) in enumerate(((4,20),(11,26),(19,22),(27,25))):
            for j in range(hh):
                b=(j/hh)*3.4+.3
                for q in range(int(-b),int(b)+1):
                    if 0<=Y+yy+q<h:u=q/(b+.4);M.m[Y+yy+q,X+27-hh+j]=N if j<4 else Cp;M.l[Y+yy+q,X+27-hh+j]=(.95 if u<-.2 else .7 if u<.25 else .36) if j>=4 else .75
    # ladders, lifts
    for x,y,n in runs(k==3,True):
        if x%4==0:ladder(M,x*8+5,y*8,22,n*8,C)
    for x,y,n in runs(B(0x0b,0x10),True):
        X,Y,N_=x*32+4,y*32,n*32;M.fill(X,Y,24,N_,t.K,.4)
        for a in(0,22):M.pipe(X+a+1,Y,X+a+1,Y+N_,2,Cp,.5,.4,rings=12)
        for j in range(N_):M.fill(X+4,Y+j,16,1,N,.10+.16*(1-abs((j%32)-16)/16))
        for yy in range(Y+6,Y+N_-12,32):
            for j in range(6):M.fill(X+11-j,yy+j,2*j+2,1,N,.72)
            M.fill(X+9,yy+6,6,8,N,.5)
        if m[y,x]==0x10:M.plate(X-3,Y-1,30,6,Cp,.7,.2)
    p=Pic(w,h);M.n60*=.3;M.paint(p,.5)
    for x_,y_ in bt:shine(p,x_,y_+20,30,T["N"][3],16,4,.45)
    O=Out(p,(0,0),(0,w,0,h));O.solid=np.isin(k,(1,2,5,6));O.back(works_far(768,420,T["far"],r),.4,.25);common(O,r);far=ramp(*T["far"],n=9);Rg=ramp(*T["C"],n=9);Rb=ramp(*T["B"],n=9)
    for n_,(rr,te,R,kk) in dict(g8=(8,10,Rg,.55),g13=(13,14,Rb,.38),g20=(20,18,Rg,.33),g34=(34,28,ramp(*T["far"][:4],n=8),.45),g26=(26,22,ramp(*T["far"][:5],n=8),.42)).items():f=gear(rr,te,R,4,k=kk);O.sprite(n_,f);O.sprite(n_+"r",f[::-1])
    for kd,dr in((5,1),(6,-1)):O.sprite("belt%d"%kd,belt(ramp(*T["cap"],n=10),Rg,dir_=dr))
    for X,Y,N_,kd in belts:
        for q in range(0,N_,32):O.add("belt%d"%kd,0,8,X+q,Y,1.,0)
    # wheels seen through the openings and on the wall
    for X,Y,A_,B_ in win:
        g=("g34","g26","g34r","g26r")[int(r.integers(4))];O.add(g,0,0,X+r.uniform(0,A_)-30,Y+r.uniform(.2,.9)*B_-30,7.,0);
        if A_>60:O.add("g26r" if "r" not in g else "g26",0,0,X+r.uniform(0,A_)-30,Y+r.uniform(.2,.9)*B_-30,5.,0)
        O.add("warm",8,0,X+A_/2-26,Y+B_/2-26,r.uniform(5,12),50.)
    for y,x in np.argwhere(B(0x23,0x24) if l==6 else B()):
        X,Y=x*32,y*32;oy=0 if m[y,x]==0x23 else 8;O.add("g8",0,8,X-3,Y+oy-2,4.,0);O.add("g8r",0,8,X+14,Y+oy-2,4.,2)
    for y,x in np.argwhere(B(0x2a,0x25) if l==6 else B()):O.add("g8",0,8,x*32+13,y*32+(0 if m[y,x]==0x2a else 14),5.,0)
    fr=np.zeros((h,w),bool);fr=~up8(sol|(k>=3))&~up32(out|pm)
    for q in win:fr[q[1]-8:q[1]+q[3]+8,q[0]-8:q[0]+q[2]+8]=False
    c=0
    for _ in range(900):
        rr,n_=((20,"g20"),(13,"g13"))[int(r.integers(2))];x,y=int(r.integers(rr+4,w-rr-4)),int(r.integers(rr+4,h-rr-4))
        if fr[y-rr-3:y+rr+4,x-rr-3:x+rr+4].all():fr[y-rr-26:y+rr+26,max(0,x-rr-30):x+rr+30]=False;O.add(n_ if c%2 else n_+"r",0,8,x-rr-3,y-rr-3,5. if rr==20 else 4.,0);c+=1
        if c>(46 if l==6 else 40):break
    fr2=~up8(sol|(k>=3))&~up32(out);fl=np.argwhere(sol[1:]&~sol[:-1]&(k[:-1]==0));
    for i in range(26):
        y,x=fl[int(r.integers(len(fl)))];X,Y=x*8,(y+1)*8
        if fr2[max(0,Y-44):Y-2,max(0,X-8):X+12].all():O.add("steam",0,8,X-12,Y-38,r.uniform(5,8),r.uniform(0,15))
    un=np.argwhere(sol[:-1]&~sol[1:]&(k[1:]==0))
    for i in range(22):
        y,x=un[int(r.integers(len(un)))];X,Y=x*8+4,(y+1)*8;q=np.flatnonzero(sol[y+2:,x]);
        if len(q) and q[0]>4:O.add("oil",3,8,X,Y,float((q[0]+1)*8),.12,r.uniform(200,420)) if "oil" in O.names else (O.sprite("oil",drop(("30180c","a86828","ffd080") if l==6 else ("102050","50a0e0","e0ffff"))),O.add("oil",3,8,X,Y,float((q[0]+1)*8),.12,r.uniform(200,420)))
    for x_,y_ in lights:O.add(("tipb","tipy","tip","tipg")[int(r.integers(4))],7,8,x_+19+5*int(r.integers(4)),y_-3,r.uniform(20,70),r.uniform(20,90))
    for x_,y_ in bt:O.add("cone",8,8,x_-46,y_,40.,64.)
    for i in range(12):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(-.12,-.03),r.uniform(4,12),232.,1.)
    O.save(l);return p,O
if __name__=="__main__":
    for l in map(int,sys.argv[1:]):p,O=crawler(l);show(p,O,"c%02d.png"%l)
