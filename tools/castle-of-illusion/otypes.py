from spr import *
import pickle,collections,glob
OB={};SN={}
for f in sorted(glob.glob("ob?.pkl")):
    o,sn=pickle.load(open(f,"rb"))
    for k,e in o.items():
        q=OB.get(k)
        if q is None:OB[k]=e
        else:
            q["n"]+=e["n"]
            for h,i in e["img"].items():
                if h in q["img"]:q["img"][h][0]+=i[0];q["img"][h][1]+=i[1]
                else:q["img"][h]=i
            if e["last"]<64:q["last"]=max(q["last"],e["last"]) if q["last"]<64 else e["last"]
    for k,v in sn.items():SN.setdefault(k,[]).extend(v)
for k in SN:SN[k].sort(key=lambda q:-q[1][0])
def untile(b):
    b=np.unpackbits(np.frombuffer(b,"u1").reshape(8,4),axis=1).reshape(8,4,8);return b[:,0]|b[:,1]<<1|b[:,2]<<2|b[:,3]<<3
def frame(t,p,f,c):
    """best picture for this frame -> (rgba parts args) tiles,parts,pal"""
    a=w(B7(p)+4*f+2*c)
    if not okmap(a):return None
    parts=smap(a)[1];e=OB.get((t,p,f,c));tl=np.zeros((256,8,8),"u1")
    if e:
        i=max(e["img"].values(),key=lambda i:(i[1]*4+i[0])*(len(set(i[3].tolist()))>6));
        for q,b in i[2].items():tl[q]=untile(b)
        return tl,parts,rgbpal(i[3]),i[4]
    cx=[k for k in OB if k[0]==t and k[1]==p] or [k for k in OB if k[0]==t]
    if not cx:return None
    k=max(cx,key=lambda k:OB[k]["n"]);i=max(OB[k]["img"].values(),key=lambda i:i[1]*4+i[0]);ctx=i[4]
    if ctx not in SN:return None
    cr=bytes(i[3]);sn=[v for c_,v in SN[ctx] if c_==cr] or [SN[ctx][0][1]]
    v=np.frombuffer(sn[0][1],"u1").reshape(-1,32)[:256];b=np.unpackbits(v.reshape(-1,8,4),axis=2).reshape(-1,8,4,8);tl=b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
    return tl,parts,rgbpal(i[3]),ctx
def anims():
    T=collections.defaultdict(lambda:collections.defaultdict(set))
    for t,p,f,c in OB:T[t][p].add(f)
    return T
if __name__=="__main__":
    from PIL import ImageDraw
    T=anims();cells=[]
    for t in sorted(T):
        row=[]
        for p in sorted(T[t]):
            for f in sorted(T[t][p]):
                r=frame(t,p,f,0) or frame(t,p,f,1)
                if r:im,b=draw(r[0],r[1],r[2],None,True);row.append(im)
        uniq=[];sq=set()
        for im in row:
            h=im.tobytes()
            if h not in sq:sq.add(h);uniq.append(im)
        r=max(OB[k]["n"] for k in OB if k[0]==t);cx={i[4] for k in OB if k[0]==t for i in OB[k]["img"].values()}
        cells.append((t,uniq,sorted(map(str,cx))))
    W=1500;y=0;x=0;h=0;C=Image.new("RGB",(W,3000),(110,110,130));D=ImageDraw.Draw(C)
    for t,u,cx in cells:
        ww=sum(im.shape[1]+3 for im in u[:14])+34;hh=max(im.shape[0] for im in u[:14])+12
        if x+ww>W:x=0;y+=h+4;h=0
        D.text((x,y),"%02X %s"%(t,cx[0].replace("'","")[:22]),fill=(255,255,0));xx=x
        for im in u[:14]:C.paste(Image.fromarray(im),(xx,y+11),Image.fromarray(im[...,3]));xx+=im.shape[1]+3
        x+=max(ww,130);h=max(h,hh)
    C=C.crop((0,0,W,y+h+4));print(C.size);C.save("types.png")
    k=C.size[1]//2;C.crop((0,0,W//2,k)).resize((1500,k*2),0).save("ty0.png");C.crop((W//2,0,W,k)).resize((1500,k*2),0).save("ty1.png");C.crop((0,k,W//2,2*k)).resize((1500,k*2),0).save("ty2.png");C.crop((W//2,k,W,2*k)).resize((1500,k*2),0).save("ty3.png")
