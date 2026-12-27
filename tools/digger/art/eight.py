"""Figures the 8-bit way: the game's own dots and lines, each part in its own flat colours - one main tone, one shadow, one highlight - and one dark line round it.
What a dot belongs to (helmet, skin, shirt ...) is taken from the figure of puppet.py in the same pose. Colours: the 64 of the 8-bit machines."""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+"/.."]
import numpy as np;from scipy import ndimage as nd;import puppet
LAST=[None];_f=puppet.Figure.finish
def _finish(s,*a,**k):LAST[0]=s;return _f(s,*a,**k)
puppet.Figure.finish=_finish
def c6(s):return np.array([[int(c[i])*85 for i in range(3)] for c in s.split()],"u1")
# shadow, main, light
FLAT={"helmet":"320 330 333","brim":"210 320 331","skin":"210 321 332","shirt":"221 332 333","shorts":"110 221 332","boot":"100 210 321","sole":"100 100 210","belt":"100 210 210","steel":"112 223 333","wood":"100 210 320","lens":"333 333 333","metal":"222 333 333"}
INNER={"helmet":"210","brim":"210","skin":"100","shirt":"110","shorts":"100","boot":"100","steel":"011","wood":"100","lens":"210","metal":"110"}
RANGE={"helmet":(.36,.93),"brim":(.36,.90),"skin":(-.18,.97),"shirt":(.30,.80),"boot":(.15,.86),"shorts":(.25,.85)}
def low(s,ox,oy,h,w,dx,dy):
    "materials and light of the puppet, one value for each dot of the game"
    n=len(s.mats);M=np.zeros((n,h,w));L=np.zeros((h,w));l=s.n@np.array([-.55,-.62,.56])
    for y in range(h):
        for x in range(w):
            Y,X=oy+(y+dy)*2,ox+(x+dx)*2
            if 0<=Y<s.h-1 and 0<=X<s.w-1:
                a=s.m[Y:Y+2,X:X+2];
                for v in a[a>=0]:M[v,y,x]+=1
                L[y,x]=l[Y:Y+2,X:X+2][a>=0].mean() if (a>=0).any() else 0
    return M,L
def remake(idx,fig,ox,oy,dx,dy,line=1,groups=None,flat=FLAT,inner=INNER,eye=None,solid=("steel","wood"),hi=.80,lo=.12):
    "idx: colour numbers of the original (0 nothing); groups: colour number -> materials it may be"
    h,w=idx.shape;M,L=low(fig,ox,oy,h,w,dx,dy);N=fig.mats;o=np.zeros((h,w,4),"u1");mat=np.full((h,w),-1)
    for g,may in groups.items():
        k=idx==g;A=[i for i,n in enumerate(N) if n in may]
        if not A or not k.any():continue
        ds=[]
        for i in A:
            m=M[i]>0;ds.append(nd.distance_transform_edt(~m)-M[i]*.12 if m.any() else np.full((h,w),99.))
        mat[k]=np.array(A)[np.argmin(ds,0)][k]
    # lone dots take the material of their neighbours of the same colour
    for _ in range(2):
        new=mat.copy()
        for y in range(h):
            for x in range(w):
                if mat[y,x]<0:continue
                q=[mat[b,a] for b,a in((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=b<h and 0<=a<w and idx[b,a]==idx[y,x]]
                if q and q.count(mat[y,x])==0:new[y,x]=max(set(q),key=q.count)
        mat=new
    on=idx>0;p=np.pad(on,1);out=on&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2])
    # metal and wood drawn in the colour of the line: its inside becomes metal
    ln=idx==line
    for i,n in enumerate(N):
        if n in solid:k=ln&(M[i]>=2)&~out;mat[k]=i;ln=ln&~k
    t=np.ones((h,w),int)
    for i,n in enumerate(N):a,b=RANGE.get(n,(lo,hi));k=mat==i;t[k&(L>b)]=2;t[k&(L<a)]=0
    for i in np.unique(mat[mat>=0]):   # tones in patches, no single dots
        k=mat==i
        for v in(0,2):
            q=k&(t==v);lab,c=nd.label(q)
            for j in range(1,c+1):
                if (lab==j).sum()<2:t[lab==j]=1
        C=c6(flat[N[i]]);o[k,:3]=C[t[k]];o[k,3]=255
    o[ln]=(0,0,0,255)
    # lines inside take the dark of what lies beside them
    for y,x in np.argwhere(ln&~out):
        q=[mat[b,a] for b in range(y-1,y+2) for a in range(x-1,x+2) if 0<=b<h and 0<=a<w and mat[b,a]>=0]
        if q:v=max(set(q),key=q.count);o[y,x,:3]=c6(inner.get(N[v],"100"))[0]
    if eye is not None:eye(o,idx,mat,N)
    return o
def dig_eye(o,idx,mat,N):
    "the two strokes that are eyes stay black, with white before them"
    if "skin" not in N:return
    s=N.index("skin");h,w=idx.shape;ln=idx==1
    for x in range(w):
        for y in range(1,h-2):
            if ln[y,x] and ln[y+1,x] and not ln[y-1,x] and not ln[y+2,x] and 0<x<w-1 and (mat[y:y+2,x-1]==s).all() and (mat[y,x+1]==s or ln[y,x+1]):o[y:y+2,x,:3]=0
