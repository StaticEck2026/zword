"""The game's own figures with light and shade: every frame keeps its drawing; its three colours become materials with many tones."""
from figs import *
from metal import *
def form(m,k=5.):
    "light on a rounded body from the upper left"
    M=np.pad(m,4);d=np.minimum(edt(M),k)/k;z=gauss(np.sqrt(np.clip(1-(1-d)**2,0,1))*k*.8,.9);gy,gx=np.gradient(z);n=np.sqrt(gx*gx+gy*gy+1);return ((-gx*-.40)+(-gy*-.62))[4:-4,4:-4]/n[4:-4,4:-4]
def rel(v,m,base):
    "brightness from the drawing, softened inside the figure so that tones run into each other"
    b=base[v];s=gauss(b*m,.8)/np.maximum(gauss(m.astype(float),.8),.01);return b*.66+s*.34
def paintf(l,mat,m,R):
    o=np.zeros(m.shape+(4,),"u1")
    for i,r in enumerate(R):
        k=m&(mat==i);n=len(r);o[k,:3]=r[np.clip((l[k]*n).astype(int),0,n-1)];o[k,3]=255
    return o
def outline(v,mat,m,dark=1):
    "black contour lines take the deep tone of what they surround"
    ok=m&(v!=dark)
    if not ok.any():return mat
    i=edt(~ok,return_indices=True)[1];q=mat[i[0],i[1]];return np.where(m&(v==dark),q,mat)
HAIR={10:("2c1408","6a3410","b06a20","e4a840","fce088"),6:("180c08","3a2010","643a1c","94602c","c49050"),7:("180c08","341c10","5a321a","845028","b07c48"),63:("180c08","341c10","5a321a","845028","b07c48")}
SKIN=("4c1c14","94503a","d08a64","f0b890","ffe4c8")
def saber(v,m,ty=10):
    "the long thin blade: what a small square does not fit into, if it is long and straight"
    if ty!=10:return np.zeros_like(m)
    big=v.shape!=(32,24) and v.shape!=(32,16);c=(v==3)|(v==2);th=m&(v>1);lab,n=label(th,np.ones((3,3)));o=np.zeros_like(m)
    fat=dil(ero(np.pad(m,3),np.ones((5,5))),np.ones((5,5)),iterations=1)[3:-3,3:-3];t=th&~fat;lab,n=label(t,np.ones((3,3)))
    for i,s in enumerate(find_objects(lab),1):
        q=lab[s]==i;y,x=np.nonzero(q)
        if big and len(y)<=2 and not (dil(np.pad(q,3),iterations=2)&np.pad(m[s],3)&~np.pad(q,3)).any() and v[s][q].max()==2:o[s]|=q
        if len(y)<14:continue
        p=np.stack([x-x.mean(),y-y.mean()]);w,V=np.linalg.eigh(np.cov(p));L=np.ptp(V[:,1]@p);W=np.ptp(V[:,0]@p)
        if L>=12 and (W<=6.5 and w[0]<2.4 and L/max(W,1)>2.3 or big and v.shape[0]==48 and s[0].start<20 or big and v.shape[1]>=32 and v.shape[0]==32):o[s]|=q
    return o
def head(v,m,sab,ty=10):
    "where the head is: the uppermost thick part of the figure; gives top row, left and right column"
    q=(m&~sab);t=np.pad(q,2);f=dil(ero(t,np.ones((4,4))),np.ones((4,4)))[2:-2,2:-2]&q
    if not f.any():f=q
    lab,n=label(f)
    size=np.bincount(lab.ravel());ok=[i for i in range(1,n+1) if size[i]>=14]
    if not ok:return None
    y0=min(np.nonzero(lab==i)[0].min() for i in ok);r=f[y0:y0+5].any(0)
    # of several pieces on these rows the one with most hair
    lb,k=label(r);b=max(range(1,k+1),key=lambda i:((v[y0:y0+8]==3)&(lb==i)[None]).sum());xs=np.flatnonzero(lb==b);x0,x1=xs[0],xs[-1]+1
    if x1-x0>10:                                          # an arm beside it: keep to the hair
        c=((v[y0:y0+7]==3)&(lb==b)[None]).sum(0);cx=int(round((c*np.arange(len(c))).sum()/max(1,c.sum())));x0,x1=cx-4,cx+5
    return y0,x0,x1
