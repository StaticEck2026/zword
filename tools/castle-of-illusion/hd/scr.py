"""The console's screens, caught by the bench (ht ... cap:FILE:EVERY)."""
import numpy as np,os
H=os.path.dirname(os.path.abspath(__file__));N=16384+32+11+8192
def load(n):
    b=open(H+"/cap/"+n,"rb").read();return [dict(v=b[i:i+16384],c=b[i+16384:i+16416],r=b[i+16416:i+16427],m=b[i+16427:i+N],n="%s:%d"%(n,i//N)) for i in range(0,len(b)//N*N,N)]
def tiles(e):
    v=np.frombuffer(e["v"],"u1");r=e["r"];T=v[:0x3800].reshape(-1,8,4);T=np.concatenate([T,np.zeros((512-len(T),8,4),"u1")]);d=sum(((T[:,:,k,None]>>np.arange(7,-1,-1))&1)<<k for k in range(4));n=v[0x3800:0x3f00].reshape(28,32,2);q=n[...,0]|n[...,1].astype(int)<<8
    o=np.zeros((224,256),int)
    for y in range(28):
        for x in range(32):
            t=d[q[y,x]&511];t=t[:,::-1] if q[y,x]&0x200 else t;t=t[::-1] if q[y,x]&0x400 else t;o[y*8:y*8+8,x*8:x*8+8]=t+(16 if q[y,x]&0x800 else 0)
    return np.roll(np.roll(o,-int(r[9]),0),int(r[8]),1)[:192],q
def pal(e):c=np.frombuffer(e["c"],"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
def figs(e,p):
    v=e["v"];r=e["r"];a=(r[5]&0x7e)<<7;P=pal(e)[16:]
    n=next((k for k in range(64) if v[a+k]==208),64)
    for k in range(n)[::-1]:
        y=v[a+k]+1;y=y-256 if y>240 else y;x=v[a+128+2*k]-(8 if r[0]&8 else 0);t=v[a+129+2*k]|(256 if r[6]&4 else 0);h=16 if r[1]&2 else 8;t=t&~1 if h==16 else t
        for j in range(h):
            b=v[(t*32+j*4)&0x3fff:][:4]
            for i in range(8):
                c=sum((b[q]>>(7-i)&1)<<q for q in range(4))
                if c and 0<=y+j<192 and 0<=x+i<256:p[y+j,x+i]=P[c]
    return p
def pic(e,f=True):
    p=pal(e)[tiles(e)[0]] if e["r"][1]&64 else np.zeros((192,256,3),"u1");return figs(e,p.copy()) if f else p
if __name__=="__main__":
    import sys
    from PIL import Image,ImageDraw
    Q=[];seen=set()
    for n in sys.argv[2:]:
        last=None
        for e in load(n):
            if not e["r"][1]&64 or max(e["c"])==0:continue
            nm=e["v"][0x3800:0x3e00];st=e["m"][0x60];a=np.frombuffer(nm,"u1").reshape(-1,2)[:,0]
            if last is not None and last[1]==st and (a!=last[0]).mean()<.06 :
                Q[-1]=e if sum(e["c"])>sum(Q[-1]["c"]) else Q[-1];continue
            last=(a,st);k=(st,nm)
            if k in seen:continue
            seen.add(k);Q.append(e)
    C=6;W=300;im=Image.new("RGB",(C*W,(len(Q)+C-1)//C*216+4),(60,60,60));D=ImageDraw.Draw(im)
    for i,e in enumerate(Q):im.paste(Image.fromarray(pic(e)),(i%C*W+4,i//C*216+14));D.text((i%C*W+4,i//C*216+1),"%s state %d"%(e["n"],e["m"][0x60]),fill=(255,255,0))
    im.save(sys.argv[1]);print(len(Q),im.size)
