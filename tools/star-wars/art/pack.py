"""Finished levels -> data for the game."""
import struct,zlib,sys,os,pickle,glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,"out");os.makedirs(OUT,exist_ok=True)
def colours(c,a):
    v=(c[...,0].astype(np.uint32)<<16|c[...,1].astype(np.uint32)<<8|c[...,2]);u,i=np.unique(v[a],return_inverse=True)
    if len(u)>255:                                         # too many: the rarest go to their nearest neighbour
        n=np.bincount(i);o=np.argsort(-n);keep=np.sort(o[:255]);P=np.stack([u>>16&255,u>>8&255,u&255],1).astype(int);K=P[keep];m=np.array([((K-p)**2).sum(1).argmin() for p in P]);i=m[i];u=u[keep]
    ix=np.zeros(a.shape,"u1");ix[a]=i+1;return u,ix
def sheet(c,a):
    u,ix=colours(c,a);h,w=a.shape;return struct.pack("<HHB",w,h,len(u))+b"".join(bytes([x>>16&255,x>>8&255,x&255]) for x in u)+ix.tobytes()
def rgba(q):return sheet(q[...,:3],q[...,3]>0)
class Out:
    "p: the picture; origin: where the level begins in it; room: x0 x1 y0 y1 that may be seen"
    def __init__(s,p,origin=(0,0),room=None):s.p,s.origin=p,origin;s.room=room or (-origin[0],p.w-origin[0],-origin[1],p.h-origin[1]);s.far=[];s.spr=[];s.names={};s.things=[];s.solid=np.zeros((1,1),bool)
    def back(s,c,fx,fy,drift=0.,a=None):s.far.append((c,np.ones(c.shape[:2],bool) if a is None else a,fx,fy,drift))
    def sprite(s,name,frames):s.names[name]=len(s.spr);s.spr.append(frames)
    def add(s,name,way,layer,x,y,*v):s.things.append((s.names[name],way,layer,x,y,*(tuple(v)+(0,0,0,0))[:4]))
    def save(s,n):
        b=sheet(s.p.c,s.p.a)+struct.pack("<6h",*s.origin,*s.room)+bytes([len(s.far)])
        for c,a,fx,fy,d in s.far:b+=struct.pack("<3f",fx,fy,d)+sheet(c,a)
        b+=bytes([len(s.spr)])
        for f in s.spr:b+=bytes([len(f)])+b"".join(rgba(q) for q in f)
        b+=struct.pack("<H",len(s.things))
        for t in s.things:b+=struct.pack("<3B6f",*t)
        g=s.solid;b+=struct.pack("<HH",g.shape[1],g.shape[0])+np.packbits(g).tobytes()
        q=zlib.compressobj(9,zlib.DEFLATED,-15);z=q.compress(b)+q.flush();open(OUT+"/l%02d.z"%n,"wb").write(z);print("level",n,s.p.w,s.p.h,len(z)//1024,"KB",len(s.things),"things",flush=True)
if __name__=="__main__":
    sys.path.insert(0,os.path.dirname(HERE));from blk import level
    own={int(os.path.basename(f)[1:3]):open(f,"rb").read() for f in glob.glob(OUT+"/l*.z")};N=max(list(own)+[61])+1;at=2+8*N;tab=b"";body=b"";seen={}
    key={}
    for l in range(1,40):
        try:L=level(l);key[l]=(bytes(L["map"]),L["w"],L["blocks"])
        except Exception:pass
    for n in range(N):
        k=n
        if n not in own:k=next((o for o in own if o in key and n in key and key[o]==key[n]),None)
        if k is None:tab+=struct.pack("<II",0,0);continue
        if k not in seen:seen[k]=(at+len(body),len(own[k]));body+=own[k]
        tab+=struct.pack("<II",*seen[k])
    open(HERE+"/../rs/game/data/art.dat","wb").write(struct.pack("<H",N)+tab+body);print("art.dat",(at+len(body))//1024,"KB; levels",[n for n in range(N) if tab[n*8:n*8+8]!=bytes(8)])
