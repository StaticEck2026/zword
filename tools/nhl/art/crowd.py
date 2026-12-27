# the stands, the glass, and everything beyond the ice
from rink import *
def finish(side):
    g=paint(side);I,out,rng,X,Y,f,r,nb,reach,ny,low=[g[k] for k in "I out rng X Y f r nb reach ny low".split()];H,W=I.shape;out0=out.copy()
    D=np.maximum(f,0)*reach;outer=~g["inside"]&~g["face"]&~g["foot"]&~g["rim"]
    ram={4:(10,12,24),23:(10,12,24),14:(30,34,56),20:(28,32,52),19:(66,72,100),18:(142,150,172),17:(214,220,232),7:(62,70,94),6:(104,114,140),5:(168,178,198),3:(216,224,236),
     21:(238,170,40),22:(190,118,24),24:(54,74,178),25:(26,38,116),26:(56,116,52),27:(24,66,34),28:(214,92,40),29:(142,24,36),30:(226,160,140),31:(134,88,50),12:(222,178,44),1:(250,252,255),2:(206,226,238),0:(74,88,112),8:(190,160,170),9:(220,120,120),10:(190,50,70),11:(80,120,200),13:(120,170,230),15:(120,180,230),16:(74,88,112)}
    A=np.zeros((H,W,3))
    for k,v in ram.items():A[I==k]=v
    cell=((Y//11)*31+((X+(Y//11%2)*4)//9));tw=np.random.default_rng(5).random(cell.max()+1)[cell]
    cloth=np.isin(I,(21,22,24,25,26,27,28,29));M=A.copy()
    M[...,0],M[...,1],M[...,2]=np.where(tw<.33,A[...,2]*.9+30,A[...,0]),np.where(tw<.33,A[...,1]*.8+20,np.where(tw<.6,A[...,0]*.45+A[...,1]*.5,A[...,1])),np.where(tw<.33,A[...,0]*.8,np.where(tw<.6,A[...,2]*.8+44,A[...,2]));A[cloth&(tw<.6)]=M[cloth&(tw<.6)]
    A[(I==30)&(tw>.8)]=C(150,98,74);A[(I==30)&(tw<.12)]=C(110,70,54)
    # the light falls off away from the ice, in steps
    lit=np.clip(1.24-(D-10)/170,.7,1.24);lit=np.round(lit*7+bay(H,W)-.5)/7;A*=lit[...,None]
    out[outer]=A[outer]
    # glass: at the far end the crowd goes on down behind it
    pane=outer&(r>=nb)&(f<1)&(~low|(Y<632)&~np.isin(I,(4,14))&(f<.9))&~g["bench"];back=A.copy()
    src=np.roll(A,26,0);src[:26]=A[:26];zone=(Y>=30)&(Y<62)&(X>96)&(X<288);back[zone]=src[zone]
    # nothing of the old grey wall shows through round the corners
    wall=np.isin(I,(5,6,7,3))&~zone;back[wall]=C(24,28,46)
    tint=back*.62+C(22,36,52);sl=g["lean"]*np.where(g["R"],-1,1)+D*np.where(ny>.5,1.,1.6);q=np.mod(sl,64);sh=((q>8)&(q<14))|((q>17)&(q<19));tint=np.where(sh[...,None],tint*.8+C(46,60,72),tint)
    out[pane]=tint[pane]
    P=np.mod(np.round(g["lean"]),32);w=np.where(ny<.8,2,1);out[pane&(P<w)]=C(134,150,170);out[pane&(P>=w)&(P<2*w)]*=.7
    edge=pane&((f>=1-1.01/reach));out[edge]=C(158,186,206)
    mid=np.floor(D)==np.round(reach*(1-.5*(1-.366)));m=pane&mid&(ny>.35);out[m]=out[m]*.55+C(46,56,66)
    # boards mirrored in the ice
    ins=g["inside"]&~low;t=-r-2;top=ny>.6;bk={}
    far=np.where(top,14,8);k=ins&(t>=0)&(t<far)&~g["bench"]
    mir=np.zeros((H,W,3))
    ys,xs=np.nonzero(k);d=t[k]*2+3
    # straight across the foot: up at the far end, sideways along the sides, both round the corners
    ang=np.arctan2(np.sqrt(ny)*WY,np.sqrt(1-ny)*WX)[k];nyy,nxx=np.where(ny[k]>.999,1,np.where(ny[k]<.001,0,np.sin(ang))),np.where(ny[k]>.999,0,np.where(ny[k]<.001,1,np.cos(ang)))
    yy=np.round(ys-d*nyy-2*d*(1-ny[k])).astype(int).clip(0,H-1);xx=np.round(xs+d*nxx*np.where(g["R"][k],1,-1)).astype(int).clip(0,W-1)
    mir[ys,xs]=np.where(g["face"][yy,xx][:,None],out[yy,xx],out[ys,xs])
    # what the boards of lights throw on the ice: the same dot of the board, and how strongly
    led=g["led"];L=led[yy,xx];ok=L>0;led[ys[ok],xs[ok]]=L[ok];g["glow"]=np.zeros((H,W),np.uint8);g["glow"][ys[ok],xs[ok]]=((.62*(1-t/far))[ys[ok],xs[ok]]*8+bay(H,W)[ys[ok],xs[ok]]*1.2).astype(int).clip(1,8)
    a=.46*(1-t/far);a=(np.round(a*6+(bay(H,W)-.5)*.8)/6).clip(0,.5)[...,None];out[k]=(out*(1-a)+mir*a)[k]
    sn=ins&(t>=0)&(t<3)&(rng.random((H,W))<.5-.14*t);out[sn]=C(240,251,255)
    # near end: glass in front of the ice, the boards' backs below it
    n=g["inside"]&low;gl=n&(Y>=630)
    out[gl&(I==1)]=C(252,255,255);v=gl&(I==2);out[v]=out[v]*.6+C(100,102,102);out[n&(I==4)&(Y>=628)]=C(70,84,108);out[n&np.isin(I,(3,5,6,7))&(Y>640)]=C(120,140,166)
    b=g["rim"];y0=np.where(b.any(0),b.argmax(0),0);dy=(Y-y0[None,:]).clip(0,8);band=np.array([(120,166,236),(38,78,168),(222,230,240),(204,214,230),(204,214,230),(178,190,210),(140,152,178),(104,114,142),(84,94,122)],float);out[b]=band[dy][b]
    # the outside of the near boards carries a slim strip of lights as well
    from scipy.ndimage import median_filter
    top=median_filter(y0,9);dy=(Y-top[None,:]);n=(X>=92)&(X<292)&(dy>=0)&(dy<8);out[n&(dy<1)]=C(120,166,236)
    q=n&(dy>=1);g["inside"]&=~q;g["rim"]|=q;out[n&(dy==7)]=C(58,64,84);q&=dy<7;out[q]=np.where(((X+dy)%2==0)[...,None],C(20,19,30),C(29,27,42))[q]
    q=n&(dy>=2)&(dy<7)&(X>=94)&(X<290);g["led"][q]=(6<<13|(7-dy)<<9|X-92)[q]
    # benches: rubber floor instead of ice
    fl=(I==0)&outer&~pane&~low;out[fl]=C(84,98,122);out[fl&((X+Y)%4==0)]=C(70,84,108)
    team=(I>=32)
    # the bare ice under the badge, and the floor behind the benches' players
    inn=team&g["inside"];out[inn]=out0[inn];o2=team&~g["inside"];out[o2]=C(84,98,122);team&=~np.isin(I,(32,48))
    return out.clip(0,255).round().astype(np.uint8),team,g
def kinds(g,team):
    """1 bare ice, 2 people in the stands, 3 the game's own colours"""
    k=np.zeros(g["I"].shape,np.uint8);k[g["inside"]&~(g["low"]&(g["Y"]>=632)&np.isin(g["I"],(4,)))]=1
    away=~g["inside"]&~g["face"]&~g["foot"]&~g["rim"]&((g["f"]>1.02)|g["low"])&~g["bench"];k[away&(g["I"]>=17)&(g["I"]<32)]=2;return k
if __name__=="__main__":
    from PIL import Image
    pack=b""
    for sd in ("front","back"):
        o,k,g=finish(sd);T=z[sd+"_t"][:85].astype(">u2").tobytes();K=kinds(g,k)|g["glow"]<<4;pack+=T+np.dstack([o,K]).tobytes()+g["led"].astype(">u2").tobytes()
    open("rink.dat","wb").write(pack+z["pal"][:16].tobytes()+packed())
    for sd in ("front","back"):
        o,k,g=finish(sd);o=o.copy();o[k]=g["pal"][g["I"][k]]
        im=Image.fromarray(o);im.save("out/new_%s.png"%sd);w=Image.new("RGB",(1536,1360))
        w.paste(im.resize((768,1360),0),(0,0));w.paste(im.crop((0,0,256,224)).resize((768,672),0),(768,0));w.paste(im.crop((128,456,384,680)).resize((768,672),0),(768,688));w.save("out/a_%s.png"%sd)