SETS={2:("helmet","brim","shirt","shorts","boot","metal","lens"),3:("skin",)}
def hero_(n,side=0):
    "Digger, frame n: picture and corner in dots"
    from figs import digger;import hero
    a,of=digger(n,0);hero.draw(n);return remake(a,LAST[0],hero.OX,hero.OY,of[0],of[1],1,SETS,eye=dig_eye),of
def snap(c):return np.clip(np.round(np.asarray(c,float)/85),0,3)*85
def flat_of(n):
    "three flat colours out of a ramp"
    if n in BEAST:return c6(BEAST[n])
    R=puppet.RAMP[n];k=len(R)-1;C=[snap(R[int(round(k*t))]) for t in(.30,.58,.90)]
    if (C[0]==C[1]).all():C[0]=np.maximum(C[1]-85,0)
    if (C[2]==C[1]).all():C[2]=np.minimum(C[1]+85,255)
    return np.array(C,"u1")
# dark, main, half light, light
BEAST={k:v for k,v in (e.split(":") for e in """fur_w:112 223 333 333|face_y:012 123 233 333|dark:000 100 100 200|red:200 300 322 333|white:223 333 333 333|claw:221 332 333 333|skin:210 321 321 332|hair:200 310 310 320|hide:100 210 210 320|club:100 210 210 321|bone:221 333 333 333|liz:010 020 130 231|belly:221 332 333 333|egg:121 232 332 333|dgreen:010 020 130 231|gbelly:220 331 332 333|dviolet:102 203 213 323|dbelly:213 323 333 333|gar:101 203 213 323|web:201 312 313 323|drag:010 120 130 331|wing:020 231 332 332|critter:200 310 320 331|cskin:210 330 331 333|wasp:200 300 320 331|wasp2:100 320 330 331|wingw:123 233 333 333|fire:300 320 330 333""".replace("\n","").split("|"))}
BG=np.array([52,54,78])
def beast(im,fig,ox,oy,of):
    """im: the game's figure in its own colours. In every part the most common colour becomes the main tone, darker ones its shadow, lighter ones its light;
    chequered places become one tone between; a black line goes round. The picture is one dot larger on each side"""
    im=np.pad(im,((1,1),(1,1),(0,0)));on=(im!=BG).any(-1);on[0]=on[-1]=False;on[:,0]=on[:,-1]=False;h,w=on.shape
    U=np.unique(im[on].reshape(-1,3),axis=0);lum=U.astype(int)@[3,6,1];U=U[np.argsort(lum)];idx=np.full((h,w),-1)
    for i,c in enumerate(U):idx[(im==c).all(-1)&on]=i
    M,L=low(fig,ox,oy,h,w,of[0]-1,of[1]-1);N=fig.mats
    ds=np.stack([nd.distance_transform_edt(~(m>0))-m*.12 if (m>0).any() else np.full((h,w),99.) for m in M])
    if "hide" in N and len(U)==3:   # the club-swinger: his lightest colour is skin and nothing else
        s_=N.index("skin");ds[s_][idx<2]=99;ds[[i for i in range(len(N)) if i!=s_]]+=np.where(idx==2,99,0);c_=N.index("club");ds[c_][idx!=0]=99
    line=(idx==0) if "bone" in N and len(U)>2 else np.zeros((h,w),bool)
    mat=np.where(on,ds.argmin(0),-1)
    P=lambda a,dy,dx:np.roll(np.roll(a,dy,0),dx,1)
    # chequered: the four neighbours are equal, but not like the dot itself
    u,d,l,r=[P(idx,*q) for q in((1,0),(-1,0),(0,1),(0,-1))];ch=on&(idx!=l)&(l==r)&(l>=0)&((u==l).astype(int)+(d==l)>=1)&(P(idx,1,1)==idx).__or__(P(idx,-1,-1)==idx)&on&(idx!=l)&(l==r)&(l>=0)
    ch|=on&((P(ch,1,0)|P(ch,-1,0)).astype(int)+(P(ch,0,1)|P(ch,0,-1)).astype(int)>=2)
    o=np.zeros((h,w,4),"u1");t=np.ones((h,w),int)
    for i in range(len(N)):
        k=mat==i
        if not k.any():continue
        n=np.bincount(idx[k],minlength=len(U));top=MAIN.get(N[i]);q=k&~ch;m_=np.bincount(idx[q],minlength=len(U)).argmax() if q.any() else n.argmax()
        if top=="low" and len(U)>1:m_=min(m_,int(np.nonzero(n)[0][0]))
        if top=="high":m_=int(np.nonzero(n>=.12*k.sum())[0][-1])
        t[k&(idx<m_)]=0;t[k&(idx>m_)]=3;t[k&ch]=2;C=c6(BEAST[N[i]]);o[k,:3]=C[t[k]];o[k,3]=255
    o[line]=(0,0,0,255);on&=~line
    e=~on&(P(on,1,0)|P(on,-1,0)|P(on,0,1)|P(on,0,-1));o[e]=(0,0,0,255);return o
