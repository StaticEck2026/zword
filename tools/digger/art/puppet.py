"""Figures from parts: every part gives height and direction of its surface, light makes the colours, thin dark lines where parts end."""
import numpy as np
from stone import hexs
L0=np.array([-.48,-.68,.60]);L0/=np.linalg.norm(L0)
RAMP={
 "helmet":hexs("5a2c06 8a4c08 b8720a db980f f2b81c fbd23c ffe978 fffbd0"),
 "brim":hexs("4a2206 7a3f08 a86209 cf870c eaa818 f8c636 ffe482"),
 "skin":hexs("7a3a2c a85a44 cf8464 e9a681 f6c09c fdd5b6 ffe8d3"),
 "shirt":hexs("55300d 86561a b5802a d8a83f efca5e f9e08c fff2c2"),
 "shorts":hexs("3a2413 5b3b1f 7d562f 9f7543 bd955c d6b47c ebd2a2"),
 "boot":hexs("3a1c0a 5f3210 8a4e18 b57228 d6983c ecbb60 f9dc97"),
 "sole":hexs("1c1210 33221b 4b352a 6a4d3c"),
 "belt":hexs("23130b 3d2414 5a3820 7a5030"),
 "steel":hexs("23262c 3a4049 545c67 727c88 93a0ab bccad3 f2f8fb"),
 "wood":hexs("3a1d0b 5c3314 80501f a5702f c69349 e2b670"),
 "lens":hexs("d9a830 f4d25a fff0a0 fffbe0 ffffff"),
 "metal":hexs("2b2119 4d3c2b 74603f 9d8658 c7b07c ece0b4"),
}
def rot(yaw,pitch=0,roll=0):
    "turns things of the head into the picture: x right, y down, z to us"
    a,b,c=np.radians([yaw,pitch,roll]);Y=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);P=np.array([[1,0,0],[0,np.cos(b),np.sin(b)],[0,-np.sin(b),np.cos(b)]]);R=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);return R@Y@P
