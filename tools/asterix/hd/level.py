"""Ground, trees and blocks of a forest room: the same shape as in the game, drawn new."""
import sys;sys.path[:0]=["../hd","."]
import numpy as np,random
from scipy.ndimage import gaussian_filter1d
import art
from art import *
import lev
TUFT={15,88};TRUNK={7,8,94,6,9,10,11,12,13,14,95,28};BLOCK={31};COB={29,30,110,111};DOOR=(96,97,98,99,100,101)
ROOM=1;DRAWBLOCKS=True
def profile(m):
    "height of the ground for every dot across, 999 = none"
    im,_,_=lev.room(0,ROOM);im=im.astype(int).copy();sky=np.array([0,0,255]);H,W=m.shape;m=m&127
    tr=[];g=np.zeros(im.shape[:2],bool);g|=~(((im==[0,0,255]).all(2))|((im==[85,170,255]).all(2)))
    for x in range(W):
        for y in range(H):
            if m[y,x] in TUFT|BLOCK|COB|{73,75,76}:g[y*16:y*16+16,x*16:x*16+16]=False
    top=np.full(W*16,999)
    for x in range(W*16):
        c=g[:,x]
        if not c[-1] and not c[-6:].any():continue
        y=159
        while y>=0 and (c[y] or c[max(0,y-3):y+1].any()):y-=1
        top[x]=y+1
    # trunks stand in front of the ground: join the ground on both sides
    x=0;trees=[]
    while x<W:
        up=[y for y in range(H) if m[y,x] in TRUNK]
        if len(up)>=3 and up[0]<=3 and x not in range(W-7,W) and not (ROOM==1 and 88<=x<=95):
            x1=x
            while x1+1<W and sum(m[y,x1+1] in TRUNK for y in range(H))>=3:x1+=1
            a=top[x*16-2];b=top[min(W*16-1,x1*16+18)];n=(x1-x+1)*16;top[x*16-1:x*16+n+1]=np.linspace(a,b,n+2).round();trees.append((x,x1,int((a+b)/2),bool((m[:3]>16).any(0)[max(0,x-1):x1+2].any())));x=x1+1
        else:x+=1
    top[-6:]=top[-7]
    for _ in range(3):                      # narrow leftovers at the edges of walls belong to the lower side
        e=[0]+[i+1 for i in range(len(top)-1) if abs(int(top[i+1])-int(top[i]))>10]+[len(top)]
        for u,v in zip(e,e[1:]):
            if v-u<12:top[u:v]=max(top[u-1] if u else 0,top[v] if v<len(top) else 0)
    return top,trees
def pieces(top):
    "stretches of ground without a break, each as points; walls stay upright"
    out=[];x=0;W=len(top)
    while x<W:
        if top[x]==999:x+=1;continue
        a=x
        while x<W and top[x]!=999:x+=1
        t=top[a:x].astype(float);j=[0]+[i+1 for i in range(len(t)-1) if abs(t[i+1]-t[i])>10]+[len(t)];P=[]
        for u,v in zip(j,j[1:]):
            s=np.median(np.stack([np.pad(t[u:v],3,mode="edge")[k:k+v-u] for k in range(7)]),0) if v-u>6 else t[u:v];s=gaussian_filter1d(s,5,mode="nearest")
            q=list(range(0,v-u,6));q=q if q and v-u-q[-1]<4 else q+[v-u];P.append([(a+u+i,s[min(i,v-u-1)]) for i in q])
        out.append(P)
    return out
def tuft(c,x,y,R,k=1,cols=("8ED63B","5FB233"),ink="1F4A2A"):
    n=R.randint(3,5);p=skia.Path();w=9*k;x0=x-n*w/2;p.moveTo(x0,y+5)
    for i in range(n):
        h=R.uniform(18,40)*k;l=(i-(n-1)/2)*7*k+R.uniform(-4,4);p.quadTo(x0+i*w+w*.3,y-h*.5,x0+i*w+w*.5+l,y-h);p.quadTo(x0+i*w+w*.8,y-h*.4,x0+(i+1)*w,y+5)
    p.close();c.drawPath(p,fill(R.choice(cols)));c.drawPath(p,line(ink,3.6))
def flower(c,x,y0,R):
    f=R.choice(["FFFFFF","FFD84A","F27FA0"]);y=y0-R.uniform(26,40);c.drawLine(x,y0,x+3,y,line("1F4A2A",6));c.drawLine(x,y0,x+3,y,line("5FB233",3));fl=union([circle(x+3+math.cos(a)*8,y+math.sin(a)*8,6) for a in [j*1.2566 for j in range(5)]]+[circle(x+3,y,5)]);c.drawPath(fl,fill(f));c.drawPath(fl,line(INK,2.6));c.drawPath(circle(x+3,y,4),fill("F2A23A"))
