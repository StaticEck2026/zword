from olog import *
import glob
from PIL import Image,ImageDraw
def rgbpal(c):c=np.frombuffer(bytes(c),"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
def untile(b):b=np.unpackbits(np.frombuffer(b,"u1").reshape(-1,8,4),axis=2).reshape(-1,8,4,8);return b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
OB={};PL={};SN={}
for f in sorted(glob.glob("ob_*_*.pkl")):
    o,pl,sn=pickle.load(open(f,"rb"))
    for k,e in o.items():
        q=OB.get(k)
        if q is None:OB[k]=e
        else:
            q["n"]+=e["n"];q["last"]=max(q["last"],e["last"]);q["ctx"]|=e["ctx"];q["steps"]|=e["steps"]
            for h,i in e["img"].items():
                if h in q["img"]:q["img"][h][0]+=i[0];q["img"][h][1]+=i[1]
                else:q["img"][h]=i
    for k,e in pl.items():
        if k in PL:PL[k][0]+=e[0];PL[k][4].update(e[4])
        else:PL[k]=e
    for k,v in sn.items():
        d=SN.setdefault(k,{})
        for c,x in v.items():
            if c in d:d[c][0]+=x[0]
            else:d[c]=x
SMALL={0x105,0x10a,0x10b,0x10c,0x10d,0x10e,0x114,0x115} # screens with 8 x 8 sprites
def draw(tl,parts,pal,box=None):
    """8 x 16 sprites -> RGBA picture and its box around the figure's position"""
    if box is None:box=(min(x for y,x,t in parts),min(y for y,x,t in parts),max(x for y,x,t in parts)+8,max(y for y,x,t in parts)+16)
    x0,y0,x1,y1=box;im=np.zeros((y1-y0,x1-x0,4),"u1")
    for y,x,t in reversed(parts):
        g=np.vstack([tl[t&~1],tl[t|1]]);yy,xx=np.nonzero(g);im[y-y0+yy,x-x0+xx,:3]=pal[g[yy,xx]+16];im[y-y0+yy,x-x0+xx,3]=255
    return im,box
MODE={}
def usual(ctx):
    """the sprite colours a place normally has (not those of a fade)"""
    if not MODE:
        c=collections.defaultdict(collections.Counter)
        for e in OB.values():
            for i in e["img"].values():c[i[4]][bytes(i[3][16:])]+=i[1]*4+i[0]
        for k,v in c.items():
            top=v.most_common(1)[0][1];MODE[k]=max((q for q in v if v[q]*4>=top),key=lambda q:sum((x&3)+(x>>2&3)+(x>>4&3) for x in q))
    return MODE.get(ctx)
def light(c):return sum((x&3)+(x>>2&3)+(x>>4&3) for x in c[16:])
def best(e,ctx=None):
    v=[i for i in e["img"].values() if ctx is None or i[4]==ctx] or list(e["img"].values())
    return max(v,key=lambda i:(bytes(i[3][16:])==usual(i[4]),light(i[3])>.8*light(b'\0'*16+(usual(i[4]) or b'')),(i[1]*4+i[0])*(len(set(i[3][16:]))>6)))
def frame(t,p,f,c,cx=None):
    """best picture of a frame: tiles, parts, colours, where"""
    if B7(p)+4*f+2*c+2>0x20000:return None
    a=w(B7(p)+4*f+2*c)
    if not okmap(a):return None
    parts=smap(a)[1];e=OB.get((t,p,f,c));tl=np.zeros((256,8,8),"u1")
    if e:
        i=best(e,cx)
        for q,b in i[2].items():tl[q]=untile(b)[0]
        if t in SMALL:
            t2=np.zeros((256,8,8),"u1");m=[]
            for n,(y,x,q) in enumerate(parts):t2[2*n]=tl[q];m.append((y,x,2*n))
            tl,parts=t2,m
        return tl,parts,rgbpal(i[3][:16]+usual(i[4]) if i[4][0]==3 and light(b'\0'*16+usual(i[4]))>=light(i[3]) else i[3]),i[4]
    k_=[k for k in OB if k[0]==t and k[1]==p] or [k for k in OB if k[0]==t]
    if not k_:return None
    i=best(OB[max(k_,key=lambda k:OB[k]["n"])],cx);ctx=i[4]
    if ctx not in SN:return None
    v=SN[ctx].get(i[3]) or max(SN[ctx].values(),key=lambda x:x[0]);tl=untile(v[1][:0x2000])
    return tl,parts,rgbpal(i[3]),ctx
def anims():
    T=collections.defaultdict(lambda:collections.defaultdict(set))
    for t,p,f,c in OB:T[t][p].add(f)
    return T
if __name__=="__main__":
    T=anims();cells=[]
    for t in sorted(T):
        uniq=[];sq=set()
        for p in sorted(T[t]):
            for f in sorted(T[t][p]):
                r=frame(t,p,f,0) or frame(t,p,f,1)
                if r:
                    im,b=draw(*r[:3]);h=im.tobytes()
                    if h not in sq and im.any():sq.add(h);uniq.append(im)
        cx=sorted({i[4] for k in OB if k[0]==t for i in OB[k]["img"].values()});cells.append((t,uniq,cx))
    W=1500;C=Image.new("RGB",(W,6000),(110,110,130));D=ImageDraw.Draw(C);x=y=h=0
    for t,u,cx in cells:
        if not u:continue
        u=u[:12];ww=sum(im.shape[1]+3 for im in u)+8;hh=max(im.shape[0] for im in u)+12
        if x+max(ww,110)>W:x=0;y+=h+4;h=0
        D.text((x,y),"%s%02X %s"%("f" if t>255 else "",t&255,"%d:%d.%d"%cx[0][:3]),fill=(255,255,0));xx=x
        for im in u:C.paste(Image.fromarray(im),(xx,y+11),Image.fromarray(im[...,3]));xx+=im.shape[1]+3
        x+=max(ww,110);h=max(h,hh)
    C=C.crop((0,0,W,y+h));print(C.size,len(cells));H=C.size[1];n=0
    for q in range(0,H,560):C.crop((0,q,W,min(H,q+600))).resize((W,min(H,q+600)-q)).save("kinds%d.png"%n);n+=1
