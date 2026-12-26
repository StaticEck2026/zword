"""Materials of the worlds: every function fills a shape S with something that has light, depth and age. Console colours only."""
import sys;sys.path[:0]=["../hd","../w"]
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
from scipy.spatial import cKDTree
import natural as N,pxgen as g
from natural import H,BAY,noise
G=np.random.default_rng
def by(h,w):return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def ramp(l,cols,cuts,dith=.16):
    "light l -> one of the colours, dithered at the borders"
    h,w=l.shape;q=np.digitize(l+(by(h,w)-.5)*dith,cuts);return np.stack([H(c) for c in cols])[q]
def rgba(c,S):return np.dstack([c,np.where(S,255,0).astype("u1")])
def edges(S):
    "light along the upper left rim, shade along the lower right one"
    o=lambda dy,dx:S&~np.roll(np.roll(np.pad(S,2,mode="edge"),dy,0),dx,1)[2:-2,2:-2]
    return np.where(o(1,0)|o(0,1),.28,0)-np.where((o(-1,0)|o(0,-1))&~o(1,0),.55,0)-np.where((o(-2,0)|o(0,-2))&~o(1,0),.2,0)
def depth(S,k):return distance_transform_edt(np.pad(S,((1,1),(1,1)),mode="edge"))[1:-1,1:-1]
RK={"brown":["000000","550000","555500","AA5500","FFAA55"],"blue":["000000","000055","5555AA","5555FF","AAAAFF"],"navy":["000000","000055","000055","0000AA","5555AA"],"grey":["000000","000000","555555","AAAAAA","FFFFFF"],"gold":["000000","550000","AA5500","FFAA00","FFFFAA"],"slate":["000000","000055","555555","5555AA","AAAAFF"],"teal":["000000","000055","005555","00AAAA","AAFFFF"],"moss":["000000","005500","555500","55AA00","AAFF55"],"olive":["000000","555500","AAAA55","FFFFAA","FFFFFF"],"dim":["000000","000000","000055","555555","5555AA"],"dimbrown":["000000","000000","550000","555500","AA5500"],"red":["550000","AA0000","AA5555","FF5555","FFAAAA"],"sand":["AA5500","FFAA55","FFFF55","FFFFAA","FFFFFF"],"green":["000000","005500","00AA00","55AA55","AAFFAA"],"dimgreen":["000000","000000","005500","005555","55AA55"],"stone":["000000","555555","AAAAAA","AAAAAA","FFFFFF"],"flesh":["AA0055","FF0055","FF55AA","FFAAAA","FFFFFF"],"purple":["000000","550055","5500AA","AA55FF","FFAAFF"],"lime":["000000","555500","AAAA00","AAFF55","FFFFAA"],"ochre":["000000","550000","AA5500","AAAA00","FFFF55"]}
R=lambda r:RK.get(r,r) if isinstance(r,str) else r
def rock(S,rng,r="blue",sx=15,sy=11,deep=20.,dark=.52,round=1.):
    "boulders packed together, round and lit one by one"
    h,w=S.shape;gy=np.arange(-1,h/sy+2);gx=np.arange(-1,w/sx+2);P=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2).astype(float);P[:,0]+=(P[:,1]%2)*.5;P+=rng.uniform(-.30,.30,P.shape)*[1,.8]
    Y,X=np.mgrid[:h,:w];n1=noise((h,w),rng,2.2);n2=noise((h,w),rng,2.2);p=np.stack([(X+n1*.9).ravel()/sx,(Y+n2*.7).ravel()/sy],1);d,i=cKDTree(P).query(p,k=2);u=(p-P[i[:,0]]);n=i[:,0].reshape(h,w);U=(u[:,0]*1.0+u[:,1]*1.25).reshape(h,w);j=(d[:,1]-d[:,0]).reshape(h,w)
    t=rng.uniform(-.15,.15,len(P))[n];l=.60-U*.95*round+t+n1*.05-np.clip((depth(S,1)-5)/deep,0,1)*dark;hl=((u[:,0]+.22)**2+(u[:,1]+.26)**2).reshape(h,w)
    l=l+np.where(hl<.018,.35,0);l=np.where(j<.10,l-.5,np.where(j<.2,l-.16,l))+edges(S);return rgba(ramp(l,R(r),(.10,.32,.58,.92)),S)
