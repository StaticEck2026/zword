"""What lives and grows in the caves without having a part in the game. name -> (picture, corner x, y, tint: 0 own colours 1 rock 3 moss 4 far wall)
Names: up_* stands on the ground (corner = foot, middle); down_* hangs from a ceiling (corner = root)."""
from things import *
r_("shcap","2a0c3a 6a2a86 b45ac8 eca4f0 ffe8ff");r_("shblue","08284a 1468a0 38b8dc 9af0f4 f0ffff");r_("shred","4a0c10 a8241c ea5a38 ffa878 ffe8cc");r_("stalk","4a3c2a 8a7656 c8b48c f0e2c0")
r_("leafy","0c2410 1f5a20 4a9a30 93d054 e4fa9c");r_("leafb","04281c 0e6440 2aa86a 7ce4a0 dcffe0");r_("leafd","2e1c08 6e4a16 b4862c e8c868 fff2bc");r_("rootd","140c06 38220e 66421e 9c7038 cca060");r_("cr0","12224a 2c5cb0 64b0f0 b8ecff ffffff",7);r_("cr1","3a1a06 a0560e f0a030 ffe07a fffce0",7);r_("cr2","2a0a4a 7a2cb8 c078f0 ecc4ff ffffff",7);r_("cr3","4a0a2e b8286e ff74ac ffc4de ffffff",7)
r_("iron","0e0f12 2a2d34 555b66 8b93a0 ccd4de");r_("webs","8a8a94 c8c8d2");r_("frog","0c2a08 2c7a18 6cc030 c4f070 fbffcc")
D_={}
def put(n,s,ox,oy,tint=0,line="140c08"):
    im=s.finish(line=line) if not isinstance(s,np.ndarray) else s
    a=gray(im) if tint else im;q,x,y=crop(a,-ox,-oy);D_[n]=(q,x,y,tint)