def hero(v,ty):
    m=v>0;sab=saber(v,m,ty);S=head(v,m,sab,ty);mat=np.where(v==2,0,1).astype(int);H,W=v.shape;Y,X=np.mgrid[:H,:W]
    CL=[ramp("2c2c44","64647c","a49c9c","d8d0c0","f8f4e4","ffffff",n=9),ramp("241410","5c3c28","947050","c09c74","e4c8a0",n=8)]
    if ty==6:CL=[ramp("28283c","606074","a09c98","d8d4c4","fcf8e8",n=9),ramp("140c14","2c2434","4c4458","786c70","a89c8c",n=8)]
    if ty==7:CL=[ramp("34344c","74748c","b4b0b8","e4e0dc","ffffff",n=9),ramp("40384c","7c7084","b0a4ac","d8ccc8","f4ece4",n=8)]
    if ty==63:CL=[ramp("2c2c44","64647c","a49c9c","d8d0c0","f8f4e4","ffffff",n=9),ramp("30100c","64201c","a04030","d08058",n=8)]
    R=CL+[ramp(*HAIR[ty],n=8),ramp(*SKIN,n=8),ramp("101828","1868d0","60c0ff","d0f4ff","ffffff",n=8),ramp("08080c","20242c","484c58","8c929c","d0d4d8",n=8)]
    l=rel(v,m,np.array([0,.10,.72,.60]))
    if S is not None:
        y0,x0,x1=S;cx=(x0+x1-1)/2;N={10:9,63:9,6:8,7:8}[ty];y1=y0+N-2;box=(Y>=y0)&(Y<y0+N)&(X>=x0-1)&(X<=x1)&~sab
        h3=box&((v==3)|((v==2)&(Y<y0+(4 if ty in(10,63) else 3))));mat[box&(v==1)]=2;mat[h3]=2;l[box&(v==2)&(Y<y0+3)]=.86
        face=box&(v==2)&(Y>=y0+(4 if ty in(10,63) else 3))
        if face.sum()>=2:
            fx=X[face].mean();sg=np.sign(fx-cx) or 1;fr=box&(v>1)&(Y>=y0+4)&((X-cx)*sg>=-.5);mat[fr]=3;l[fr&(v==3)]=.60;l[face]=.84;mat[face]=3
            nk=box&(v>1)&(Y>=y0+N-2);mat[nk]=3;l[nk]=.55
        l[box&(v==1)]=.12
    # hands and gun: orange specks at the end of the arms are skin, the thin black part in front is the weapon
    if S is not None:
        lab,n=label((v==3)&~sab&(mat==1));
        for i,s in enumerate(find_objects(lab),1):
            q=lab[s]==i;yy=(s[0].start+s[0].stop)/2
            if q.sum()<=5 and y1+4<yy<y1+14:mat[s][q]=3
        th=np.pad(m,3);thin=(m&~dil(ero(th,np.ones((5,5))),np.ones((5,5)))[3:-3,3:-3])&~sab&(Y>y1+1)&(Y<y1+13);lab,n=label(thin,np.ones((3,3)))
        for i,s in enumerate(find_objects(lab),1):
            q=lab[s]==i;ww=s[1].stop-s[1].start;hh=s[0].stop-s[0].start
            if ww>=5 and hh<=6 and (q&(v[s]==1)).sum()>=3:mat[s][q]=5
    mat[sab]=4
    k=v==1;mat=np.where(mat==5,5,outline(v,mat,m));f=form(m&~sab);l=l+f*.30;l=np.where(k,.10+np.clip(f,-.1,.2)*.35,l)
    if ty==6:                                              # the vest: thick black inside the body
        thick=binary_opening(np.pad(k,1),np.ones((3,2)))[1:-1,1:-1]&k;R.append(ramp("0c0c14","1c1e2c","34384c","5c6278",n=8));mat[thick]=len(R)-1;l[thick]=.42+f[thick]*.7
    dn=np.clip((Y-np.nonzero(m)[0].min())/40,0,1);l=l-.10*dn
    l=np.where(sab,np.where(v==2,.99,.62),l);l=np.where(mat==5,np.where(v==1,.22,.75),l);l=np.where((mat==5)&m&~np.roll(m,1,0),l+.2,l)
    o=paintf(np.clip(l,0,.99),mat,m,R);return o,sab
