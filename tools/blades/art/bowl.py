"""The stands as a bowl round the ice, seen by the same eye as the rink: rows run along the boards and round the corners,
stairs climb away from the ice. The lines of the rink meet in one point far above the picture; from it follows how big
a foot is across (3.45 dots), away from us (2.2) and upwards (2.65)."""
from rink import *
VX,VY=415.5,-659.
def curve(g,step=.5):
    "the edge of the ice as a closed line, clockwise from the lower left corner; with the way out of the rink on the floor"
    ice,near=g["ice"],g["near"];P=[]
    m=nd.binary_fill_holes(ice)
    # from the middle of the ice outwards in every direction
    cx,cy=415.5,150.;ang=np.linspace(0,2*np.pi,7200,endpoint=False);X=[]
    for a in ang:
        dx,dy=np.cos(a),np.sin(a)*.32;n=np.hypot(dx,dy);dx/=n;dy/=n;lo,hi=0.,450.
        t=np.arange(20,450,.5);u=np.clip((cx+dx*t).round().astype(int),0,W-1);v=np.clip((cy+dy*t).round().astype(int),0,H-1);k=m[v,u];e=t[k][-1] if k.any() else 20
        X.append((cx+dx*e,cy+dy*e))
    X=np.array(X)
    X=nd.gaussian_filter1d(X,14,axis=0,mode="wrap")
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([X,X[:1]]),axis=0).T))];n=int(d[-1]/step);s=np.arange(n)*d[-1]/n
    X=np.stack([np.interp(s,d,np.r_[X[:,i],X[0,i]]) for i in(0,1)],1)
    # on the floor, seen from above
    F=np.stack([(X[:,0]-VX)/(X[:,1]-VY)*809,X[:,1]*1.57],1);T=nd.gaussian_filter1d(np.roll(F,-1,0)-np.roll(F,1,0),24,axis=0,mode="wrap");T/=np.hypot(*T.T)[:,None]
    N_=np.stack([T[:,1],-T[:,0]],1);c=F-F.mean(0);N_*=np.sign((N_*c).sum(1))[:,None]
    return X,N_,s
def away(X,n):
    "one row farther from the ice in the picture"
    nx,ny=n[:,0],n[:,1];dx=9.7*nx;dy=6.2*ny-4.0+np.clip(ny,0,1)*4.6
    dx=dx+(VX-X[:,0])/370*1.9*np.clip(-ny,0,1)     # what is farther away lies nearer to the middle
    return np.stack([dx,dy],1)
class Bowl:
    def __init__(s,g,base=.55):
        s.X,s.n,s.s=curve(g);s.D=away(s.X,s.n);s.base=base;s.len=len(s.X)
        far=s.n[:,1]<-.5;s.near=s.n[:,1]>.35
        # stairs: along the far side, one in each corner, two at each end
        L=[]
        i=np.arange(s.len);x,y=s.X.T
        def at(m,f):
            k=i[m];return int(k[np.argmin(f[m])])
        for q in(150,214,300,531,617,681):L.append(at(far,abs(x-q)))
        for side in(-1,1):
            e=(s.n[:,0]*side>.3)&~s.near
            for q in(84,128,186):L.append(at(e,abs(y-q)))
        s.stairs=L
    def place(s,i,r):return s.X[i]+(r+s.base)*s.D[i]
    def dist(s,i):
        "along the edge to the next stairs, in dots of the picture"
        return min(min(abs(s.s[i]-s.s[k]),s.s[-1]-abs(s.s[i]-s.s[k])) for k in s.stairs)
    def paint(s,o,seat,stand):
        dn=np.array([s.dist(i) for i in range(s.len)]);step=np.zeros((H,W),"u1")
        i=np.arange(s.len)
        def go(sel,r0,r1):
            for r in(range(r1,r0-1,-1) if not sel is s.near else range(r0,r1+1)):
                for f in np.arange(1,0,-.06):
                    q=s.X+(r+f+s.base)*s.D;x=q[:,0].round().astype(int);y=q[:,1].round().astype(int);k=sel&(x>=0)&(x<W)&(y>=0)&(y<H);x,y,d=x[k],y[k],dn[k]
                    m=stand[y,x];x,y,d=x[m],y[m],d[m];st=(d<4.2)&(not sel is s.near)
                    c=np.where(f<.13,N["step"],np.where(f>.9,N["line"],N["night"]));t=(f*3)%1
                    cs=np.where(d>3.3,N["rail"] if 0 else N["line"],np.where(t<.36,N["step_l"],N["step"]))
                    cs=np.where((d>2.4)&(d<=3.3)&(t<.2),N["kick_d"],cs)
                    o[y,x]=np.where(st,cs,c);seat[y,x]=np.where(st,2,1)
        go(~s.near,0,34);go(s.near,0,5)
    def people(s,seat,seed=8):
        "x, y, hair, skin, cloth, kind | cap | shade; the farthest rows first"
        r=np.random.default_rng(seed);L=[]
        def one(i,row,kind):
            x,y=s.place(i,row+.12);sx=int(round(x))-3;sy=int(round(y))-9
            if not(-7<sx<W and -9<sy<H):return
            q=seat[max(sy,0):sy+9,max(sx,0):sx+7]
            if q.size==0 or np.isin(q,(1,5)).sum()<9 or (q==3).any() or (q==4).any():return
            if r.random()<.06:return
            home=x<416;c=(9 if home else 10) if r.random()<.42 else int(r.integers(0,9))
            shade=int(np.clip((row-1.5)*(.62 if kind!=2 else .9),0,6)) if kind!=2 else 5
            L.append((sx,sy,int(r.choice(6,p=[.3,.2,.2,.14,.08,.08])),int(r.choice(4,p=[.45,.25,.15,.15])),c,kind|(int(r.random()<.12)<<4)|(shade<<5)))
        for sel,rows,back in((~s.near,range(33,-1,-1),0),(s.near,range(0,5),1)):
            idx=np.nonzero(sel)[0]
            # in the order of the line; every row a little shifted against the next
            for row in rows:
                run=float(row%2)*4-20;last=None
                for i in idx:
                    p=s.place(i,row)
                    if last is not None:run+=min(np.hypot(*(p-last)),20)
                    last=p
                    if run<0:continue
                    ax=abs(s.n[i,0]);need=8.0 if ax<.6 else 8.6
                    if s.dist(i)<7.2 and not back:continue
                    one(i,row,2 if back else 3 if ax>.62 else 0);run-=need
        return L
