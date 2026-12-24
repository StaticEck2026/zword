# Converts the pictures the match screen needs into Amiga form: rink colour bands, player tiles, frame lists
import sys,os,struct,collections
N=os.environ["NHL_WORK"]+"/nhl";H=os.getcwd();os.chdir(N);sys.path.insert(0,N)
from teams import *
import numpy as np
os.chdir(H)
RI=[W(0x5605a+L(0x5605a)+2*i) for i in range(32)]
def rgb9(v):return np.array([(v>>1)&7,(v>>5)&7,(v>>9)&7],float)*np.array([1.1,1.5,.8])
CONST={13:5,14:6,15:7}          # slots that never change: greys aaa 666 444 (also used by the score panels)
BH=4
def bands(cont,team=None):
    b=cont+L(cont+4);w=W(b);d,_=unpack(cont+8);T=tiles4(d).copy()
    pal=RI+[0]*32
    if team is not None:
        ld,_=unpack(TM[team]["ice"]+8);n=len(ld)//32;T[len(T)-24:len(T)-24+n]=tiles4(ld)
        tp=TM[team]["ptr"];pal[32:48]=[W(tp+W(tp+2)+2*i) for i in range(16)]
    im=np.zeros((680,384),int);
    for y in range(85):
        for x in range(48):
            c=W(b+4+2*(y*w+x));t=T[c&0x7ff]
            if c&0x800:t=t[:,::-1]
            if c&0x1000:t=t[::-1]
            p=(c>>13)&3
            if p>=2 and not(team is not None and 44<=y<48 and 21<=x<27):t=t*0;p=0
            im[y*8:y*8+8,x*8:x*8+8]=np.where(t>0,p*16+t,0)
    col=np.array([rgb9(v) for v in pal]);D=((col[:,None]-col[None])**2).sum(2);out=[];err=0;worst=0;prev=None
    for y in range(0,680,BH):
        if team is not None and not 352<=y<384:out.append(None);continue
        cnt=np.bincount(im[y:y+BH].ravel(),minlength=64).astype(float);mid=np.bincount(im[y:y+BH,56:328].ravel(),minlength=64).astype(float)
        # same colour in both rows counts once
        u=[i for i in range(64) if cnt[i]];ch=list(CONST.values())
        while len(ch)<16:
            best=None;cur=D[:,ch].min(1)
            for i in u:
                if i in ch:continue
                g=(cnt*(cur-np.minimum(cur,D[i]))).sum()
                if best is None or g>best[0]:best=(g,i)
            if best is None or best[0]<=0:break
            ch.append(best[1])
        free=ch[3:];e=(cnt*D[:,ch].min(1)).sum();err+=e;worst=max(worst,e)
        m=D[:,ch].argmin(1);use=collections.Counter()
        for i in u:use[ch[m[i]]]+=mid[i]
        lo=sorted(free,key=lambda i:-use[i])[:8];hi=[i for i in free if i not in lo]
        slot=[None]*16
        for s,i in CONST.items():slot[s]=i
        if 0 in lo:slot[0]=0
        for grp,rng in((lo,range(8)),(hi,range(8,13))):
            rest=[]
            for i in grp:
                if i in slot[rng[0]:rng[-1]+1]:continue
                k=[s for s in rng if prev and prev[s]==i and slot[s] is None]
                if k:slot[k[0]]=i
                else:rest.append(i)
            for i in rest:
                fr=[s for s in rng if slot[s] is None]
                nk=[s for s in fr if not prev or prev[s] is None] or fr
                slot[nk[0]]=i
        lut=[int(min((D[i][slot[s]],s) for s in range(16) if slot[s] is not None)[1]) for i in range(64)]
        full=[slot[s] if slot[s] is not None else (prev[s] if prev and prev[s] is not None else 0) for s in range(16)]
        prev=full;out.append((full,lut))
    return out,im,err/(384*680),worst/(384*BH),col
def picture(out,im,col):
    q=im.copy()
    for k,o in enumerate(out):
        if o is None:continue
        f=np.array(o[0]);l=np.array(o[1]);q[k*BH:k*BH+BH]=f[l[im[k*BH:k*BH+BH]]]
    return q
def pack_bands(o):return b"".join(bytes(f)+bytes(l) for f,l in o)
def planar_row(t):   # 8x8 pixels -> 8 rows of 4 plane bytes
    n=len(t);return np.stack([np.packbits((t>>p)&1,axis=2)[:,:,0] for p in range(4)],2).astype("u1").tobytes()
def build():
    A,imA,ea,wa,col=bands(0x5605a);B,imB,eb,wb,_=bands(0xb5180);print("rink error %.4f worst band %.3f | reverse %.4f %.3f"%(ea,wa,eb,wb))
    print("colour changes between bands: mean %.1f max %d"%(np.mean([sum(x!=y for x,y in zip(A[i][0],A[i-1][0])) for i in range(1,170)]),max(sum(x!=y for x,y in zip(A[i][0],A[i-1][0])) for i in range(1,170))))
    lg=b"";tot=[]
    for base in(0x5605a,0xb5180):
        for k in range(28):
            o,im,e,w,_=bands(base,k);tot.append(w);lg+=pack_bands([x for x in o if x])
    print("logo bands worst error",max(tot))
    # colour 1 of the uniforms is drawn as black; tiles used only by nets, markers and stars keep it
    keep=set(range(len(ST)))
    for f in SF:
        for x,y,t,at,sz in f:
            if at&0x4000:keep-=set(range(t,t+((sz>>2)+1)*((sz&3)+1)))
    sk=ST.copy();K=np.ones(len(ST),bool);K[list(keep)]=False;sk[K]=np.where(sk[K]==1,2,sk[K]);print("tiles that keep colour 1:",len(keep))
    bt=b""
    for i in range(846):
        f=SF[i-1] if 1<=i<=len(SF) else None;X0=Y0=99;X1=Y1=-99
        for x,y,t,at,sz in f or []:
            w,h=(sz>>2)+1,(sz&3)+1;im=np.zeros((h*8,w*8),int)
            for ci in range(w):
                for cj in range(h):im[cj*8:cj*8+8,ci*8:ci*8+8]=ST[t+ci*h+cj]
            if at&0x800:im=im[:,::-1]
            if at&0x1000:im=im[::-1]
            r=np.nonzero(im)
            if len(r[0]):X0=min(X0,x+r[1].min());X1=max(X1,x+r[1].max()+1);Y0=min(Y0,y+r[0].min());Y1=max(Y1,y+r[0].max()+1)
        if X1<X0:X0=Y0=0;X1=Y1=1
        assert -128<=min(X0,Y0) and max(X1,Y1)<128;bt+=struct.pack("4b",X0,Y0,X1,Y1)
    return dict(boxes=bt,bands=pack_bands(A)+pack_bands(B),logos=lg,sk=planar_row(sk)),(A,imA,col)
if __name__=="__main__":
    d,(A,im,col)=build();print({k:len(v) for k,v in d.items()})
    P=rgb([((v>>1)&7,(v>>5)&7,(v>>9)&7) for v in RI]);q=picture(A,im,col)
    a=np.concatenate([P[im],P[q]],1);Image.fromarray(a[330:680].astype(np.uint8)).save("../out/rinkcmp.png")