def mono(v,R,base=(0,.08,.45,.82),k=5.,f=.30,dark=1,shine=0.,tex=0.):
    m=v>0;l=rel(v,m,np.array(base));q=form(m,k);l=l+q*f
    if dark:
        d=(v==dark);inner=d&ero(np.pad(m,1))[1:-1,1:-1];l=np.where(d,l*.8+np.clip(q,-.1,.2)*.4,l)
    top=m&~np.roll(m,1,0);l=np.where(top&(v!=dark),l+.12,l)
    if tex:l+=noise(*v.shape,2,G(v.size))*tex
    return paintf(np.clip(l,0,.99),np.zeros(v.shape,int),m,[R])
def lift(ty,v,fr,who):
    "the hero in the lift: the same cab as in the scenery, the doors half open or gone"
    H,W=v.shape;M=Metal(32,48,2);Y=M.mat("301404","704008","b87814","f0b428","ffe880",n=7);Wh=M.mat("20242c","606870","a8b0b8","e0e8ec","ffffff",n=8);K=M.mat("000004","101018","28283a",n=5);D=M.mat("08080e","14141e","262834","3a3e4c","565c6c","8088a0",n=8);B=M.mat("020818","0a2850","1868b0","48b8f8","c8f4ff",n=8)
    M.plate(0,0,32,48,Y,.60,.2);u,q=np.meshgrid(np.arange(32),np.arange(48));st=((u+q)%10<5)&((u<6)|(u>25)|(q<6)|(q>41))&(u>0)&(u<31)&(q>0)&(q<47);M.m[st]=K;M.l[st]=.25
    wide=(v[10:30,2:8]>1).mean()<.4                        # only the thin frame is left: doors open
    a=6 if wide else 10;M.sunk(5,5,22,38,D,.18)
    for j in range(6,42):M.fill(6,j,20,1,D,.14+.30*(j-6)/36)
    M.fill(12,7,8,2,Wh,.95)
    if not wide:
        for x in(6,22):M.plate(x,6,4,36,Wh,.72,.15)
    M.grime(k=.03);p=Pic(32,48);M.paint(p,.3);shine(p,16,9,22,"c0e0ff",8,2,.45);o=np.dstack([p.c,np.where(p.a,255,0).astype("u1")])
    f=np.zeros_like(v);f[14:47,a:32-a]=v[14:47,a:32-a];col=v[4:14,9:23];x0,x1=(9,23);body=np.zeros_like(v,bool)
    q=v.copy();q[:,:9]=0;q[:,23:]=0;q[:15]=0;q[46:]=0;c=q>1;c&=dil(c[:,:]&True,np.ones((3,3)),iterations=1);lab,n=label(dil(c,iterations=1));size=np.bincount(lab.ravel());c&=size[lab]>=8
    ks=binary_closing_(c);z=np.where(ks|((v==1)&dil(ks)),v,0);z[:,:9]=0;z[:,23:]=0;z[:15]=0;z[46:]=0;e,_=hero(z.astype("u1"),who);k=e[...,3]>0;o[k]=e[k]
    return o