def draw_ground(L,top,m):
    c=L.c;R=random.Random(7);Y=lambda y:TOP+y*K;ink=INK;m=m&127
    for P in pieces(top):
        xs=(P[0][0][0]*K,P[-1][-1][0]*K);body=skia.Path();body.moveTo(xs[0],VH+40);turf=[]
        for S_ in P:
            q=[(x*K,Y(y)) for x,y in S_];
            if q[0][1]<TOP+8:q=[(x,-60) for x,y in q]
            body.lineTo(*q[0]);[body.lineTo(*z) for z in q[1:]];turf.append(q)
        body.lineTo(xs[1],VH+40);body.close();L.shape(body,"B9773F")
        def dirt(d):
            for k,(dy,col) in enumerate(((150,"A96835"),(290,"97592E"),(450,"854C29"))):
                s=skia.Path();s.moveTo(xs[0]-20,VH+60);x=xs[0]-20
                while x<=xs[1]+120:
                    u=min(max(int(x/K),0),len(top)-1);t=top[u] if top[u]!=999 else 128;y=Y(max(20,gy[u]))+dy+math.sin(x*.011+k*2)*20+math.sin(x*.027+k)*9;s.lineTo(x,y);x+=24
                s.lineTo(xs[1]+140,VH+60);s.close();d.drawPath(s,fill(col))
            n=int((xs[1]-xs[0])*7/900)+3
            for i in range(int(n*3)):
                x=R.uniform(*xs);u=min(int(x/K),len(top)-1);y0=Y(top[u] if top[u]!=999 else 128);y=R.uniform(y0+95,VH+20) if y0+95<VH else 2000;r=R.uniform(9,30);b=smooth([(x+math.cos(a)*r*R.uniform(1.05,1.4),y+math.sin(a)*r*R.uniform(.6,.85)) for a in [j*math.pi/3.5 for j in range(7)]],True);co=R.choice([("D0A06A","B78450"),("C3B096","A6927A"),("9C6237","7F4C2A")]);d.drawPath(b,fill(co[1]));d.save();d.clipPath(b,doAntiAlias=True);h=skia.Path(b);h.offset(-r*.22,-r*.26);d.drawPath(h,fill(co[0]));d.restore();d.drawPath(b,line("5A331F",3))
            for i in range(n*3):
                x=R.uniform(*xs);y=R.uniform(400,VH);d.drawPath(smooth([(x,y),(x+14,y+5),(x+30,y+1)]),line("7A4526",3))
            # sides: light on the left, shade on the right
            for q,nq in zip(turf,turf[1:]+[None]):
                x=q[-1][0];lo=nq[0][1] if nq else VH+50
                if lo>q[-1][1]:d.drawRect(skia.Rect.MakeLTRB(x-26,q[-1][1],x+1,lo),fill("6E3F25",150))
                x=q[0][0];
                if q is turf[0] or turf[turf.index(q)-1][-1][1]>q[0][1]:d.drawRect(skia.Rect.MakeLTRB(x,q[0][1],x+13,VH if q is turf[0] else turf[turf.index(q)-1][-1][1]),fill("DDA066",190))
        gy=gaussian_filter1d(np.where(top==999,128,top).astype(float),14)
        L.inside(body,dirt);c.drawPath(body,line(ink,6))
        for q in turf:
            if q[0][1]<0:continue
            x0,x1=q[0][0]-9,q[-1][0]+9;T=[(x0,q[0][1]+2)]+q[1:-1]+[(x1,q[-1][1]+2)];yy=lambda x:np.interp(x,[a for a,b in T],[b for a,b in T])
            def band(d0,ov,step):
                p=skia.Path();p.moveTo(T[0][0],T[0][1]+16);p.quadTo(T[0][0],T[0][1]-6,T[0][0]+14,T[0][1]-6)
                for a,b in T[1:-1]:p.lineTo(a,b-6)
                p.lineTo(x1-14,T[-1][1]-6);p.quadTo(x1,T[-1][1]-6,x1,T[-1][1]+16);x=x1
                while x>x0+1:
                    w=min(step*R.uniform(.7,1.35),x-x0);
                    if x-x0-w<step*.5:w=x-x0
                    h=d0+R.uniform(0,ov);p.cubicTo(x-w*.05,yy(x-w*.2)+h,x-w*.95,yy(x-w*.8)+h,x-w,yy(x-w)+d0*.45);x-=w
                p.close();return p
            s=band(56,26,40);sh=skia.Path(s);c.save();c.clipPath(body,doAntiAlias=True);sh.offset(0,13);c.drawPath(sh,fill("5E3520",150));c.restore()
            L.shape(s,"4FA32F")
            L.inside(s,lambda d:(d.drawPath(band(30,14,34),fill("7CCB35")),d.drawPath(smooth([(a,b+3) for a,b in T]),line("B9EC52",11))));c.drawPath(s,line("1F4A2A",5))
            x=q[0][0]+30
            while x<q[-1][0]-20:
                if R.random()<.55:tuft(c,x,yy(x)-3,R,R.uniform(.55,.8))
                if R.random()<.13:
                    flower(c,x,yy(x),R)
                x+=R.uniform(34,95)
