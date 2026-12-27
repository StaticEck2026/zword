import glob,numpy as np;from PIL import Image,ImageDraw
from dg import tiles,PAL,w,pr
R=8+0x1000+32+4+0x800
def load():
    D={}
    for f in sorted(glob.glob("cov/inv*.bin")):
        a=np.fromfile(f,"u1");a=a[:len(a)//R*R].reshape(-1,R)
        for r in a:
            k=(int(r[0]),int(r[1]),int(r[2])|int(r[3])<<8,int(r[4]),int(r[5]),int(r[6]));D.setdefault(k,r)
    return D
def parts(k):
    """list of (dx,dy,tile,attr)"""
    c,kind,t,n,base,look=k;o=[]
    s=lambda v:v-256 if v>127 else v
    for i in range(n):
        a,b,c_,d=pr(3,t+4*i,4)
        if kind==1:o.append((s(d),s(a),b,c_))
        elif kind==2:o.append((s(d),s(a),(b+base)&255,c_|look))
        elif kind==4:o.append((s(d),s(a),b,c_|look))
        elif kind==3:o.append((s(d),s(a),b,c_))
        else:o.append((s(d),-a,b,c_|look))
    return o
def draw(k,r,bg=(70,70,110)):
    T=tiles(r[8:8+0x1000].tobytes());C=r[8+0x1000:8+0x1020];L=parts(k)
    if not L:return None
    x0=min(p[0] for p in L);y0=min(p[1] for p in L);W=max(p[0] for p in L)-x0+8;H=max(p[1] for p in L)-y0+8
    im=np.zeros((H,W,3),np.uint8);im[:]=bg
    for x,y,t,a in reversed(L):
        q=T[t%256]
        if a&0x40:q=q[:,::-1]
        if a&0x80:q=q[::-1]
        c=PAL[C[16+(a&3)*4:20+(a&3)*4]&63];v=im[y-y0:y-y0+8,x-x0:x-x0+8];v[q>0]=c[q[q>0]]
    return im,(x0,y0)
if __name__=="__main__":
    D=load();print(len(D))
    import collections;print(collections.Counter(k[1] for k in D))
    seen={}
    for k,r in sorted(D.items(),key=lambda x:(x[0][1],x[0][2],x[0][0])):
        if k[1]==0:continue
        q=draw(k,r)
        if q is None:continue
        key=(k[1],k[2],q[0].tobytes())
        if key in seen:seen[key][2].add(k[0]);continue
        seen[key]=[k,q,{k[0]}]
    V=list(seen.values());print(len(V))
    for part in range(0,len(V),240):
        S=Image.new("RGB",(20*78,12*92),(40,40,60));d=ImageDraw.Draw(S)
        for i,(k,(im,o),cs) in enumerate(V[part:part+240]):
            x,y=i%20*78,i//20*92;z=min(3,72//max(im.shape[1],1),66//im.shape[0]) or 1
            S.paste(Image.fromarray(im).resize((im.shape[1]*z,im.shape[0]*z),0),(x+2,y+24));d.text((x,y),"%d %04x+%02x"%(k[1],k[2],k[4]),fill=(255,255,0));d.text((x,y+11),"c"+"".join("%x"%c if c<16 else "B" for c in sorted(cs))[:9]+" %x"%k[5],fill=(160,255,160))
        S.save("out/figs%d.png"%(part//240))