def binary_closing_(m):return ero(dil(np.pad(m,4),iterations=3),iterations=3)[4:-4,4:-4]
RM={1:(("1c0c08","4c2414","8c4a20","c88040","f0c080","fff0c8"),{}),3:(("08080c","30343c","6c727c","b0b4bc","f4f8fc"),{}),4:(("08080c","2c303a","666c78","acb2bc","f4f8fc"),{}),5:(("1c0808","58200c","a04c14","e08c30","ffd070","fff4c0"),dict(tex=.05)),
 8:(("201070","4c30d0","8c78f8","d0c8ff","ffffff"),dict(base=(0,.3,.6,.95),dark=0)),9:(("141808","384410","6c7c20","a8b448","e0e490","fcfcd0"),dict(base=(0,.22,.55,.85),dark=0)),11:(("0c0808","341c14","704020","a46c38","d8b080","fff4e0"),dict(base=(0,.10,.42,.92))),12:(("100828","34186c","7030a8","b850c8","f098e0","ffe4ff"),dict(base=(0,.28,.52,.85),dark=0)),
 13:(("080c08","1c2814","3c5020","687c30","a4ac5c","f0f4c8"),dict(base=(0,.08,.46,.97))),14:(("06080c","1c222c","4a5460","8c98a4","ccd6dc","ffffff"),dict(base=(0,.07,.50,.90))),18:(("0c0c04","303008","606418","a8b050","fcfcd0"),dict(dark=0,base=(0,.25,.5,.9))),20:(("04101c","0c3450","1c80a0","70d0e0","ffffff"),dict(dark=0,base=(0,.25,.52,.9))),21:(("08180c","1c6828","4c8c60","a8b0b0","f0f4f4"),dict(dark=0,base=(0,.4,.45,.75))),
 22:(("04141c","0c3a40","1c7058","50a874","b8dc98","f8fcd0"),dict(base=(0,.2,.5,.9),dark=0)),24:(("180408","540c10","a02418","e06038","ffb090","fff0e0"),dict(base=(0,.25,.5,.85),dark=0)),25:(("04101c","0c3450","1c7090","50b0c8","a8e8f0","f4ffff"),dict(base=(0,.25,.52,.88),dark=0)),26:(("04101c","0c3450","1c7090","50b0c8","a8e8f0","f4ffff"),dict(base=(0,.22,.52,.88),dark=0)),
 29:(("04101c","0c3450","1c7090","50b0c8","a8e8f0","f4ffff"),dict(base=(0,.25,.52,.88),dark=0)),31:(("06080c","1c222c","4a5460","8c98a4","ccd6dc","ffffff"),dict(base=(0,.07,.50,.90))),32:(("18040c","600828","b01858","f05c94","ffb8d0","ffffff"),dict(base=(0,.10,.48,.92))),33:(("04082c","102c8c","2c60d8","78a8f0","d8ecff","ffffff"),dict(base=(0,.45,.22,.92),dark=2)),37:(("060818","101c50","2838a8","5070e0","90d8f0","e8ffff"),dict(base=(0,.08,.85,.45))),
 38:(("0c0808","3c2010","7c4c28","a48868","c8c4bc","f8f8f8"),dict(base=(0,.08,.42,.78))),39:(("06080c","1c222c","4a5460","8c98a4","ccd6dc","ffffff"),dict(base=(0,.07,.50,.90))),44:(("180808","4c1410","84302c","8c7430","c8c070","ffffe0"),dict(base=(0,.28,.55,.95),dark=0)),45:(("06080c","1c222c","4a5460","8c98a4","ccd6dc","ffffff"),dict(base=(0,.07,.50,.90))),46:(("040814","0c2444","1c4c80","4c84b0","a8d0e8","ffffff"),dict(base=(0,.40,.10,.90),dark=2)),
 47:(("08080c","24282e","50565e","8c949c","ccd2d8","ffffff"),dict(base=(0,.07,.50,.92))),50:(("0c0c10","34343c","64686e","9ca0a4","d8dcdc","ffffff"),dict(base=(0,.35,.55,.9),dark=0)),52:(("04101c","0c3450","1c80a0","70d0e0","ffffff"),dict(base=(0,.25,.52,.9),dark=0)),55:(("04101c","0c3450","1c80a0","70d0e0","ffffff"),dict(base=(0,.25,.52,.9),dark=0)),
 56:(("0c1008","2c3814","58702c","8c9c44","ccd488","fcfcd8"),dict(base=(0,.22,.50,.85),dark=0,tex=.05)),57:(("140808","3c1c10","7c4420","b07840","e0b888","fff0d8"),dict(base=(0,.50,.24,.86),dark=2)),58:(("201070","4c30d0","8c78f8","d0c8ff","ffffff"),dict(base=(0,.3,.6,.95),dark=0)),59:(("08080c","30343c","6c727c","b0b4bc","f4f8fc"),{}),61:(("180c08","482010","843c18","c07430","f0b868"),dict(base=(0,.2,.45,.8),dark=0))}