def courses(h,w,rng,sx,sy,off=0):
    "rows of stones of different length: number, place in the stone (0..1, 0..1), distance to the nearest joint in dots"
    n1=noise((h,w),rng,3.)*.5;n2=noise((h,w),rng,3.)*.45;Y,X=np.mgrid[:h,:w];y=np.clip(Y+n2+off,0,None);r=(y//sy).astype(int);v=(y%sy);num=np.zeros((h,w),int);u=np.zeros((h,w));ln=np.ones((h,w));c=0
    for k in range(r.max()+1):
        q=[-rng.uniform(0,sx)]
        while q[-1]<w+3:q.append(q[-1]+sx*rng.uniform(.66,1.36))
        q=np.array(q);m=r==k;x=(X+n1)[m];i=np.clip(np.searchsorted(q,x)-1,0,len(q)-2);num[m]=c+i;u[m]=x-q[i];ln[m]=(q[i+1]-q[i]);c+=len(q)
    j=np.minimum(np.minimum(u,ln-u),np.minimum(v,sy-v));return num,u/ln,v/sy,j,c
def brick(S,rng,r="stone",sx=16,sy=8,deep=26.,dark=.34,bevel=1.,moss=0.,worn=.10,tone=.17,base=.62,cuts=(.12,.34,.62,.90)):
    "old masonry: no stone like the other, chipped corners, here and there moss"
    h,w=S.shape;n,u,v,j,c=courses(h,w,rng,sx,sy);t=rng.uniform(-1,1,c)[n]*tone;f=noise((h,w),rng,1.1);big=noise((h,w),rng,(9,16));J=j+f*.35-(rng.uniform(0,1,c)[n]<worn)*.9*(abs(u-.5)>.36)
    l=base+t+f*.045+big*.07+bevel*(.17*(v<.26)+.12*(u<.12)-.17*(v>.76)-.12*(u>.88))-np.clip((depth(S,1)-4)/deep,0,1)*dark;l=np.where(J<.62,-.1+.16*(l>.6),l)+edges(S)*.9;o=rgba(ramp(l,R(r),cuts,.13),S)
    if moss:
        m=(noise((h,w),rng,(3,5))+.5*f+.8*(v<.3)-.3>1.9-moss)&(J>.2);o[m&S,:3]=ramp(l,["000000","005500","005500","55AA00","AAFF00"],cuts,.2)[m&S]
    return o
def planks(S,rng,r="brown",size=10,length=70,upright=False,deep=40.,dark=.2,nails=True,base=.60):
    "boards with grain, knots and nails"
    if upright:return np.rot90(planks(np.rot90(S,-1),rng,r,size,length,False,deep,dark,nails,base))
    h,w=S.shape;n,u,v,j,c=courses(h,w,rng,length,size);t=rng.uniform(-1,1,c)[n]*.13;grain=noise((h,w),rng,(.55,6.));f=noise((h,w),rng,1.);wave=noise((h,w),rng,(2.,14.));gr=np.sin((v*size+wave*1.3)*2.1)*.06
    l=base+t+grain*.10+gr+.20*(v<.16)-.22*(v>.84)-np.clip((depth(S,1)-4)/deep,0,1)*dark;Y,X=np.mgrid[:h,:w]
    kn=rng.uniform(0,1,c)[n]<.34;ku=rng.uniform(.2,.8,c)[n];L=np.maximum(length,1);q=((u-ku)*L/3.4)**2+((v-.5)*size/2.3)**2;l=np.where(kn&(q<1),l-.42,np.where(kn&(q<2.2),l+.12,l));l=np.where(j+f*.2<.6,-.05,l)
    if nails:
        z=(np.minimum(u,1-u)*L);m=(abs(z-3.5)<.7)&(abs(v-.5)<.7/size*1.4);l=np.where(m,-.2,l)
    return rgba(ramp(l+edges(S)*.7,R(r),(.10,.32,.60,.86),.12),S)
def ice(S,rng,r=("0055AA","55AAFF","55AAFF","AAFFFF","FFFFFF"),sx=11,sy=30,deep=60.,dark=.35):
    "tall splinters of blue ice"
    h,w=S.shape;P=np.stack(np.meshgrid(np.arange(-1,w/sx+2),np.arange(-1,h/sy+2)),-1).reshape(-1,2).astype(float);P[:,1]+=(P[:,0]%2)*.5;P+=rng.uniform(-.42,.42,P.shape);Y,X=np.mgrid[:h,:w];n1=noise((h,w),rng,2.5);p=np.stack([(X+n1*1.1+Y*.10).ravel()/sx,Y.ravel()/sy],1);d,i=cKDTree(P).query(p,k=2);u=p-P[i[:,0]];n=i[:,0].reshape(h,w);j=(d[:,1]-d[:,0]).reshape(h,w)
    l=.52-u[:,0].reshape(h,w)*.8-u[:,1].reshape(h,w)*.25+rng.uniform(-.2,.2,len(P))[n]+noise((h,w),rng,(4,.6))*.07-np.clip((depth(S,1)-4)/deep,0,1)*dark;l=np.where(j<.09,l-.33,l);l=np.where((abs(u[:,0]+.24)<.06).reshape(h,w)&(rng.uniform(0,1,len(P))[n]<.5),l+.5,l);return rgba(ramp(l+edges(S),list(r),(.08,.30,.58,.90),.22),S)
def roof(S,rng,r=("550000","AA0000","AA5555","FF5555","FFAAAA"),sx=8,sy=8,deep=60.,dark=.25):
    "rows of half-round tiles, overlapping like scales"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];n1=noise((h,w),rng,4)*.5;y=Y+n1;k=np.floor(y/sy).astype(int);x=X+n1*.7+rng.uniform(-.8,.8,k.max()-k.min()+2)[k-k.min()];c=np.floor(x/sx).astype(int);u=(x/sx)%1;v=(y/sy)%1;T=rng.uniform(-.17,.17,(k.max()-k.min()+2,c.max()-c.min()+2))[k-k.min(),c-c.min()]
    low=.80-.20*(1-(2*u-1)**2);l=.62-(u-.42)*.95-.18*(1-v)+T+noise((h,w),rng,1.)*.05-np.clip((depth(S,1)-4)/deep,0,1)*dark;l=np.where(u<.10,l-.35,l);l=np.where(v>low+.13,-.05,np.where(v>low,l+.24,l));return rgba(ramp(l+edges(S)*.6,list(r),(.10,.34,.60,.88),.14),S)
