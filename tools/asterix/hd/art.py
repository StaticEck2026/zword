"""New scenery for the forest, drawn from scratch with shapes: flat colours, clean ink lines."""
import skia,math,random,numpy as np
K=6;VW,VH=1920,1080;TOP=120              # the room is 160 dots high and starts below the display strip
C=lambda h,a=255:skia.Color(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),a)
INK="2A1B22"
def fill(c,a=255):return skia.Paint(Color=C(c,a),AntiAlias=True)
def line(c,w,a=255):return skia.Paint(Color=C(c,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap)
class Layer:
    def __init__(s,w,h=VH):s.w,s.h=w,h;s.a=np.zeros((h,w,4),"u1");s.s=skia.Surface(s.a);s.c=s.s.getCanvas()
    def image(s):return skia.Image.fromarray(s.a,copy=False)
    def shape(s,p,c,ink=None,w=4):
        s.c.drawPath(p,fill(c))
        if ink:s.c.drawPath(p,line(ink,w))
    def inside(s,p,f):
        s.c.save();s.c.clipPath(p,doAntiAlias=True);f(s.c);s.c.restore()
def smooth(P,closed=False):
    "a round line through the points"
    p=skia.Path();n=len(P);p.moveTo(*P[0])
    for i in range(n if closed else n-1):
        a,b,c,d=(P[(i+k)%n] if closed else P[min(max(i+k,0),n-1)] for k in(-1,0,1,2))
        p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    if closed:p.close()
    return p
def poly(P):p=skia.Path();p.moveTo(*P[0]);[p.lineTo(*q) for q in P[1:]];p.close();return p
def union(ps):
    b=skia.OpBuilder();[b.add(p,skia.kUnion_PathOp) for p in ps];r=b.resolve();return r
def circle(x,y,r,ry=None):p=skia.Path();p.addOval(skia.Rect.MakeLTRB(x-r,y-(ry or r),x+r,y+(ry or r)));return p
def blob(x,y,rx,ry,n,R,k=.36):
    "a leafy or cloudy lump: circles round an oval"
    ps=[circle(x,y,rx*.86,ry*.86)]
    for i in range(n):
        a=2*math.pi*(i+R.uniform(-.25,.25))/n;q=R.uniform(.8,1.15)*k*min(rx,ry)*1.25;ps.append(circle(x+math.cos(a)*(rx-q*.45),y+math.sin(a)*(ry-q*.45),q))
    return union(ps)
def hills(w,base,amp,step,R,h=VH):
    P=[(-step*2,h+50),(-step*2,base)]
    x=-step;up=1
    while x<w+step*2:P.append((x,base-amp*(R.uniform(.35,1) if up else R.uniform(-.1,.25))));x+=step*R.uniform(.7,1.3);up^=1
    top=P[1:]+[(w+step*2,base)];p=smooth(top);p.lineTo(w+step*2,h+50);p.lineTo(-step*2,h+50);p.close();return p,top
def yat(top,x):
    for a,b in zip(top,top[1:]):
        if a[0]<=x<=b[0]:t=(x-a[0])/(b[0]-a[0]+1e-9);t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t
    return top[-1][1]
# ---------------------------------------------------------------- the layers behind the level
def sky():
    L=Layer(VW);c=L.c;B=["3E9BD6","55ADE0","72BFE8","93D1EE","B4E1F1","D3EDEF","EDF3E2","FBEFCB"]
    c.clear(C(B[0]));R=random.Random(4)
    for i,b in enumerate(B[1:]):
        y=70+i*88;P=[(x,y+math.sin(x/VW*math.pi*2+i*1.3)*16+R.uniform(-7,7)) for x in range(-160,VW+321,160)];p=smooth(P);p.lineTo(VW+400,VH);p.lineTo(-200,VH);p.close();c.drawPath(p,fill(b))
    x,y=1450,250
    for i in range(14):
        a=2*math.pi*i/14+.1;d=.095;c.drawPath(poly([(x,y),(x+1500*math.cos(a-d),y+1500*math.sin(a-d)),(x+1500*math.cos(a+d),y+1500*math.sin(a+d))]),fill("FFF6D8",42))
    c.drawPath(circle(x,y,128),fill("FFF3C4",110));c.drawPath(circle(x,y,98),fill("FFF0B0",190));c.drawPath(circle(x,y,74),fill("FFFBE8"));return L
def cloud(L,x,y,w,R,big=1):
    h=w*.3;ps=[]
    n=7 if big else 5
    for i in range(n):
        t=(i+.5)/n*2-1;r=h*(1-.62*t*t)*R.uniform(.75,1.05);ps.append(circle(x+t*w*.42,y-r*.42,r*.72))
    ps.append(skia.Path().addRoundRect(skia.Rect.MakeLTRB(x-w*.5,y-h*.2,x+w*.5,y+h*.22),h*.21,h*.21));p=union(ps)
    L.shape(p,"FFFFFF")
    def sh(c):
        q=skia.Path(p);q.offset(-w*.02,-h*.24);d=skia.Op(p,q,skia.kDifference_PathOp);c.drawPath(d,fill("CFE4F2"));q=skia.Path(p);q.offset(-w*.01,-h*.1);c.drawPath(skia.Op(p,q,skia.kDifference_PathOp),fill("AFCFE6"))
    L.inside(p,sh);L.c.drawPath(p,line("6FA5C9",3.5))
def clouds(w):
    L=Layer(w);R=random.Random(9);x=120
    while x<w-250:
        q=R.uniform(300,560);cloud(L,x+q/2,R.uniform(200,430),q,R);x+=q*R.uniform(1.05,1.6)
    x=40
    while x<w-200:
        q=R.uniform(120,230);cloud(L,x+q/2,R.uniform(470,560),q,R,0);x+=q*R.uniform(1.3,2.4)
    return L
def coast(w):
    "far away: blue hills, the sea with a ship, an aqueduct"
    L=Layer(w);R=random.Random(3);c=L.c
    p,t=hills(w,560,150,260,R);L.shape(p,"9CC6DC","7DAECB",3)
    p,t=hills(w,610,110,330,R);L.shape(p,"84B8CF","669FBD",3)
    # sea
    sea=skia.Path();sea.addRect(skia.Rect.MakeLTRB(0,628,w,VH));L.shape(sea,"4FA3C7")
    for i in range(150):x=R.uniform(0,w);y=R.uniform(640,720);q=R.uniform(18,70);c.drawLine(x,y,x+q,y,line("9ED6E6",3.5))
    c.drawLine(0,628,w,628,line("3C86AC",3))
    for sx in(int(w*.33),int(w*.8)):
        L.shape(poly([(sx-58,650),(sx+62,650),(sx+44,672),(sx-40,672)]),"8A5A3C","3D3A4A",3);c.drawLine(sx,650,sx,572,line("3D3A4A",4))
        s=smooth([(sx-40,582),(sx,576),(sx+42,582),(sx+48,612),(sx+40,640),(sx,634),(sx-38,640),(sx-32,612)],True);L.shape(s,"FBF3E0","3D3A4A",3)
        L.inside(s,lambda q:[q.drawRect(skia.Rect.MakeLTRB(sx+d,560,sx+d+13,660),fill("D9614C")) for d in(-34,-8,18)])
    # aqueduct
    ax=int(w*.52);n=9;aw=74
    a=skia.Path();a.addRect(skia.Rect.MakeLTRB(ax,520,ax+n*aw,760));hs=[]
    for i in range(n):
        for y,h in((586,170),(540,30)):
            r=aw*.31;hs.append(skia.Path().addRect(skia.Rect.MakeLTRB(ax+i*aw+aw/2-r,y+r,ax+i*aw+aw/2+r,y+h)));hs.append(circle(ax+i*aw+aw/2,y+r,r))
    a=skia.Op(a,union(hs),skia.kDifference_PathOp);L.shape(a,"D9CDB4","8E8C93",3);L.inside(a,lambda q:q.drawRect(skia.Rect.MakeLTRB(ax,520,ax+n*aw,529),fill("F0E7D2")))
    p,t=hills(w,742,62,300,R);L.shape(p,"7DBB9B","5A9A83",3.5)
    for i in range(int(w/38)):
        x=R.uniform(0,w);y=yat(t,x)+R.uniform(-4,16);r=R.uniform(10,22);L.shape(blob(x,y,r*1.2,r,6,R),"6AAB8C","4C8B76",3)
    return L
def hut(L,x,y,k,R):
    c=L.c;w=62*k;h=34*k
    wall=skia.Path();wall.addRoundRect(skia.Rect.MakeLTRB(x-w*.78,y-h,x+w*.78,y+4),4,4);L.shape(wall,"EBD9B4","51424A",3)
    L.inside(wall,lambda q:q.drawRect(skia.Rect.MakeLTRB(x+w*.35,y-h,x+w,y+9),fill("CDB48A")))
    d=skia.Path();d.addRoundRect(skia.Rect.MakeLTRB(x-11*k,y-24*k,x+9*k,y+4),9*k,9*k);L.shape(d,"6B4A35","51424A",3)
    r=smooth([(x-w*1.08,y-h*.86),(x-w*.62,y-h*1.75),(x-5*k,y-h*3.0),(x+5*k,y-h*3.0),(x+w*.62,y-h*1.75),(x+w*1.08,y-h*.86),(x+w*.5,y-h*.64),(x,y-h*.58),(x-w*.5,y-h*.64)],True)
    L.shape(r,"DDAE4E","51424A",3.5)
    def th(q):
        m=smooth([(x+w*.1,y-h*3.2),(x+w*.3,y-h*1.8),(x+w*.42,y-h*.5)]);m.lineTo(x+w*1.3,y-h*.4);m.lineTo(x+w*1.3,y-h*3.2);m.close();q.drawPath(m,fill("BE8A36"))
        for i in range(9):t=(i+.5)/9*2-1;q.drawLine(x+t*w*.12,y-h*2.7,x+t*w*.95,y-h*.8,line("A87629",2.5))
    L.inside(r,th);L.c.drawPath(r,line("51424A",3.5))
def bigtree(L,x,y,h,w,R,cols,ink,iw=4,trunk=None,tc=("7A5236","5E3D2B")):
    "a broad tree standing at x, y"
    c=L.c;t=trunk or h*.09
    p=smooth([(x-t*1.5,y+6),(x-t*.72,y-h*.1),(x-t*.55,y-h*.42),(x-t*.9,y-h*.62),(x+t*.9,y-h*.62),(x+t*.55,y-h*.42),(x+t*.72,y-h*.1),(x+t*1.5,y+6)],True);L.shape(p,tc[0]);L.inside(p,lambda q:q.drawRect(skia.Rect.MakeLTRB(x+t*.12,y-h,x+t*2,y+9),fill(tc[1])));c.drawPath(p,line(ink,iw))
    b=blob(x,y-h*.7,w*.5,h*.31,11,R);L.shape(b,cols[0])
    def f(q):
        for k in range(3):
            q.drawPath(blob(x-w*(.16-.17*k)+R.uniform(-9,9),y-h*(.8-.03*k),w*.2,h*.13,8,R),fill(cols[1]))
        q.drawPath(blob(x-w*.2,y-h*.88,w*.14,h*.075,7,R),fill(cols[2]))
        for k in range(int(w/16)):
            a=R.uniform(-.42,.42)*w;e=R.uniform(.5,.93)*h;s=R.uniform(6,12)*iw/4;q.drawPath(smooth([(x+a-s,y-e),(x+a-s*.3,y-e+s*.6),(x+a+s*.3,y-e),(x+a+s,y-e+s*.5)]),line(cols[3],iw*.75))
    L.inside(b,f);c.drawPath(b,line(ink,iw))
def pine(L,x,y,h,w,cols,ink,iw=4):
    c=L.c;c.drawRect(skia.Rect.MakeLTRB(x-w*.07,y-h*.2,x+w*.07,y+6),fill("5E4030"));n=4
    for i in range(n):
        yb=y-h*.12-i*h*.2;ww=w*(.5-.09*i);yt=yb-h*.36
        p=smooth([(x-ww,yb),(x-ww*.5,yb-h*.1),(x-3,yt),(x+3,yt),(x+ww*.5,yb-h*.1),(x+ww,yb),(x+ww*.5,yb+h*.02),(x,yb-h*.012),(x-ww*.5,yb+h*.02)],True);L.shape(p,cols[0]);L.inside(p,lambda q:q.drawPath(poly([(x-ww*1.1,yb+9),(x-ww*.2,yb+9),(x+w*.02,yt),(x-9,yt-9),(x-ww*1.1,yt)]),fill(cols[1])));c.drawPath(p,line(ink,iw))
def menhir(L,x,y,h,R,ink,cols=("B9BCBF","91979F","D9DADA"),iw=4):
    w=h*.42;p=smooth([(x-w*.5,y+6),(x-w*.58,y-h*.3),(x-w*.42,y-h*.72),(x-w*.08,y-h),(x+w*.2,y-h*.95),(x+w*.46,y-h*.6),(x+w*.56,y-h*.25),(x+w*.5,y+6)],True);L.shape(p,cols[0])
    def f(q):
        q.drawPath(smooth([(x+w*.05,y-h*1.1),(x+w*.2,y-h*.6),(x+w*.12,y-h*.2),(x+w*.2,y+20)]+[(x+w,y+20),(x+w,y-h)],True),fill(cols[1]));q.drawPath(smooth([(x-w*.4,y-h*.3),(x-w*.3,y-h*.66),(x-w*.12,y-h*.86)]),line(cols[2],iw*1.6));q.drawPath(smooth([(x-w*.1,y-h*.42),(x+w*.02,y-h*.34),(x-w*.04,y-h*.2)]),line(ink,iw*.6))
    L.inside(p,f);L.c.drawPath(p,line(ink,iw))
SMOKE=[]
def village(w):
    "green hills with fields, a village behind its fence, standing stones"
    L=Layer(w);R=random.Random(12);c=L.c;ink="4A5548"
    p,t=hills(w,800,120,420,R);L.shape(p,"A5CF78",ink,4)
    def fields(q):
        for i in range(int(w/210)):
            x=i*210+R.uniform(-60,60);y=yat(t,x)+R.uniform(28,60);ww=R.uniform(90,150);k=R.uniform(26,50);f=smooth([(x-ww,y+k*.4),(x-ww*.3,y-k*.35),(x+ww*.7,y-k*.1),(x+ww,y+k*.8),(x,y+k)],True);col=R.choice(["E3CF6E","C3DB7C","8DBE66","DDBF5C"]);q.drawPath(f,fill(col));q.save();q.clipPath(f,doAntiAlias=True)
            for j in range(12):q.drawLine(x-ww+j*ww/5,y-k,x-ww+j*ww/5+40,y+k,line("7FA457",2.5,130))
            q.restore();q.drawPath(f,line("6D8F4C",3))
        s=skia.Path(p);s.offset(0,150);q.drawPath(s,fill("8FC06B"))
    L.inside(p,fields);c.drawPath(p,line(ink,4))
    for i in range(int(w/60)):
        x=R.uniform(0,w);y=yat(t,x)+R.uniform(0,18);r=R.uniform(12,26);L.shape(blob(x,y,r*1.15,r,7,R),R.choice(["6FA957","5F9A50","7DB65E"]),ink,3)
    for vx in(int(w*.2),int(w*.68)):
        y0=min(yat(t,vx+d) for d in(-150,0,150))+34
        g=smooth([(vx-420,y0+130),(vx-300,y0+14),(vx,y0-14),(vx+300,y0+14),(vx+420,y0+130)]);g.close();L.shape(g,"B5D883")
        for dx,dy,k in((-190,-8,1.0),(170,-12,1.08),(-60,-20,1.25),(70,6,1.0),(-250,26,1.12),(240,22,1.1)):
            hut(L,vx+dx,y0+dy,k,R)
            if abs(dx) in(60,170):SMOKE.append((vx+dx+4,y0+dy-104*k))
        for i in range(-24,25):
            x=vx+i*14.5;y=y0+46+abs(i)*.5;hh=44+(i*7%5);s=poly([(x-6.5,y),(x-6.5,y-hh),(x,y-hh-13),(x+6.5,y-hh),(x+6.5,y)]);L.shape(s,"A9764A" if i%2 else "9A6840","51424A",2.6)
        c.drawLine(vx-356,y0+20,vx+356,y0+20,line("51424A",9));c.drawLine(vx-356,y0+20,vx+356,y0+20,line("7D5434",4.5))
        for s in(-1,1):bigtree(L,vx+s*400,y0+60,190,150,R,("5E9A4C","79B658","97CC68","477B3E"),ink,3.5)
    for mx in(int(w*.42),int(w*.47),int(w*.9)):
        for i in range(5):x=mx+i*66+R.uniform(-9,9);menhir(L,x,yat(t,x)+30,R.uniform(52,96),R,"545A66",iw=3.2)
    return L
def woods(w):
    "the edge of the forest"
    L=Layer(w);R=random.Random(21);ink="24423A"
    G=[("3E8450","559F57","79BC62","2C6341"),("377A56","4C9660","6DB06A","275B44"),("4A8D4A","63A852","8AC25F","356B3B")]
    p,t=hills(w,898,44,300,R)
    x=-60;k=0
    while x<w+100:
        gap=k%7==5
        if R.random()<.3:pine(L,x,yat(t,x)+20,R.uniform(300,420),R.uniform(150,190),("2F6E58","43896A"),ink)
        else:h=R.uniform(270,400);bigtree(L,x,yat(t,x)+20,h,h*R.uniform(.72,.95),R,G[k%3],ink,4.2)
        x+=R.uniform(120,190)+(R.uniform(240,420) if gap else 0);k+=1
    L.shape(p,"4F9A50",ink,4.2);L.inside(p,lambda q:q.drawPath((lambda s:(s.offset(0,26),s)[1])(skia.Path(p)),fill("3F8747")))
    for i in range(int(w/75)):
        x=R.uniform(0,w);y=yat(t,x)+R.uniform(8,34);r=R.uniform(22,46);b=blob(x,y,r*1.4,r,8,R);L.shape(b,R.choice(["3A8148","468F4B","327650"]));L.inside(b,lambda q:q.drawPath(blob(x-r*.3,y-r*.4,r*.8,r*.42,6,R),fill("5BA753")));L.c.drawPath(b,line(ink,4))
    return L
def thicket(w):
    "close bushes, ferns and stones just behind the path"
    L=Layer(w);R=random.Random(33);ink="1C332E";c=L.c;x=-50
    while x<w+60:
        y=1010+R.uniform(-12,26);m=R.random()
        if m<.12:menhir(L,x+50,y+30,R.uniform(130,210),R,ink,("8FA3A0","6C817F","B4C4BE"));x+=120
        elif m<.42:
            n=9;h=R.uniform(80,140)
            for i in range(n):
                a=math.pi*(.12+.76*i/(n-1));q=[(x+60+math.cos(a)*h*s*1.05,y+20-math.sin(a)*h*s+(s*s*abs(math.cos(a))*h*.5)) for s in(0,.35,.7,1)];c.drawPath(smooth(q),line(ink,17));c.drawPath(smooth(q),line(R.choice(["3F8A54","4C9A58"]),9))
            x+=h*1.1
        else:
            r=R.uniform(50,96);b=blob(x+r,y+18,r*1.35,r,10,R);L.shape(b,R.choice(["2B6B4A","2F7450","27624A"]));L.inside(b,lambda q:(q.drawPath(blob(x+r*.7,y-r*.35,r*.7,r*.36,7,R),fill("3F8A56")),q.drawPath(blob(x+r*.55,y-r*.52,r*.34,r*.17,6,R),fill("5AA562"))));c.drawPath(b,line(ink,5));x+=r*1.9
        x+=R.choice([0,0,30,150,260])
    return L