MAIN={"skin":"high","bone":"high","hair":"","fur_w":"high","white":"high","claw":"high","club":"low"}
LARGE=dict(FLAT,rockt="210 321 332",bone="221 332 333",metal="111 222 333",belt="100 210 321",sole="000 100 210")
def flat(s,z=2,line=True):
    "a large figure of the puppet in the same manner: flat tones without any mixing, dark line round it and where parts meet; z: size of a dot"
    h,w=s.h//z,s.w//z;m=np.full((h,w),-1);pt=np.full((h,w),-1);L=np.zeros((h,w));fc=np.zeros((h,w,3));fl=np.zeros((h,w),bool);zz=np.full((h,w),-1e9);l=s.n@np.array([-.55,-.62,.56])+s.add*.6
    for y in range(h):
        for x in range(w):
            a=s.m[y*z:y*z+z,x*z:x*z+z];k=a>=0
            if k.sum()*2<z*z:continue
            v=np.bincount(a[k]).argmax();q=(a==v);m[y,x]=v;P_=s.p[y*z:y*z+z,x*z:x*z+z][q];pt[y,x]=np.bincount(P_).argmax();L[y,x]=l[y*z:y*z+z,x*z:x*z+z][q].mean();zz[y,x]=s.z[y*z:y*z+z,x*z:x*z+z][q].mean();f=s.flat[y*z:y*z+z,x*z:x*z+z]
            if f.any():
                C=s.flatc[y*z:y*z+z,x*z:x*z+z][f].astype(int);d=C[C.sum(1)<360]
                if f.sum()*2>=z*z:fl[y,x]=True;fc[y,x]=d[np.argmin(d.sum(1))] if len(d) else C.mean(0)
                elif len(d):fl[y,x]=True;fc[y,x]=d[0]
    o=np.zeros((h,w,4),"u1");L=nd.gaussian_filter(L,.7);on=m>=0
    for i,n in enumerate(s.mats):
        k=m==i
        if not k.any():continue
        a,b=RANGE.get(n,(.15,.85));a=max(a,.12) if n!='skin' else -.10;t=np.where(L>b,2,np.where(L<a,0,1));C=c6(LARGE[n]);o[k,:3]=C[t[k]];o[k,3]=255
    c=snap(fc);dk=fc.sum(-1)<360;red=dk&(fc[...,0]>fc[...,2]*1.8)&(fc[...,0]>70);c[dk]=0;c[red]=(85,0,0);o[fl&on,:3]=c[fl&on]
    S=lambda a,dy,dx:np.roll(np.roll(a,dy,0),dx,1)
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        k=on&S(on,dy,dx)&(S(pt,dy,dx)!=pt)&(S(zz,dy,dx)>zz+3)&~fl
        for i,n in enumerate(s.mats):q=k&(m==i);o[q,:3]=np.maximum(c6(LARGE[n])[0].astype(int)-85,0)
    e=~on&(S(on,1,0)|S(on,-1,0)|S(on,0,1)|S(on,0,-1));o[e]=(0,0,0,255);return o.repeat(z,0).repeat(z,1)
if __name__=="__main__":
    os.chdir(D+"/..");from PIL import Image,ImageDraw;from grid2 import G
    if sys.argv[1:2]==["b"]:
        import beasts as Z;K={}
        for k in G:
            if k[0] in(2,4):K.setdefault(k[1],k)
        L=[n for n in Z.F if (n&0xffff) in K];cw=94*5;S=Image.new("RGB",(4*cw,-(-len(L)//4)*190),(70,80,110));d=ImageDraw.Draw(S)
        for i,n in enumerate(L):
            im,of=G[K[n&0xffff]][:2];Z.draw(n);r=beast(im,LAST[0],Z.OX,Z.OY,of);a=np.where((im!=BG).any(-1)[...,None],im,(70,80,110)).astype("u1");x,y=i%4*cw,i//4*190
            for j,q in enumerate((Image.fromarray(a).convert("RGBA"),Image.fromarray(r))):q=q.resize((q.width*5,q.height*5),0);S.paste(q,(x+j*(cw//2),y+12),q)
            d.text((x,y),"%x"%n,fill=(255,255,0))
        S.save("v/b.png");print(S.size);sys.exit()
    L=[19,20,22,15,16,17,18,0,3,6,10,23,24,25,26,28,31,34,36,38,40,42,44,46,48,50,52,54,56,58,60,62,64,66,68,70,72,74,76,78,80,81,82,83,84,86,1,2]
    S=Image.new("RGB",(12*150,4*232),(70,80,110));d=ImageDraw.Draw(S)
    for i,n in enumerate(L):q=Image.fromarray(hero_(n)[0]);q=q.resize((q.width*5,q.height*5),0);x,y=i%12*150,i//12*232;S.paste(q,(x,y+12),q);d.text((x,y),str(n),fill=(255,255,0))
    S.save("v/a.png")