def two(v,ty):
    "figures of two materials: the X-wing with its red stripes, people of the ending"
    m=v>0;f=form(m,4.);l=rel(v,m,np.array([0,.08,.78,.60]))+f*.30
    if ty==48:R=[ramp("0c0c14","3c4050","808898","c4ccd4","ffffff",n=9),ramp("2c0408","80141c","d03828","ff8860",n=8)];mat=np.where(v==3,1,0)
    if ty==48:
        lab,n=label(v==1)                                  # the shadow on the ground is a piece of its own
        sh=np.zeros_like(m)
        L2,n2=label(m,np.ones((3,3)))
        for i,s in enumerate(find_objects(L2),1):
            q=L2[s]==i
            if (v[s][q]==1).all() and q.sum()>40:sh[s]|=q
        ship_=m&~sh;P=np.pad(ship_,3);fillup=(binary_closing_(ship_)&dil(ship_,np.ones((3,3))))|ero(dil(P,np.ones((3,3))),np.ones((3,3)))[3:-3,3:-3];lab,n=label(~(ship_|fillup));size=np.bincount(lab.ravel());full=ship_|fillup|((~(ship_|fillup))&(size[lab]<14));full&=~sh
        g=form(full,3.);L_=np.where(v==0,.34+g*.5,np.where(v==1,.20+g*.3,np.where(v==2,.80+g*.2,.62+g*.2)));mat=np.where(v==3,1,0);e=full&~ero(np.pad(full,1))[1:-1,1:-1]&(v==0);L_=np.where(e,.22,L_)
        o=paintf(np.clip(L_,0,.99),mat,full,[ramp("0a0c14","343c50","707c90","b4c0cc","f0f4f4","ffffff",n=10),R[1]]);o[sh,:3]=(1,1,1);o[sh,3]=255;return o
    if ty==37:
        P=np.pad(m,3);full=m|ero(dil(P,np.ones((3,3))),np.ones((3,3)))[3:-3,3:-3];lab,n=label(~full);size=np.bincount(lab.ravel());full|=(~full)&(size[lab]<40);full|=binary_closing_(m)&(np.cumsum(m,0)>0)&(np.cumsum(m[::-1],0)[::-1]>0);g=form(full,3.);L_=np.array([.24,.12,.66,.86])[v]+g*.35
        return paintf(np.clip(L_,0,.99),np.zeros(v.shape,int),full,[ramp("04060e","141c34","2c3c64","5068a0","88a4d0","c8dcf0","ffffff",n=11)])
    if ty==35:return hero(v,6)[0]
    if ty==36:return mono(v,ramp("140c0c","402418","7c5030","b89068","f0dcb8","ffffff",n=9),(0,.25,.92,.58),dark=0)
    if ty==34:return hero(v,7)[0]
    return None
def build():
    out={}
    for ty,(pl,fr) in types().items():
        for i,(p,f) in enumerate(fr if True else []):
            if f is None or (ty,p) in out or not f[0].any():continue
            v,pal=f[0],f[3]
            if ty in(6,7,10,63):
                door=v.shape==(48,32) and (v[2:46,0:4]>0).mean()>.8;e=lift(ty,v,fr,ty) if door else hero(v,ty)[0]
            elif ty in(34,35,36,37,48):e=two(v,ty)
            elif ty in RM and not(pal>0).any() or ty in RM:c,kw=RM[ty];e=mono(v,ramp(*c,n=10),**kw)
            else:continue
            out[ty,p]=(e,f[1],f[2],ty)
    return out
if __name__=="__main__":
    o=build();bg=Image.open("../v/c02.png");rows=[]
    im=bg.crop((230,20,230+640,20+430)).copy();x,y,hh=4,4,0
    for want in([10],[6],[7],[63,11,12,13,14,22,24,25,26,56,57,1,5,44,48,33,34,36,31,37,39,45,46]):
        x,y,hh=4,4,0;im=bg.crop((230,20,230+640,20+430)).copy()
        for (ty,p),(e,_,_,_) in o.items():
            if ty not in want:continue
            h,w=e.shape[:2]
            if x+w>636:x=4;y+=hh+2;hh=0
            im.paste(Image.fromarray(e[...,:3]),(x,y),Image.fromarray(e[...,3]));x+=w+2;hh=max(hh,h)
        im.crop((0,0,640,min(430,y+hh+4))).resize((1920,3*min(430,y+hh+4)),0).save("../v/p_%d.png"%want[0])
    import struct,zlib;from pack import rgba,OUT
    b=struct.pack("<H",len(o))+b"".join(struct.pack("<BH",ty,p)+rgba(e) for (ty,p),(e,_,_,_) in o.items());q=zlib.compressobj(9,zlib.DEFLATED,-15);z=q.compress(b)+q.flush();open(OUT+"/l60.z","wb").write(z);print(len(o),len(z)//1024,"KB")
