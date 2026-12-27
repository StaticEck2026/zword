"""The distance: great halls behind the cave, two layers, joined at all edges."""
from stone import *;from PIL import Image
W,H=1024,1024
def tn(h,w,s,r,o=3,sx=1.):
    v=np.zeros((h,w));a=1;t=0
    for k in range(o):
        gy=max(2,int(round(h/s*2**k)));gx=max(2,int(round(w/s/sx*2**k)));q=r.random((gy,gx))
        def ax(n,g):y=np.arange(n)*g/n;i=y.astype(int);f=y-i;return i,(i+1)%g,f*f*(3-2*f)
        i,j,f=ax(h,gy);k2,l,e=ax(w,gx);c=q[i][:,k2]*(1-e)+q[i][:,l]*e;d=q[j][:,k2]*(1-e)+q[j][:,l]*e;v+=a*((c*(1-f)[:,None]+d*f[:,None])*2-1);t+=a;a*=.5
    return v/t*1.6
def layer(seed,storeys=2,cones=26,big=1.,open_=.5,pillars=3):
    "solid parts of a layer and their relief"
    r=np.random.default_rng(seed);x=np.arange(W);m=np.zeros((H,W),bool);S=H//storeys;Y=np.arange(H)[:,None]
    prof=lambda s,a:tn(1,W,s,r,4)[0]*a
    for k in range(storeys):
        y0=k*S+S*.5;th=S*(1-open_)/2;top=y0-S*.5+th+prof(260,40)+prof(60,12);bot=y0+S*.5-th-prof(260,40)-prof(60,12)
        for _ in range(int(cones)):
            c=r.uniform(0,W);w=r.uniform(7,26)*big;l=w*r.uniform(2.2,5.5);d=np.abs((x-c+W/2)%W-W/2);q=np.clip(1-d/w,0,1);e=q**1.7*.75+q*.25
            if r.random()<.62:top=np.maximum(top,np.where(d<w,top*0+np.interp(c,x,top)-6+e*l,-1e9))
            else:l*=.7;bot=np.minimum(bot,np.where(d<w,np.interp(c,x,bot)+6-e*l,1e9))
        for _ in range(pillars):
            c=r.uniform(0,W);w=r.uniform(16,40)*big;yy=np.arange(H);t=np.abs(yy-y0)/(S*.5);ww=w*(.40+.95*t**2.2)*(1+tn(1,H,40,r)[0]*.45)+tn(1,H,14,r)[0]*2.5;d=np.abs((x[None]-c-tn(1,H,150,r)[0][:,None]*26+W/2)%W-W/2);m|=(d<ww[:,None])&(np.abs(Y-y0)<S*.5)
        yy=(Y-(k*S))%H;m|=((Y>=k*S)&(Y<(k+1)*S))&((Y<top[None])|(Y>bot[None]))
    return m,r
def relief(m,r,bump=1.,round_=26):
    M=np.tile(m,(3,3))[H//2:H*2+H//2,W//2:W*2+W//2];d=nd.distance_transform_edt(M)[H//2:H+H//2,W//2:W+W//2]
    h=np.sqrt(np.clip(1-(1-np.clip(d/round_,0,1))**2,0,1))*round_*.8+tn(H,W,46,r)*6*bump+tn(H,W,15,r)*2.4*bump+tn(H,W,6,r,2)*.45*bump
    h+=abs(tn(H,W,26,r,3,.45))*-5*bump      # clefts running down
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);n=np.sqrt(1+(gx*gx+gy*gy)*.30);l=(gx*.42+gy*.62+1.0)/n/1.3
    return np.clip(.10+.62*l,0,1),d
def paint(seed,ramp,haze,light=(.55,.4),storeys=2,**k):
    """front layer has holes, colours index 1.. ; haze: how much of the distance lies on it"""
    m,r=layer(seed,storeys,**k);v,d=relief(m,r);return m,v,d,r