def trunk(L,x0,x1,yb,crown,R):
    "a tree on the path: trunk as wide as in the game"
    c=L.c;X0=x0*96+6;X1=(x1+1)*96-6;X=(X0+X1)/2;w=X1-X0;y=TOP+yb*K;ink=INK
    p=smooth([(X0-46,y+18),(X0-8,y-34),(X0+3,y-190),(X0+2,300),(X0-14,-80),(X1+14,-80),(X1-2,300),(X1-3,y-190),(X1+8,y-34),(X1+46,y+18),(X1-6,y+8),(X+8,y+20),(X0+8,y+8)],True);L.shape(p,"8A5A3A")
    def bark(d):
        s=smooth([(X+w*.16,-90),(X+w*.12,250),(X+w*.2,y-200),(X+w*.2,y+30)]);s.lineTo(X1+80,y+30);s.lineTo(X1+80,-90);s.close();d.drawPath(s,fill("6E4530"));s=smooth([(X0-30,y+18),(X0+12,y-30),(X0+18,y-200),(X0+16,280),(X0+2,-90)]);d.drawPath(s,line("AD7A50",17))
        for i in range(int(w/7)+9):
            a=R.uniform(X0+8,X1-8);b=R.uniform(150,y-60);h=R.uniform(40,120);d.drawPath(smooth([(a,b),(a+R.uniform(-6,6),b+h*.5),(a+R.uniform(-3,3),b+h)]),line("4A2D22",4))
        for i in range(1+(w>100)):
            a=X+R.uniform(-.2,.2)*w;b=R.uniform(480,720)+i*60;d.drawPath(circle(a,b,15,24),fill("4A2D22"));d.drawPath(circle(a+3,b+3,8,15),fill("2F1C18"))
        for i in range(3):d.drawPath(blob(X0+R.uniform(0,12),y-R.uniform(30,190),15,21,6,R),fill("6FA83C"))
    L.inside(p,bark);c.drawPath(p,line(ink,6))
    if not crown:return
    for s in(-1,1):
        q=smooth([(X+s*w*.38,452),(X+s*(w*.5+40),384),(X+s*(w*.5+104),318),(X+s*(w*.5+112),270),(X+s*(w*.5+48),296),(X+s*w*.35,350)],True);L.shape(q,"7B4E33",ink,6)
    W=w*.5+240;b=union([blob(X,150,W,190,13,R),blob(X-W*.55,235,W*.42,95,9,R),blob(X+W*.55,228,W*.42,100,9,R)]);L.shape(b,"3F8F3C")
    def leaf(d):
        for a,e,u,v in((-.5,205,.38,72),(.5,195,.36,74),(0,120,.55,105)):d.drawPath(blob(X+W*a-16,e-24,W*u,v,10,R),fill("5DB043"))
        for a,e,u,v in((-.56,168,.2,34),(.4,150,.18,34),(-.12,62,.3,42)):d.drawPath(blob(X+W*a-12,e-10,W*u,v,8,R),fill("8ED04F"))
        for i in range(int(W/9)):
            a=X+R.uniform(-.95,.95)*W;e=R.uniform(0,320);k=R.uniform(9,15);d.drawPath(smooth([(a-k,e),(a-k*.35,e+k*.6),(a+k*.35,e),(a+k,e+k*.55)]),line("2B6B31",4))
    L.inside(b,leaf);c.drawPath(b,line("1B3B26",6))