def sand(S,rng,r=("AA5500","FFAA00","FFAA55","FFFF55","FFFFAA"),deep=80.,dark=.45):
    "packed sand in layers, with shells and little stones"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];n=noise((h,w),rng,(1.6,16));n0=noise((h,w),rng,(5,40));l=.66+.13*np.sin((Y+n0*5)*.62)+n*.12+noise((h,w),rng,.8)*.07-np.clip((depth(S,1)-3)/deep,0,1)*dark
    o=ramp(l+edges(S)*.6,list(r),(.16,.36,.60,.86),.3)
    for _ in range(int(S.sum()/420)):
        y,x=int(rng.integers(0,h-3)),int(rng.integers(0,w-4));c=["AA5500","FFFFFF","AA5555","FFFFAA"][int(rng.integers(4))];k=int(rng.integers(1,4));o[y,x:x+k]=H(c);o[y+1,x:x+k]=H("AA5500")
    return rgba(o,S)
def plaster(S,rng,r=("555555","AAAAAA","AAAAAA","FFFFFF","FFFFFF"),base=.60,deep=50.,dark=.12,cracks=1.,spots=None):
    "a smooth wall: soft light, stains, a few cracks; where the plaster fell off one sees the bricks (spots)"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];l=base+noise((h,w),rng,(14,22))*.09+noise((h,w),rng,1.3)*.035-np.clip((depth(S,1)-3)/deep,0,1)*dark+.10*(noise((h,w),rng,(12,1.2))>1.7)*-1;o=ramp(l+edges(S)*.8,list(r),(.16,.36,.60,.84),.34)
    for _ in range(int(cracks*S.sum()/5200)):
        y,x=int(rng.integers(0,h)),int(rng.integers(0,w))
        for k in range(int(rng.integers(5,16))):
            y+=int(rng.integers(0,2));x+=int(rng.integers(-1,2))
            if 0<=y<h and 0<=x<w:o[y,x]=H(r[0])
    o=rgba(o,S)
    if spots:
        m=S&(noise((h,w),rng,(5,7))>2.0);b=brick(m,rng,spots,9,5);k=b[...,3]>0;o[k]=b[k];e=m&~np.roll(m,1,0);o[e,:3]=H(r[0])
    return o
def flesh(S,rng,r=("AA0055","FF0055","FF0055","FF55AA","FFAAAA"),sx=15,sy=12):return rock(S,rng,list(r),sx,sy,40.,.25,1.1)
def pipes(S,rng,r="dimgreen",size=9):
    "mossy tubes side by side"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];x=X+noise((h,w),rng,(20,3))*.5;c=np.floor(x/size).astype(int);u=(x/size)%1;k=rng.uniform(0,40,c.max()-c.min()+2)[c-c.min()];v=((Y+k)%44);l=.60-(u-.30)*1.2+noise((h,w),rng,(3,1))*.07;l=np.where(u<.09,-.1,l);l=np.where(v<1,l-.4,np.where(v<4,l+.16,np.where(v<5,l-.45,l)));return rgba(ramp(l+edges(S)*.5,R(r),(.10,.34,.60,.90),.16),S)
def puffs(S,rng,r=("AAAAFF","AAFFFF","FFFFFF","FFFFFF","FFFFFF"),sx=26,sy=15):return rock(S,rng,list(r),sx,sy,200.,.1,.9)
def dn(a,m,n=1):
    "darker, step by step, where m"
    v=a[...,:3].astype(int);a[m,:3]=np.clip(v[m]-85*n,0,255)
def cool(a,m):
    v=a[...,:3].astype(int);v[...,0]-=85;v[...,1]-=85*(v[...,2]<85);a[m,:3]=np.clip(v[m],0,255)