class Figure:
    def __init__(s,w,h):
        s.w,s.h=w,h;s.z=np.full((h,w),-1e9);s.n=np.zeros((h,w,3));s.m=np.full((h,w),-1);s.p=np.zeros((h,w),int);s.add=np.zeros((h,w));s.mats=[];s.count=0;s.y,s.x=np.mgrid[0:h,0:w].astype(float);s.x+=.5;s.y+=.5
        s.flatc=np.zeros((h,w,3),"u1");s.flat=np.zeros((h,w),bool)
    def mat(s,n):
        if n not in s.mats:s.mats.append(n)
        return s.mats.index(n)
    def lay(s,k,z,nx,ny,nz,mat,part=None,add=0):
        k=k&(z>s.z);
        if part is None:s.count+=1;part=s.count
        s.z[k]=z[k];s.n[k]=np.stack([nx,ny,nz],-1)[k];s.m[k]=s.mat(mat);s.p[k]=part;s.add[k]=add if np.isscalar(add) else add[k];s.flat[k]=False;return k
    def ball(s,x,y,z,rx,ry=None,mat="skin",a=0,cut=None,part=None,rz=None):
        ry=ry or rx;rz=rz or min(rx,ry);c,q=np.cos(np.radians(a)),np.sin(np.radians(a));u=(s.x-x)*c+(s.y-y)*q;v=-(s.x-x)*q+(s.y-y)*c;d=(u/rx)**2+(v/ry)**2;k=d<1;h=np.sqrt(np.clip(1-d,0,1));nu,nv,nz=u/rx,v/ry,h
        if cut is not None:k=k&cut(u,v)
        return s.lay(k,z+h*rz,nu*c-nv*q,nu*q+nv*c,nz,mat,part)
    def limb(s,p,q,r1,r2,mat,z1=0,z2=None,part=None,cut=None,add=0):
        z2=z1 if z2 is None else z2;(x1,y1),(x2,y2)=p,q;dx,dy=x2-x1,y2-y1;l=dx*dx+dy*dy+1e-6;t=np.clip(((s.x-x1)*dx+(s.y-y1)*dy)/l,0,1);r=r1+(r2-r1)*t;ex,ey=s.x-(x1+dx*t),s.y-(y1+dy*t);d=np.hypot(ex,ey);k=d<r;h=np.sqrt(np.clip(1-(d/r)**2,0,1))
        if cut is not None:k=k&cut(t,ex,ey)
        return s.lay(k,z1+(z2-z1)*t+h*r,ex/r,ey/r,h,mat,part,add)
    def path(s,P,r,mat,z=0,**k):
        s.count+=1
        for i in range(len(P)-1):s.limb(P[i],P[i+1],r[i],r[i+1],mat,z,part=s.count,**k)
    def head(s,x,y,z=6,yaw=46,pitch=0,roll=0,face="smile",R=16.,lamp=True,inside=None):
        "helmet, face and lamp; x, y: the middle"
        M=rot(yaw,pitch,roll);s.count+=1;part=s.count;tilt=np.radians(50);N=np.array([0,-np.cos(tilt),-np.sin(tilt)]);hh=-.47
        def shell(r,cond,mat,pt=None,add=0):
            u,v=(s.x-x)/r,(s.y-y)/r;d=u*u+v*v;k=d<1;w=np.sqrt(np.clip(1-d,0,1));p=np.stack([u,v,w],-1)@M    # place on the head: right, down, forward
            k=k&cond(p);s.lay(k,z+w*r,u,v,w,mat,pt or part,add);return p,k
        # face
        p,k=u,v=(s.x-x)/(R*.95),(s.y-y)/(R*.95);w=np.sqrt(np.clip(1-u*u-v*v,0,1));under=(np.stack([u,v,w],-1)@M)@N-hh
        if inside is not None:shell(R*1.0,lambda p:p@N<hh+.12,"belt",None,-.35)
        fr=R*.95 if inside is None else R*inside;z0=z;z=z+(0 if inside is None else R*(1.0-inside)+1)
        p,k=shell(fr,lambda p:p@N<hh+.12,"skin",add=np.clip((s.y-y)/R,0,1)*.20+.03-np.clip(under+.10,0,.10)*1.6)
        s.eyes(x,y,z,fr,M,face,k);z=z0
        if face!="none":
            q=M@np.array([0,.20,.98])*R*.95
            if inside is None:s.ball(x+q[0],y+q[1],z+q[2]-2.2,2.6*R/16,2.3*R/16,"skin",part=part+900)
        # dome with a ridge and rivets, then the brim: two rings
        ridge=lambda p:np.where((abs(p[...,0])<.12)&(p@N>-.2),.12,0)-np.where((abs(p[...,0]+.155)<.04)&(p@N>-.2),.06,0)-np.where((abs(p[...,0]-.155)<.04)&(p@N>-.2),.16,0)-.07
        u,v=(s.x-x)/(R*1.02),(s.y-y)/(R*1.02);w=np.sqrt(np.clip(1-u*u-v*v,0,1));p=np.stack([u,v,w],-1)@M;shell(R*1.02,lambda p:p@N>=hh+.29,"helmet",part+1,ridge(p))
        shell(R*1.13,lambda p:(p@N>=hh-.04)&(p@N<hh+.10),"brim",part+2,.10);shell(R*1.07,lambda p:(p@N>=hh+.125)&(p@N<hh+.27),"brim",part+3)
        if lamp:
            g_=R/16;d=np.array([0,-.80,.60]);q=M@d*R*1.02;f=M@np.array([0,-.10,.995]);zz=z+q[2];c=(x+q[0],y+q[1]);up=(M@d)[:2]
            s.limb((c[0]-up[0]*2*g_,c[1]-up[1]*2*g_),(c[0]+up[0]*2.4*g_,c[1]+up[1]*2.4*g_),4.2*g_,3.4*g_,"brim",zz-2,zz)
            b=(c[0]+up[0]*3.2*g_,c[1]+up[1]*3.2*g_);g=(b[0]+f[0]*3.4*g_,b[1]+f[1]*3.4*g_);s.limb((b[0]-f[0]*1.4*g_,b[1]-f[1]*1.4*g_),g,3.3*g_,4.1*g_,"metal",zz+.5,zz+.5+f[2]*3.4*g_)
            a=np.degrees(np.arctan2(f[1],f[0])) if np.hypot(f[0],f[1])>.05 else 0
            if f[2]>-.40:
                rx=max(1.5,3.9*(.18+.82*abs(f[2])));s.count+=1;t=s.count
                s.ball(g[0]+f[0]*1.6*g_,g[1]+f[1]*1.6*g_,zz+(3+f[2]*4)*max(1,g_),(rx+.5)*g_,4.1*g_,"metal",a,part=t);s.ball(g[0]+f[0]*2.2*g_,g[1]+f[1]*2.2*g_,zz+(4.5+f[2]*4)*max(1,g_),max(1,rx-.5)*g_,3.1*g_,"lens",a,part=t)
        s.lamp=(x+(M@np.array([0,-.90,.44]))[0]*R*1.25,y+(M@np.array([0,-.90,.44]))[1]*R*1.25)
    def eyes(s,x,y,z,r,M,face,k):
        "what is painted on the face, by place: right, down"
        u,v=(s.x-x)/r,(s.y-y)/r;w=np.sqrt(np.clip(1-u*u-v*v,0,1));p=np.stack([u,v,w],-1)@M;az=np.degrees(np.arctan2(p[...,0],p[...,2]));el=np.degrees(np.arcsin(np.clip(p[...,1],-1,1)));k=k&(s.z<=z+w*r+.01)
        def col(m,c):m=m&k;s.flat[m]=True;s.flatc[m]=hexs(c)[0]
        dark="2a120c"
        ch=((abs(az)-46)/13)**2+((el-24)/10)**2<1;s.add[ch&k]-=.0;m=ch&k;s.flat[m]=True;s.flatc[m]=hexs("f29a7c")[0]
        if face in("smile","grit","ooh","flat"):
            for e in(-1,1):
                c=az-e*19
                col((c/8.6)**2+((el-1)/15.5)**2<1,"fffaf2")
                col(((c-1.0)/6.2)**2+((el-1)/13.5)**2<1,"1c0e10");col(((c+1.6)/2.6)**2+((el+5)/4.2)**2<1,"ffffff")
                if face=="grit":col((abs(el+15+(e*c)*-.45)<3.2)&(abs(c)<12),dark)
                else:col((abs(el+23+(c/11)**2*3)<2.3)&(abs(c)<10),"7a4322")
        if face=="shut":
            for e in(-1,1):col((abs(el-2-((az-e*19)/10)**2*-4)<2.4)&(abs(az-e*19)<10),dark)
        if face=="smile":col((abs(el-(37-(az/30)**2*11))<2.5)&(abs(az)<30),"8a2f28")
        if face=="grit":col((abs(el-37)<5.2)&(abs(az)<20),dark);col((abs(el-37)<2.8)&(abs(az)<17)&((az.astype(int)//6)%2==0),"ffffff")
        if face in("ooh","shut"):col((az/9)**2+((el-38)/7)**2<1,"6b1f1c")
        if face=="flat":col((abs(el-38)<2.2)&(abs(az)<18),"8a2f28")
    def boot(s,ankle,toe,z=0,r=3.6,flip=1):
        "ankle -> toe direction; the sole lies below (or on the side given)"
        (x,y),(tx,ty)=ankle,toe;s.count+=1;pt=s.count;d=np.array([tx-x,ty-y]);d/=np.hypot(*d)+1e-6;nn=np.array([-d[1],d[0]])*flip;c=lambda t,ex,ey:((s.x-x)*nn[0]+(s.y-y)*nn[1])<r*.80
        s.limb((x-d[0]*.6,y-d[1]*.6),(tx,ty),r*1.0,r*.98,"boot",z,part=pt,cut=c)
        so=lambda t,ex,ey:(((s.x-x)*nn[0]+(s.y-y)*nn[1])>=r*.62)&(((s.x-x)*nn[0]+(s.y-y)*nn[1])<r*1.12);s.limb((x-d[0]*.8,y-d[1]*.8),(tx+d[0]*.4,ty+d[1]*.4),r*1.22,r*1.22,"sole",z+.5,part=pt+500,cut=so)
        u=-nn;s.limb((x-d[0]*.4,y-d[1]*.4),(x-d[0]*.4+u[0]*3.0,y-d[1]*.4+u[1]*3.0),r*.86,r*.90,"boot",z,part=pt);s.limb((x-d[0]*.4+u[0]*3.4,y-d[1]*.4+u[1]*3.4),(x-d[0]*.4+u[0]*4.0,y-d[1]*.4+u[1]*4.0),r*.98,r*.98,"shirt",z+.4,part=pt+501)
    def shovel(s,grip,blade,z=0,size=1.):
        (x,y),(bx,by)=grip,blade;d=np.array([bx-x,by-y]);l=np.hypot(*d);d/=l;n=np.array([-d[1],d[0]]);s.limb(grip,(bx-d[0]*2,by-d[1]*2),1.25,1.25,"wood",z)
        s.limb((x-n[0]*2.6,y-n[1]*2.6),(x+n[0]*2.6,y+n[1]*2.6),1.3,1.3,"wood",z+.3)
        u=(s.x-bx)*d[0]+(s.y-by)*d[1];v=(s.x-bx)*n[0]+(s.y-by)*n[1];L=11.5*size;W=5.6*size;t=u/L;k=(t>-.02)&(t<1)&(abs(v)<W*np.where(t<.45,1-.10*(1-t/.45),np.clip(1-((t-.45)/.57)**1.5,0,1)))
        c=v/W;nx=n[0]*(-c*.55);ny=n[1]*(-c*.55);b=np.where(abs(c)<.16,.14,0)+np.where(abs(c)>.78,.16,0);s.lay(k,np.full_like(u,z+1.2),nx,ny,np.sqrt(np.clip(1-nx**2-ny**2,.1,1)),"steel",None,b)
    def finish(s,line="2b140a",soft=.35):
        "h x w x 4"
        B=np.tile(np.array([[.25,.75],[.99,.5]]),(s.h//2+1,s.w//2+1))[:s.h,:s.w];l=np.clip(s.n@L0,-.4,1);v=.40+.58*l+s.add;o=np.zeros((s.h,s.w,4),"u1");on=s.m>=0
        for i,n in enumerate(s.mats):
            R=RAMP[n];k=(s.m==i);q=np.clip(v*len(R)*1.0-.15+(B-.6)*soft,0,len(R)-1).astype(int);o[...,:3][k]=R[q[k]]
        k=s.flat&on;f=s.flatc.astype(float)*np.clip(.80+.30*l,.6,1.05)[...,None];o[...,:3][k]=np.clip(f[k],0,255)
        o[...,3]=on*255
        # a line inside where a part lies over another
        def pad(a,dy,dx):
            p=np.pad(a,((1,1),(1,1))+((0,0),)*(a.ndim-2),mode="edge");return p[1-dy:p.shape[0]-1-dy,1-dx:p.shape[1]-1-dx]
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            k=on&pad(on,dy,dx)&(pad(s.p,dy,dx)!=s.p)&(pad(s.z,dy,dx)>s.z+1.6)&~s.flat;o[...,:3][k]=(o[...,:3][k]*.52).astype("u1")
        # and one round it: thin, in the dark of the part it belongs to
        e=np.zeros((s.h,s.w),bool);c=np.zeros((s.h,s.w,3))
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            k=~on&pad(on,dy,dx);e|=k;m=pad(s.m,dy,dx)
            for i,n in enumerate(s.mats):q=k&(m==i);c[q]=RAMP[n][0]*(.62 if (dy,dx)!=(-1,0) else 1.0)
        o[...,:3][e]=c[e];o[...,3][e]=255;return o