def T_(w=40,h=40,ox=20,oy=34):s=Thing(w,h,ox,oy);s.oyy=oy+3;return s
def decor():
    r=np.random.default_rng(12)
    # ferns and tufts, sway by rows
    for i in range(3):
        for nm,m in(("fern","tint"),):
            s=T_(60,44,30,40);g=np.random.default_rng(i+4)
            for j in range(4+i):
                a=(-1+2*j/(3+i))*g.uniform(.85,1.1);L=g.uniform(10,14.5)*(1-.2*abs(a));P=[(0,1)]+[(np.sin(a*1.15*t)*L*t*.95,1-np.cos(a*1.15*t)*L*t) for t in(.35,.7,1)];s.tube(P,[.42,.36,.3,.15],m,j)
                for t in np.linspace(.3,.96,6):
                    x=np.sin(a*1.15*t)*L*t*.95;y=1-np.cos(a*1.15*t)*L*t;l=(1.15-t)*2.0+.5
                    for d in(-1,1):b=a*1.6*t+d*1.15;s.l((x,y),(x+np.sin(b)*l,y-np.cos(b)*l*.75+.5),.32,.14,m,j+.5)
            put("up_%s%d"%(nm,i),s,30,40,3)
        s=T_(32,28,16,26);g=np.random.default_rng(i+40)
        for j in range(11):
            a=g.normal(0,.5);L=g.uniform(3,9);s.tube([(j*.8-4,1),(j*.8-4+a*L*.3,1-L*.6),(j*.8-4+a*L*.9,1-L)],[.55,.4,.14],"tint",g.uniform(0,4))
        put("up_tuft%d"%i,s,16,26,3)
    # mushrooms
    for c,m in(("a","shcap"),("b","shblue"),("c","shred")):
        for i in range(3):
            s=T_(36,36,18,32);g=np.random.default_rng(i*3+ord(c))
            for j in range((1,3,4)[i]):
                x=(0,-3.4,3.2,.4)[j] if i else 0;h=g.uniform(3.2,9.5)*(1 if j<3 else .5);R=g.uniform(2.2,3.9);b=g.normal(0,.9)
                s.tube([(x*.7,1),(x+b*.4,1-h*.5),(x+b,1-h)],[1.05,.75,.7],"stalk",j*4);s.b(x+b,1-h,R,R*.72,m,j*4+3,cut=lambda u,v:v<.30);s.b(x+b,1-h+R*.18,R*.86,.45,"stalk",j*4+2)
                for q in range(4):s.dab(x+b+g.uniform(-.6,.6)*R,1-h-g.uniform(.1,.5)*R,.42,.32,"fff6e6" if c!="b" else "e8ffff")
            put("up_shroom_%s%d"%(c,i),s,18,32)
    # crystals
    for k in range(4):
        for i in range(3):
            s=T_(52,48,26,44);g=np.random.default_rng(i+k*7)
            for j in range(4+i*2):
                a=g.normal(0,.42);L=g.uniform(5,17-6*abs(a));w=g.uniform(1.1,2.3);x=g.uniform(-4,4);d=np.array([np.sin(a),-np.cos(a)]);n=np.array([-d[1],d[0]]);p=np.array([x,1.5]);z=j-abs(x)
                A,B_,C,E,T=p-n*w,p+n*w,p+d*L*.82-n*w*.9,p+d*L*.82+n*w*.9,p+d*L+n*w*.2;m=n*w*.15
                s.poly([A,p+m,p+d*L*.80+m,T,C],"cr%d"%k,z,(-.35,-.25));s.poly([p+m,B_,E,T,p+d*L*.80+m],"cr%d"%k,z,(.55,.15));kk=s.p>=s.count-1;s.add[kk]+=(-.30+np.clip((s.oyy-s.y)/(L*2),0,1)*.34)[kk];kk=s.p==s.count;s.add[kk]-=.06
            put("up_crystal_%d%d"%(k,i),s,26,44)
    # stones, bones, a skull
    for i in range(3):
        s=T_(40,20,20,16);g=np.random.default_rng(i+70)
        for j in range(3+i):s.b(g.uniform(-7,7),1-g.uniform(0,.8),g.uniform(1.4,3.4),g.uniform(1.1,2.5),"tint",j)
        grain(s,.12);put("up_stones%d"%i,s,20,18,1)
    s=T_(44,28,22,22);s.l((-8,.6),(2,.2),.7,.7,"bone",0);[s.b(x,y,1.2,1.0,"bone",1) for x,y in((-8.4,0),(-8,1.4),(2.4,-.4),(2.4,1))];s.b(5,-2.6,4.0,3.7,"bone",4);s.b(5.6,.8,2.6,1.5,"bone",3)
    for x in(3.8,7.0):s.dab(x,-2.2,1.05,1.2,"1a1210")
    s.dab(5.5,-.1,.45,.7,"1a1210");[s.dab(x,1.3,.16,.7,"3a2c20") for x in(4.4,5.4,6.4)];put("up_skull0",s,22,24)
    s=T_(48,30,24,26)
    for i in range(6):x=-8+i*3;s.tube([(x,1),(x-1.4,-3-1.2*np.sin(i*.6)),(x+.6,-6.5-2*np.sin(i*.6))],[.6,.5,.3],"bone",i)
    s.l((-9.5,.8),(9.4,.6),.8,.6,"bone",7);put("up_ribs0",s,24,28)
    # hanging: stalactites, icicles, roots, vines, chain, web
    for i in range(4):
        s=Thing(40,64,20,2);g=np.random.default_rng(i+90)
        for j in range(2+i):
            x=g.uniform(-6,6)*(.4 if i<2 else 1);L=g.uniform(7,24)*(1-.05*abs(x));w=g.uniform(1.5,3.2);s.tube([(x,-1.5),(x+g.normal(0,.3),L*.35),(x+g.normal(0,.4),L*.7),(x+g.normal(0,.3),L)],[w*1.5,w*.75,w*.42,.25],"tint",j*2)
        s.OYY=0;yy=s.y/2
        for q in range(9):k=(abs(yy-3-q*3.1-np.sin(s.x*.4+q)*.6)<.4)&(s.m>=0);s.add[k]-=.12
        grain(s,.14);put("down_stone%d"%i,s,20,2,1)
        s=Thing(40,64,20,2)
        for j in range(3+i):x=-7+14*(j+.5)/(3+i);L=g.uniform(4,20);w=g.uniform(1.,1.9);s.tube([(x,-1),(x,L*.5),(x+g.normal(0,.15),L)],[w*1.3,w*.7,.15],"cr0",j)
        s.add[:]+=.12*(s.m>=0);put("down_ice%d"%i,s,20,2,0,"1c4a86")
        s=Thing(56,80,28,2)
        for j in range(4+i*2):
            x=g.uniform(-7,7);L=g.uniform(8,30);w=g.uniform(.5,1.2);s.tube([(x,-2),(x+g.normal(0,1.2),L*.33),(x+g.normal(0,1.6),L*.66),(x+g.normal(0,2),L)],[w*1.4,w,w*.6,.2],"rootd",j)
            if L>16:y=L*.5;d=g.choice([-1,1]);s.tube([(x,y),(x+d*2.4,y+3),(x+d*3.2,y+7)],[w*.6,w*.4,.15],"rootd",j+.5)
        put("down_root%d"%i,s,28,2)
        s=Thing(40,96,20,2)
        for j in range(1+i%3):
            x=(-1.2,3.4,-5)[j];L=g.uniform(16,40)*(1 if j==0 else .7);f=g.uniform(0,6);P=lambda t:(x+np.sin(f+t*5)*1.3,-2+t*L);s.tube([P(t) for t in(0,.25,.5,.75,1)],[.5,.45,.4,.35,.2],"tint",j*3)
            for q in range(int(L/2.6)):
                t=(q+.6)*2.6/L;X,Y=P(t);d=1 if q%2 else -1;R=1.7*(1.15-t*.6);s.b(X+d*R*.9,Y+.5,R,R*.62,"tint",j*3+1+q*.02,d*38)
        put("down_vine%d"%i,s,20,2,3)
    s=Thing(20,120,10,2)
    for j in range(16):y=j*3.4;s.b(0,y+1.4,1.35 if j%2 else .7,2.1,"iron",j*.1);(s.dab(0,y+1.4,.5,1.1,"08080a") if j%2 else None)
    s.OYY=0;put("down_chain0",s,10,2)
    s=Thing(20,80,10,2)
    for j in range(9):y=j*3.4;s.b(0,y+1.4,1.35 if j%2 else .7,2.1,"iron",j*.1);(s.dab(0,y+1.4,.5,1.1,"08080a") if j%2 else None)
    s.b(0,33.6,3.0,3.0,"iron",3,cut=lambda u,v:u*u+v*v>.32);put("down_chain1",s,10,2)
    for i in range(2):  # web in a corner
        w=44;o=np.zeros((w,w,4),"u1");c=(200,204,214,255);g=np.random.default_rng(i)
        A=np.linspace(0,np.pi/2,6)+g.normal(0,.05,6);A[0],A[-1]=0,np.pi/2;R=[(.7+.3*abs(np.cos(2*a)))*w*.95 for a in A]
        def ln(p,q,k=c):
            n=int(max(abs(p[0]-q[0]),abs(p[1]-q[1])))+1
            for t in np.linspace(0,1,n+1):
                X,Y=int(p[0]+(q[0]-p[0])*t),int(p[1]+(q[1]-p[1])*t)
                if 0<=X<w and 0<=Y<w:o[Y,X]=k
        for q in range(1,6):
            for j in range(5):
                a,b=(np.cos(A[j]),np.sin(A[j])),(np.cos(A[j+1]),np.sin(A[j+1]));f=q/5.6;m=(A[j]+A[j+1])/2;M=(np.cos(m)*(R[j]+R[j+1])/2*f*.86,np.sin(m)*(R[j]+R[j+1])/2*f*.86);k=(150,154,166,255);ln((a[0]*R[j]*f,a[1]*R[j]*f),M,k);ln(M,(b[0]*R[j+1]*f,b[1]*R[j+1]*f),k)
        for a,l in zip(A,R):ln((0,0),(np.cos(a)*l,np.sin(a)*l))
        D_["web%d"%i]=(o,0,0,0)
    # torch on the wall: holder and 8 flames
    s=T_(28,40,14,14);s.tube([(0,4),(.6,9),(-.4,13)],[1.5,1.2,.9],"wood",0);s.l((-2.4,3.8),(2.4,3.8),1.0,1.0,"iron",3);s.l((-2,6.6),(2,6.6),.7,.7,"iron",3);s.b(0,11.4,1.8,1.1,"iron",3);put("torch",s,14,14)
    for f in range(8):
        s=T_(32,44,16,34);t=f*np.pi/4
        for j in range(9):
            q=j/8;s.b(np.sin(t+q*4.2)*q*1.8,1-q*9.5,2.9*(1-q)**.7+.25,3.2*(1-q)+.5,"ember",j,0);k=s.p==s.count;s.add[k]+=.42-q*.72
        k=(((s.x-16)/3.6)**2+((s.y-35)/3.4)**2<1)&(s.m>=0);s.add[k]+=.5
        for j in range(2):q=((f+j*4)%8)/8;s.b(np.sin(t*1.0+j*3)*2.2,-7-q*6,.6*(1-q)+.15,.7*(1-q)+.15,"ember",20)
        put("flame%d"%f,s,16,34,0,"a83208")
    # bats, 6 wing beats, two sizes
    for sz,q in(("a",1.),("b",.62)):
        for f in range(6):
            s=Thing(56,40,28,20);a=np.sin(f*np.pi/3);b=np.sin(f*np.pi/3-.9)
            for d in(-1,1):
                P=[(0,-.8),(d*4.2,-1.6-a*4.2),(d*8.6,-.2-b*5.8),(d*7.4,1.8-b*3.8),(d*5.6,1.0-a*2.4),(d*4.4,2.8-a*1.8),(d*2.6,1.3-a*.5),(d*1.2,2.6)];s.poly([(x*q,y*q) for x,y in P],"batw",1,(-.2*d,-.2));s.tube([(x*q,y*q) for x,y in P[:3]],[.5*q,.4*q,.2*q],"batf",2,n=3)
            s.b(0,.3*q,1.5*q,2.1*q,"batf",5);s.b(0,-1.9*q,1.35*q,1.25*q,"batf",7)
            for d in(-1,1):s.poly([(d*.3*q,-2.6*q),(d*1.3*q,-4.6*q),(d*1.35*q,-2.3*q)],"batf",6);(s.dab(d*.55,-2.0,.3,.3,"ffd040") if q==1 else None)
            put("bat_%s%d"%(sz,f),s,28,20)
    # drops
    for i,(w,h) in enumerate(((2,2),(2,3),(2,5))):
        o=np.zeros((h,w,4),"u1");o[...,3]=255;o[...,:3]=(120,190,230);o[-2:,:,:3]=(200,240,255);o[-1,0,:3]=255;D_["drop%d"%i]=(o,-1,0,0)
    for i in range(4):
        o=np.zeros((10,20,4),"u1");
        for d in(-1,1):
            for k in range(2):x=10+d*(2+i*(2-k)*1.0);y=9-(i*(3-i)*2.2+k*2)*.8;X,Y=int(x),int(np.clip(y,0,9));o[Y,X]=(170,224,248,255);o[Y,min(19,X+1)]=(110,180,226,255)
        if i<3:o[9,10-i*2-1:10+i*2+2]=(150,206,236,255)
        D_["splash%d"%i]=(o,-10,-9,0)
    # spider on its thread; drawn with a line by the game
    for f in range(2):
        s=Thing(24,24,12,10)
        for d in(-1,1):
            for j in range(4):b=(-.9+j*.55);x=d*(3.4+(j in(1,2))*.8);y=b*3.2+(f*(-1)**j)*.4;s.tube([(0,0),(x*.6,y-1.4),(x,y+.4)],[.35,.3,.18],"batf",0,n=3)
        s.b(0,1.4,1.7,1.9,"batf",3);s.b(0,-.9,1.1,1.0,"batf",4);s.dab(0,1.6,.5,.9,"d83a2a");put("spider%d"%f,s,12,10)
    # beetle of the ground
    for f in range(4):
        s=Thing(24,16,12,12)
        for j in range(3):x=-1.6+j*1.6;s.l((x,0),(x+np.sin(f*np.pi/2+j*2)*1.1,1.4),.3,.2,"batf",0)
        s.b(0,-.6,2.5,1.7,"beet",2,cut=lambda u,v:v<.4);s.b(-2.5,-.2,1.0,.9,"batf",3);s.dab(.2,-1.1,.12,1.1,"0c1420");put("beetle%d"%f,s,12,12)
    return D_