def halls(seed,R,storeys=2,near=dict(cones=30,big=1.0,open_=.62,pillars=3),deep=dict(cones=40,big=.62,open_=.70,pillars=4)):
    """R: ramp far (dark..haze), ramp near. gives (deep picture, near picture with holes)"""
    m,r=layer(seed,storeys+1,**deep);v,d=relief(m,r,.7,16);Rf,Rn,G=R
    # the haze glows in the openings
    g=nd.gaussian_filter((~m).astype(float),60,mode="wrap");g=(g-g.min())/(np.ptp(g)+1e-9);b=.18+.62*g+tn(H,W,150,r)*.10
    # in the haze itself: two more rows of columns and stalactites, paler and paler
    for q,(big,li) in enumerate(((.34,.16),(.46,.27))):
        m0,r0=layer(seed+90+q,storeys+1,cones=150,big=big*.8,open_=.66-.08*q,pillars=14);v0,_=relief(m0,r0,.45,10);b=np.where(m0,b*(1-li)-.05+(v0-.5)*.30*(.5+g),b)
    x,y=np.meshgrid(np.arange(W),np.arange(H));ray=np.clip(np.sin((x*2+y)*2*np.pi/W*3+tn(H,W,200,r)*1.2)-.55,0,1);b=b+ray*.16*g
    deepi=tone(np.where(m,.02+.34*v*(.5+.7*g),np.clip(np.nan_to_num(b),0,1)*.98),len(G),.8)
    m2,r2=layer(seed+50,storeys,**near);v2,d2=relief(m2,r2,1.,28);g2=nd.gaussian_filter((~m2).astype(float),40,mode="wrap")
    v2=v2*(.30+.75*np.clip(g2*1.7,0,1));near_=np.where(m2,tone(v2*.95,len(Rn),.6)+1,0)
    return deepi,near_
HOW={7:dict(near=dict(cones=6,big=.8,open_=.62,pillars=0),deep=dict(cones=8,big=.5,open_=.70,pillars=0)),4:dict(near=dict(cones=30,big=1.2,open_=.70,pillars=4),storeys=1),8:dict(near=dict(cones=60,big=1.2,open_=.60,pillars=0))}
def g_(s,n=11):
    q=hexs(s).astype(float);t=np.linspace(0,1,n)*(len(q)-1);i=np.minimum(t.astype(int),len(q)-2);f=(t-i)[:,None];return " ".join("%02x%02x%02x"%tuple(np.round(v).astype(int)) for v in q[i]*(1-f)+q[i+1]*f)
FAR={0:("04100f 061615 091d1b 0c2523 0f2d2a 133632 183f3a 1e4943 25544c 2d6056 376d61","030806 050c09 08120e 0b1914 0f211a 142a21 1a3429 213f32 294b3b 335846"),
1:(g_("050d1a 0c2036 1a3a58 335d7c 5b86a0"),g_("02080b 071a1e 113236 255655",10)),
2:(g_("120604 2a0f08 4c200e 7c3b17 b36a2c"),g_("080302 180906 32160c 5b2e18",10)),
3:(g_("120c06 2a1c0c 4f3714 86602a c49a4c"),g_("080604 171006 2f220f 584322",10)),
4:(g_("05070b 0d131c 1c2734 344657 587084"),g_("030406 0a0d12 171c25 2e3742",10)),
5:(g_("020818 071b3c 113a6c 2a6ca2 5fa6cc"),g_("010511 05132c 0c2a50 1d4f80",10)),
6:(g_("0a0714 1c1430 3a2850 6a4870 a87888"),g_("05040a 120d1c 261c34 463654",10)),
7:(g_("0c0a0a 211b18 40352c 6e5c48 a88c66"),g_("060505 14110f 2a2520 4c443a",10)),
8:(g_("120416 2c0a34 561858 8e3480 cc6cae"),g_("080209 1c0720 3a1038 64205c",10))}
if __name__=="__main__":
    import sys
    G,N_=[hexs(s) for s in FAR[0]];a,b=halls(11,(None,N_,G));im=G[a];n=b>0;im[n]=N_[b[n]-1];Image.fromarray(im).save("out/a.png");Image.fromarray(G[a]).save("out/b.png")
