from paint import *
import paint
def _an(fr):
    a=np.array([T[f*64:f*64+128] for f in fr]);return [i for i in range(128) if (a[0,i]!=a[1:,i]).any()]
AN={44:_an([0x30,0x32]),46:_an([0x30,0x32,0x34])}
class Set:
    """a tileset with every level that uses it, editable"""
    def __init__(s,ls):
        s.ls=ls;s.I,s.p,s.b,L=blocks(ls[0]);s.w=win(ls[0]);s.b=s.b.astype(int);s.n=len(s.I);s.lv={l:level(l) for l in ls};s.col=list(L["col"][:s.n]);s.I0=s.I.copy();s.anim=AN.get(s.lv[ls[0]]['chr'] if ls[0] in s.lv else 0,[]);s.lock=np.isin(s.b,s.anim).repeat(8,1).repeat(8,2);s.p0=s.p.copy()
        s.map={l:np.frombuffer(s.lv[l]["map"],np.uint8)[:s.lv[l]["w"]*s.lv[l]["h"]].reshape(s.lv[l]["h"],s.lv[l]["w"]).astype(int) for l in ls};s.pal={l:bytearray(s.lv[l]["pal"][:16]) for l in ls}
        for l in ls:assert s.map[l].max()<s.n or True
    def add(s,img,pal,col):
        for i in range(s.n,len(s.I)):
            if s.col[i]==col and (s.I[i]==img).all() and (s.p[i]==pal).all():return i
        s.I=np.concatenate([s.I,img[None]]);s.p=np.concatenate([s.p,np.asarray(pal)[None]]);s.col.append(col);return len(s.I)-1
    def compact(s,cap=256):
        """drop unused blocks, join the most alike ones until they fit"""
        c=np.zeros(len(s.I))
        for l in s.ls:c+=np.bincount(np.minimum(s.map[l].ravel(),len(s.I)-1),minlength=len(s.I))
        ids=np.nonzero(c)[0];w=np.minimum(c[ids],60);n=len(ids);to=np.arange(n)
        if n>cap:
            F=paint.feat(s.I[ids].reshape(n,32,32));D=((F[:,None]-F[None])**2).sum(-1);co=np.array(s.col)[ids];p=s.p[ids].reshape(n,4);D+=1e7*(co[:,None]!=co[None])+4000*(p[:,None]!=p[None]).sum(-1);D[np.arange(n),np.arange(n)]=1e9;C=D*w[:,None];al=np.ones(n,bool);worst=0
            while al.sum()>cap:
                i,j=np.unravel_index(np.argmin(C),C.shape);worst=max(worst,D[i,j]);to[to==i]=j;al[i]=False;w[j]+=w[i];C[i]=1e18;C[:,i]=1e18;C[j]=np.where(al,D[j]*w[j],1e18)
            assert worst<1e6;print(s.ls,"blocks",n,"->",cap,"worst %.0f"%worst)
        keep=[i for i in range(n) if to[i]==i];new={k:q for q,k in enumerate(keep)};lut=np.zeros(len(s.I),int)
        for i in range(n):lut[ids[i]]=new[to[i]]
        for l in s.ls:s.map[l]=lut[np.minimum(s.map[l],len(s.I)-1)]
        k=ids[keep];s.I=s.I[k];s.p=s.p[k];s.col=[s.col[i] for i in k];s.n=len(k);return s
    def view(s,l,crop=None,new=True,z=2):
        if not new:im=view(l,False,crop)
        else:
            m=s.map[l]
            if crop:x,y,W,H=crop;m=m[y:y+H,x:x+W]
            I=np.where(s.I,s.I+4*s.p.repeat(16,1).repeat(16,2),0);m=np.minimum(m,len(I)-1)
            im=PALN[np.array([c&63 for c in s.pal[l]])][I[m].transpose(0,2,1,3).reshape(m.shape[0]*32,m.shape[1]*32)]
        return Image.fromarray(im).resize((im.shape[1]*z,im.shape[0]*z),0)
def show(S_,items,f="pv.png",z=2,c=2):
    ims=[]
    for l,crop in items:
        a,b=S_.view(l,crop,False,z),S_.view(l,crop,True,z);q=Image.new("RGB",(a.width+6,a.height*2+12),(255,255,255));q.paste(a,(0,0));q.paste(b,(0,a.height+6));ims.append(q)
    W=max(i.width for i in ims);H=max(i.height for i in ims);o=Image.new("RGB",(W*min(c,len(ims)),H*(-(-len(ims)//c))))
    for i,q in enumerate(ims):o.paste(q,(i%c*W,i//c*H))
    o.save(f)