r_("batw","1a0e18 3c2234 6a4058 9a6a80");r_("batf","0e080c 2e1c24 5a3c46 8e6a70 c49c98");r_("beet","08202a 145a6a 2ca8a4 9af0d0 f4ffee")
if __name__=="__main__":
    os.chdir(D);import looks;L=decor();S=Image.new("RGB",(1900,1500),(52,54,78));x=y=4;hh=0;d=ImageDraw.Draw(S)
    for n,(a,ox,oy,t) in L.items():
        if a.ndim==2:T=looks.LOOK[0]["rock_r" if t==1 else "moss_r"][0];T=T[np.arange(13)*len(T)//13];q=np.zeros(a.shape+(4,),"u1");q[...,:3]=T[np.clip(a.astype(int)-1,0,12)];q[...,3]=(a>0)*255;a=q
        im=Image.fromarray(a).resize((a.shape[1]*3,a.shape[0]*3),0)
        if x+im.width+8>1900:x=4;y+=hh+14;hh=0
        S.paste(im,(x,y+10),im);d.text((x,y),n.replace("down_","v").replace("up_","^"),fill=(255,255,0));x+=max(im.width,44)+8;hh=max(hh,im.height)
    S.crop((0,0,1900,min(1500,y+hh+20))).save("out/decor.png")
