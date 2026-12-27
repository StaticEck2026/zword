"""The village on its ledge: domes of clay, lit windows, roots, the round-stone tower and the hollow spire. 576 x 704 dots."""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+"/.."]
from things import *;from stone import scatter,stones,shine,nd
W0,H0=576,704
r_("clay","2a1808 6a421a a87632 d9ac5e f4d998 fff4cc",11);r_("clay2","241608 5c3c1a 966a34 c99c5a ecca8e fdeec6",11);r_("spire","2c1c0c 6e4a22 ae8444 dcb876 f6e0ac fff8dc",13);r_("rootw","1c1006 4a2c10 80541f b88640 e6be78");r_("towr","1a1409 4a3a1c 82693a b89c62 e8d49c",9);r_("glow","ff9a2a ffc04a ffe080 fff4c0 ffffff",6);r_("dk","120a06 2a180c 46301c")
class V(Thing):
    def __init__(s):super().__init__(W0,H0);s.lit=[]
    def region(s,k,nx,ny,m,z,add=0):
        nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1));s.count+=1;return s.lay(k&(s.y<H0),np.full((s.h,s.w),float(z)),nx,ny,nz,m,s.count,add)
    def stucco(s,k,seed,a=.10):
        yy,xx=np.mgrid[0:s.h,0:s.w];n=FN[(yy*2+seed*31)&255,(xx*2+seed*57)&255]*a+FN[(yy//2+seed*13)&255,(xx//2+seed*7)&255]*a*.8+(SN[(yy+seed)&255,(xx+seed*3)&255]-.5)*.07;s.add[k]+=n[k]
    def house(s,cx,top,bot,w,z,m="clay",seed=0):
        cx,top,bot,w=[v*2 for v in(cx,top,bot,w)];x,y=s.x,s.y;hh=w*1.08;u=(x-cx)/w;c=(top+hh-y)/hh;k=(abs(u)<1)&(y<bot)&((c<0)|(u*u+np.clip(c,0,2)**2<1))
        # a shadow behind it sets it off
        sh=(abs((x-cx)/(w+5))<1)&(y<bot)&((((x-cx)/(w+5))**2+np.clip((top+hh-y)/(hh+5),0,2)**2<1)|(y>top+hh))&(s.m>=0)&(s.z<z);s.add[sh]-=.26
        k=s.region(k,u*.86,np.where(c>0,-c*.80,0),m,z,-.10);s.stucco(k,seed,.09);d=(bot-y)/20;s.add[k]-=np.clip(.16-d*.16,0,.16)[k]
        r=np.random.default_rng(seed)     # a few courses of clay
        for q in range(3):
            yy=top+hh*.8+r.uniform(0,1)*(bot-top-hh*.7);b=k&(abs(y-yy-np.sin(x*.12+q)*1.2)<.8);s.add[b]-=.13
    def hole(s,cx,cy,w,h,lit,z):
        "arched opening, middle x, foot y, size in dots of the game"
        cx,cy,w,h=cx*2,cy*2,w,h*2;x,y=s.x,s.y;top=cy-h
        def arch(g):u=(x-cx)/(w+g);c=(top+w-y)/(w+g);return (abs(u)<1)&(y<cy+(1 if g else 0))&((c<0)|(u*u+np.clip(c,0,9)**2<1))
        k=s.region(arch(2.4),(x-cx)*-.02,np.full_like(x,.0),"dk",z);s.add[k]+=.35
        k=s.region(arch(0),np.zeros_like(x),np.zeros_like(x),"glow" if lit else "dk",z+1)
        if lit:s.add[k]+=(-.52+.62*np.clip((y-top)/h,0,1)-abs(x-cx)/w*.25)[k];s.lit.append((cx,cy-h/2,w*h/60))
        else:s.add[k]-=.25;s.add[k&(x>cx+w-2)]+=.35
def village():
    s=V();x,y=s.x,s.y;r=np.random.default_rng(1)
    # the spire
    L=np.interp(y/2,[0,32,60,88,110,150,200,224,260,320,352],[199,196,187,179,176,180,192,198,197,196,193]);R=np.interp(y/2,[0,32,60,85,120,150,200,240,260,300,320,352],[233,236,245,252,258,261,261,263,268,273,279,284])
    yy=(np.mgrid[0:H0,0:W0][0]);w1=nd.gaussian_filter(np.array([FN[int(v*1.2)&255,17] for v in range(H0)])*4.5+np.array([FN[int(v*.3)&255,90] for v in range(H0)])*8,1.6);L=L*2+w1[:,None];R=R*2+np.roll(w1,40)[:,None]
    u=(x-(L+R)/2)/((R-L)/2);k=s.region((abs(u)<1)&(y>56)&(y<646),np.clip(u,-1,1)*.88,-.05+0*x,"spire",0,-.24);s.stucco(k,3,.15)
    f=np.sin(np.arcsin(np.clip(u,-1,1))*9+np.sin(y*.02)*1.4+FN[(yy//3)&255,(np.mgrid[0:H0,0:W0][1]//3)&255]*1.6);s.add[k]+=(np.where(f>.4,.07,0)-np.where(f<-.62,.15,0))[k]
    for q in range(11):  # terraces worn into it
        Y=90+q*52+r.uniform(-8,8);b=k&(abs(y-Y-np.sin(x*.05+q)*5-u*u*9)<1.6);s.add[b]-=.16;s.add[np.roll(b,3,0)&k]+=.12
    for i,(a,b) in enumerate(((212,64),(220,88),(196,96),(236,112),(228,144),(236,176),(236,240),(212,196),(246,276),(214,286))):s.hole(a,b,5,8,i in(0,3,5,6,9),3)
    # the tower of round stones
    tw=(x>258)&(x<382)&(y>430)&(y<646);k=s.region(tw,(x-320)/62*.55,0*x,"dk",4)
    P=scatter(256,[(9.5,.7),(7,.6),(5,.5),(3.4,.2)],r,flat=1.2,gap=.53);S=stones(256,P,r,flat=1.2,corners=(5,9),edgy=.5);v=shine(*S[:4],S[6],r,.08);Y,X=np.nonzero(tw&(s.z<=4.01));T=np.zeros((H0,W0));I=np.zeros((H0,W0),bool);T[Y,X]=v[Y%256,X%256];I[Y,X]=S[3][Y%256,X%256]>=0
    rim=np.clip((62-abs(x-320))/26,0,1);k=s.region(I,0*x,0*x,"towr",5);s.add[k]+=(T*1.05-.92-(1-rim)*.34*np.where(x>320,1.2,.6))[k];s.p[k]=s.count
    s.hole(150,256,10,16,True,9);s.hole(166,322,11,25,True,9)
    # the ledge with its roots
    ed=np.array([FN[(v*2)&255,40] for v in range(W0)]);k=s.region((x>30+ed[None]*3)&(x<450)&(y>382+ed[None]*3)&(y<424+np.roll(ed,30)[None]*7-np.clip((60-x)*.5,0,30)),0*x,-.35+0*x,"rootw",20);s.stucco(k,8,.16);s.add[k]+=np.clip(.20-(y-384)*.012,-.3,.2)[k]
    for i in range(150):
        a=r.uniform(17,224);b=r.uniform(195,207);l=r.uniform(6,20)*(1.15 if a<128 else .55);q=r.uniform(.8,2.0);g=r.normal(0,1.6);s.tube([(a,b),(a+g*.6,b+l*.5),(a+g,b+l)],[q,q*.65,.25],"rootw",21+r.uniform(0,6),n=4)
    for i in range(26):  # stones on the rim
        a=16+i*8.4+r.uniform(-2,2);s.b(a,193+r.uniform(-.5,1),r.uniform(3.4,5.4),r.uniform(2.2,3.4),"towr",26)
    # the houses, far to near
    H=[("A",128,98,150,13.5),("B",178,97,150,14.5),("C",96,114,160,13.5),("D",161,114,165,14.5),("E",112,129,192,14.5),("F",145,137,192,14),("G",194,129,192,14),("H",60,153,192,10),("I",80,146,192,14),("J",160,146,192,14.5),("K",48,162,192,14),("L",128,161,192,14.5),("M",208,161,192,14.5),("N",96,177,192,14),("O",192,177,192,14)]
    Wn=dict(A=((124,111,5,8,0),(134,129,9,16,1)),B=((172,112,5,8,1),),C=((100,128,5,8,1),(90,145,9,15,0)),D=((156,128,5,8,1),(165,136,5,8,1)),E=((116,144,5,8,0),(108,168,5,8,1)),F=((140,152,5,8,1),),G=((196,144,5,8,0),(186,160,9,15,1),(197,160,5,8,1)),I=((76,161,5,8,1),(84,176,5,8,1),(74,192,9,15,1)),J=((156,168,5,8,1),(166,192,9,15,1)),K=((44,176,5,8,0),(54,192,9,15,1)),L=((122,192,9,15,1),(134,178,5,8,0)),M=((212,176,5,8,1),(203,192,8,13,0)))
    for i,(n,cx,t,b,w) in enumerate(H):
        z=30+i*8;s.house(cx,t,b,w,z,"clay" if i%3 else "clay2",i+4)
        for h in Wn.get(n,()):s.hole(*h,z+2)
        s.tube([(cx-1,t+1.2),(cx,t-1.8)],[1.6,1.0],"clay",z+1)
    grow=[(a,192) for a in np.arange(20,222,2.1)]
    for a,b in grow:
        a+=r.uniform(-.8,.8);l=r.uniform(1.2,4.4);s.l((a,b+1),(a+r.normal(0,1),b-l),.42,.2,"liz",190)
    im=s.finish();o=im[...,:3].astype(float)
    # warm light round the windows
    G=np.zeros((H0,W0))
    for cx,cy,a in s.lit:G+=np.exp(-((x-cx)**2+(y-cy)**2)/(2*(15+a*2)**2))*.55
    G=np.clip(G,0,.9);k=(im[...,3]>0)&~np.isin(s.m,[s.mats.index("glow")]);q=np.floor(G*8+(np.tile(B4,(H0//4+1,W0//4+1))[:H0,:W0]-.5)*.9)/8;o[k]=np.clip(o[k]*(1+np.clip(q[k],0,1)[:,None]*np.array([.42,.22,.02])),0,255);im[...,:3]=o.astype("u1");return im,s.lit
if __name__=="__main__":
    im,l=village();b=np.zeros((H0,W0,3),"u1");b[:]=(40,26,20);k=im[...,3]>0;b[k]=im[...,:3][k];Image.fromarray(b).resize((W0*2,H0*2),0).save(D+"/out/village.png");print(len(l),len(np.unique(im[k][:,:3],axis=0)))
