import sys
from scene import *
from geo import *
from w3 import view
SK=lambda n:n[0]<0x56a00 or n[0]>0x5f000
def build(m,skip=SK):
    d=DL(m);d.seg[6]=0;d.seg[14 if 0 else 0]=0;V=[];UV=[];C=[];TI=[];names=[];F=sorted((v,k-1) for k,v in files(m).items())
    # game's fixed set-up list (segment 1)
    def fid(a):
        r=None
        for v,k in F:
            if v<=a:r=k
        return r
    import bisect
    info=[]
    for n in nodes(m):
        a,v,(nv,_),dl,M,st,fl=n
        if skip(n) or not 0x100000<=dl<0x400000:continue
        d.MV=[M];d.out=[];d.v=[None]*64
        nv=min(nv&127,32)
        for j in range(nv):
            x,y,z,f,u,w=struct.unpack(">6h",m[v+16*j:v+16*j+12]);q=np.array([x,y,z,1.])@M;d.v[j]=(q[0],q[1],q[2],0,u/32.,w/32.,*m[v+16*j+12:v+16*j+16],(x,y,z))
        d.prim=(0,0,0,208);d.on=1;d.texs=(1,1,1,1)
        try:
            if n[2][0]==24 and 0x59000<a<0x5a300:   # ropes: six sections per side share one list
                v0=struct.unpack(">I",m[a+12:a+16])[0]&0x7fffff
                for sg in range(6):
                    for j in range(24):
                        x,y,z,f,u,w=struct.unpack(">6h",m[v0+0xc0*sg+16*j:v0+0xc0*sg+16*j+12]);q=np.array([x,y,z,1.])@M;d.v[j]=(q[0],q[1],q[2],0,0,0,*m[v0+0xc0*sg+16*j+12:v0+0xc0*sg+16*j+16],(x,y,z))
                    d.run(dl)
            else:d.run(dl)
        except Exception as e:info.append((a,"ERR",repr(e)));continue
        lit=[]
        for t in d.out:
            tx,vv,uv,c,_,geo=t[:6]
            V.append(vv);T=next((x for x in d.cache.values() if x[0]==tx),None);h,w=T[1].shape[:2] if T else (1,1);UV.append([(p[0]*w,p[1]*h) for p in uv])
            cm=t[8];one=cm>>47&31 if 0 else (cm>>32)>>15&31;dd=(cm&0xffffffff)>>15&7
            C.append([(1,1,1) if dd==1 else (q[3]/255,)*3 if one==11 and (cm>>52&15)==1 else tuple(z/255*(q[3]/255 if one==11 else 1) for z in q[:3]) for q in c]);tx=tx if dd==1 or cm>>52&15==1 else -1;TI.append(tx);names.append(fid(v))
        info.append((a,fid(v),len(d.out),nv,M[3,:3].round(0).tolist()))
    tex=[(x[1],x[2],x[3],fid(x[4]) if x[4] else None) for x in d.cache.values()]
    return Geo(V,UV,C,TI,tex,names),info
if __name__=="__main__":
    S=Image.new("RGB",(3*480,2*360),(40,50,80))
    for k in range(6):
        m=open("emu/o_ar%d/d2.bin"%k,"rb").read();g,i=build(m)
        print(k,len(g.V),len(g.tex),[x for x in i if x[1]=="ERR"][:3],g.V.min((0,1)),g.V.max((0,1)),len(set(g.G)))
        im=Image.fromarray(g.draw(480,360,.45,240,200,view(0,30),persp=1100));S.paste(im,(480*(k%3),360*(k//3)),im)
    S.save("ar.png")
