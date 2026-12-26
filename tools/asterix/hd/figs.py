import pickle,zlib,numpy as np,sys
sys.path.insert(0,"../hd")
from up import *
ROM=open("ast.sms","rb").read()
def tiles(b):
    b=np.unpackbits(np.frombuffer(bytes(b),"u1").reshape(-1,8,4),axis=2).reshape(-1,8,4,8);return b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
def pal(c):c=np.frombuffer(c,"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("f4")
def figs(rec):
    "every figure of a picture: (x, y in the picture, dots); the first is in front"
    R=np.frombuffer(rec[0],"u1");T=tiles(zlib.decompress(rec[1])[:0x3800]);g=lambda a:ROM[7*0x4000+(a&0x3fff)] if a>=0x8000 else ROM[a];o=[];sg=lambda v:v-256*(v>127)
    for ix in rec[4]:
        m=R[ix&8191:(ix&8191)+32].astype(int)
        if m[1]&1:continue
        an=m[2]|m[3]<<8
        if not an:continue
        q=an+4*m[5]+2*m[8];
        if q<0x8000 or q>=0xc000:continue
        L=g(q)|g(q+1)<<8;n=g(L)
        if not n or n>40:continue
        P=[]
        for k in range(n):
            e=L+2+3*k;P.append((sg(g(e)),sg(g(e+1)),g(e+2)))
        x=m[0xd]+256*sg(m[0x13]);y=m[0xb]+192*sg(m[0x12])
        x0=min(p[1] for p in P);y0=min(p[0] for p in P);w=max(p[1] for p in P)-x0+8;h=max(p[0] for p in P)-y0+16;a=np.full((h,w),255,"u1")
        off=256 if rec[3][6]&4 else 0
        for dy,dx,t in P[::-1]:
            t=(t+off)&~1
            if t+1>=len(T):continue
            c=np.concatenate([T[t],T[t+1]]);v=a[dy-y0:dy-y0+16,dx-x0:dx-x0+8];v[c>0]=c[c>0]
        if (a!=255).any():o.append((x+x0,y+y0+1,a,ix))
    return o
if __name__=="__main__":
    from PIL import Image
    r=pickle.load(open("../hd/rec_run0_2.pkl","rb"));r1=pickle.load(open("../hd/rec_run1_1.pkl","rb"));W=np.zeros((1000,1900,4),"f4")+np.array([110,190,225,255],"f4");x=10;y=10;hh=0;seen=set()
    for rr,i in((r,20),(r,420),(r,600),(r,760),(r,800),(r1,20),(r1,340),(r1,420)):
        for fx,fy,a,ix in figs(rr[i]):
            k=a.tobytes()
            if k in seen:continue
            seen.add(k);f=figure(a,pal(rr[i][2])[16:]);h,w=f.shape[:2]
            if x+w>1890:x=10;y+=hh+6;hh=0
            if y+h>995:break
            v=W[y:y+h,x:x+w];v[...]=f+v*(1-f[...,3:]/255);x+=w+6;hh=max(hh,h)
    Image.fromarray(W[...,:3].astype("u1")).save("../hd/figs.png")