def stone_block(c,x,y):
    r=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x+2,y+2,x+94,y+94),9,9);c.drawPath(r,fill("B7BBC2"));c.save();c.clipPath(r,doAntiAlias=True)
    c.drawPath(poly([(x,y),(x+96,y),(x+76,y+18),(x+18,y+18),(x+18,y+76),(x,y+96)]),fill("E6E8EA"));c.drawPath(poly([(x+96,y+96),(x+96,y),(x+76,y+20),(x+76,y+76),(x+20,y+76),(x,y+96)]),fill("868B98"));c.restore()
    q=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x+34,y+34,x+62,y+62),5,5);c.drawPath(q,fill("8D92A0"));c.drawPath(poly([(x+38,y+58),(x+58,y+58),(x+58,y+38)]),fill("CDD0D5"));c.drawPath(q,line("4B4E5C",3.5));c.drawPath(r,line(INK,5))
def cobbles(c,x,y,w,h):
    R=random.Random(x*7+y);r=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x+2,y+2,x+w-2,y+h-2),12,12);c.drawPath(r,fill("5B4324"));rows=int(h/32)
    c.save();c.clipPath(r,doAntiAlias=True)
    for j in range(rows):
        a=x-(18 if j&1 else 0)
        while a<x+w:
            q=R.uniform(36,56);b=skia.Path().addRoundRect(skia.Rect.MakeLTRB(a+3,y+j*32+3,a+q-2,y+j*32+31),12,12);co=R.choice([("E0B64B","BC8D32"),("D3A33E","AB7B2B"),("C7B35A","9C8A3C")]);c.drawPath(b,fill(co[1]));c.save();c.clipPath(b,doAntiAlias=True);t=skia.Path(b);t.offset(-4,-7);c.drawPath(t,fill(co[0]));c.restore();a+=q
    c.restore();c.drawPath(r,line(INK,5))
def door(c,x,y,w,h):
    r=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x-14,y-18,x+w+14,y+h+4),20,20);c.drawPath(r,fill("A7A9B0"));c.drawPath(r,line(INK,6));q=skia.Path().addRoundRect(skia.Rect.MakeLTRB(x+10,y+12,x+w-10,y+h+4),12,12);c.drawPath(q,fill("6C7280"));c.save();c.clipPath(q,doAntiAlias=True);c.drawRect(skia.Rect.MakeLTRB(x,y,x+w*.4,y+h+9),fill("858C99"));[c.drawRect(skia.Rect.MakeLTRB(x,y+h*k,x+w,y+h*k+16),fill("4A4F5C")) for k in(.2,.78)];c.restore();c.drawPath(q,line(INK,5))
    X=x+w*.56;Y=y+h*.5;k=skia.Path().addRoundRect(skia.Rect.MakeLTRB(X-26,Y-40,X+26,Y+44),10,10);c.drawPath(k,fill("E8A640"));c.drawPath(k,line(INK,4.5));c.drawPath(union([circle(X,Y-10,11),poly([(X-6,Y-8),(X+6,Y-8),(X+10,Y+26),(X-10,Y+26)])]),fill("1E1418"))
def build(m):
    L=Layer(m.shape[1]*96);R=random.Random(5);top,trees=profile(m);print("trees",trees,"pieces",[(p[0][0][0],p[-1][-1][0],len(p)) for p in pieces(top)])
    for a,b,y,cr in trees:trunk(L,a,b,y,cr,R)
    M=m&127
    for y in range(10):
        x=0
        while x<M.shape[1]:
            v=M[y,x]
            if DRAWBLOCKS and v in COB and v in(29,110):
                if y==0 or M[y-1,x]!=v:
                    n=1
                    while y+n<10 and M[y+n,x]==v:n+=1
                    cobbles(L.c,x*96,TOP+y*96,192,n*96+8)
            elif DRAWBLOCKS and v in BLOCK:stone_block(L.c,x*96,TOP+y*96)
            x+=1
    draw_ground(L,top,m)
    dy,dx=np.argwhere(M==96)[0];door(L.c,int(dx)*96,TOP+int(dy)*96,192,288);return L,top
if __name__=="__main__":
    m=np.frombuffer(lev.mapof(0,1),"u1").reshape(-1,10).T;L,top=build(m);np.save("../hd/L_level.npy",L.a);np.save("../hd/top.npy",top)
    o=Layer(L.w);o.c.clear(C("93D1EE"));o.c.drawImage(L.image(),0,0);h=o.w//4;S_=np.concatenate([o.a[::3,i*h:(i+1)*h:3] for i in range(4)]);skia.Image.fromarray(S_.copy()).save("../hd/lv.png",skia.kPNG)
