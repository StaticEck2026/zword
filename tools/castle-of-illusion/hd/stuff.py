"""Things one can pick up and throw, one kind for every world; four pictures each."""
def fill_stuff(E):
    globals().update(E)
    for n,f in(("boulder",boulder),("ball",ball),("cupcake",cupcake),("draught",draught),("screw",screw),("castlestone",castlestone)):block(n,[f(v) for v in range(4)])
def block(n,q):
    while len(L.ALL)%4:L.ALL.append(np.zeros((1,1,4),"u1"))
    L.IDX["#"+n]=len(L.ALL);L.ALL+=q;L.BLOCKS[n]=q
def disc(l,cols,cuts,r=7.7,cx=7.5,cy=7.5):
    Y,X=np.mgrid[:16,:16];d=np.hypot(X-cx,Y-cy);m=d<r;o=g.colour(l+(BAY[Y%4,X%4]-.5)*.16,m,cols,cuts,None);return o,m
def ball(v):
    Y,X=np.mgrid[:16,:16];x,y=(X-7.5)/7.7,(Y-7.5)/7.7;z=np.sqrt(np.clip(1-x*x-y*y,0,1));l=.30-x*.35-y*.42+z*.38;a=v*.0
    o,m=disc(l,["000055","0000AA","5555FF","55AAFF","AAFFFF"],(.10,.34,.62,.88));s=abs(y*.8+x*.35+.05)<.20;q=g.colour(l+(BAY[Y%4,X%4]-.5)*.16,m&s,["AA0000","FF0055","FF5555","FFAAAA","FFFFFF"],(.10,.34,.62,.88),None);o[m&s]=q[m&s]
    e=m&~binary_erosion(m);o[e]=[*H("000055"),255];o[3:5,4:6]=[*H("FFFFFF"),255];o[5,4]=[*H("AAFFFF"),255];return o
def cupcake(v):
    a=np.zeros((16,16,4),"u1");r=G(40+v);Y,X=np.mgrid[:16,:16];t=((X-7.5)/7.6)**2+((Y-7.2)/6.2)**2<1;t&=Y<9;l=.75-(X-7.5)*.045-(Y-4)*.07+noise((16,16),r,1.)*.12;o=g.colour(l,t,["550000","AA5500","FFAA00","FFFF55","FFFFFF"],(.08,.34,.60,.90),None);a[t]=o[t]
    for i in range(16):
        y=8+(i%3!=1);a[7:y,i][t[7:y,i]]=[*H("FFAA55"),255]
    for y in range(9,16):
        q=6.6-(y-9)*.35
        for x in range(16):
            if abs(x-7.5)<q:k=int((x-7.5)/q*4+8)%2;a[y,x]=[*H(("00AA55" if x<11 else "005555") if k else ("FFFFFF" if x<10 else "AAAAFF")),255]
    for (x,y,c) in((7,0,"FF5555"),(8,0,"FFFFFF"),(6,1,"AA0000"),(7,1,"FF0000"),(8,1,"FF5555"),(9,1,"AA0000"),(7,2,"AA0000"),(8,2,"AA0000")):a[y,x]=[*H(c),255]
    for c in("FF55AA","55FFFF","FFFFFF","AA55FF"):
        for _ in range(2):
            x,y=int(r.integers(2,14)),int(r.integers(3,8))
            if t[y,x]:a[y,x]=[*H(c),255]
    return a
def draught(v):
    Y,X=np.mgrid[:16,:16];d=np.hypot(X-7.5,Y-7.5);l=.62-(X-7.5)*.04-(Y-7.5)*.05;o,m=disc(l,["550000","AA0000","FF5555","FFAA55","FFFFAA"],(.2,.45,.75,1.0));k=(d>5.3)&(d<6.4);o[k]=[*H("FFFFAA"),255];k=(d>4.4)&(d<=5.3);o[k]=[*H("AA0000"),255]
    k=d<=4.4;q=g.colour(l+.25,k,["AA5500","FFAA55","FFFFAA","FFFFFF"],(.45,.7,1.),None);o[k]=q[k]
    for y,x in((5,5),(5,9),(9,5),(9,9)):o[y:y+2,x:x+2]=[*H("550000"),255];o[y,x]=[*H("000000"),255]
    e=m&~binary_erosion(m);o[e]=[*H("550000"),255];e=(d>6.4)&m&(X+Y<11);o[e&(d<7.2)]=[*H("FF5555"),255];return o
def screw(v):
    a=np.zeros((16,16,4),"u1");Y,X=np.mgrid[:16,:16];m=((X-7.5)/7.6)**2+((Y-7.6)/7.4)**2<1;m&=Y<8;l=.85-(X-7.5)*.06-abs(Y-2)*.06;o=g.colour(l+(BAY[Y%4,X%4]-.5)*.16,m,["000000","555555","AAAAAA","FFFFFF"],(.35,.6,.88),None);a[m]=o[m]
    a[0:5,7:9]=[*H("000000"),255];a[1:5,6]=[*H("555555"),255];a[7,1:15]=[*H("555555"),255];a[8,2:14]=[*H("000055"),255]
    for y in range(9,16):
        h=4 if (y%2) else 5
        for x in range(8-h,8+h):u=(x-7.5)/h;a[y,x]=[*H(("FFFFFF" if u<-.4 else "AAAAAA" if u<.3 else "555555") if y%2 else ("AAAAAA" if u<-.4 else "555555" if u<.4 else "000000")),255]
    return a
def castlestone(v):
    r=G(80+v);Y,X=np.mgrid[:16,:16];n=noise((16,16),r,1.6);x,y=abs(X-7.5),abs(Y-7.5);m=(x<7.8)&(y<7.8)&(x+y<13.6+n*.5);l=.60-(X-7.5)*.035-(Y-7.5)*.045+noise((16,16),r,1.)*.12;l-=.35*(np.minimum(8-x,8-y)<1.6)*(X+Y>14);l+=.18*(np.minimum(8-x,8-y)<1.6)*(X+Y<=14)
    c=abs((X-5-v)+np.sin(Y*.9+v)*1.4-(Y-4)*.5)<.6;l=np.where(c&(Y>3)&(Y<11),.1,l);o=g.colour(l+(BAY[Y%4,X%4]-.5)*.16,m,["000000","555555","AAAAAA","AAAAAA","FFFFFF"],(.12,.36,.60,.80),None);e=m&~binary_erosion(m)&(X+Y>15);o[e]=[*H("000055"),255];return o
def boulder(v):
    q=G(70+v);s=g.stone(17,16,q,("555500","AAAA55","FFFFAA","FFFFAA","FFFFFF"));h,w=16,16;Y,X=np.mgrid[:16,:16];n=noise((16,16),q,1.4);d=np.hypot((X-7.6)/7.9,(Y-7.8)/7.6)+n*.05;m=d<1
    l=.70-((X-7.5)*.5+(Y-7.5)*.85)/13.+noise((16,16),q,1.)*.09;P=q.uniform(1,15,(9,2));D=np.sqrt(((np.stack([X,Y],-1)[:,:,None]-P)**2).sum(-1));D.sort(2);l-=.30*(D[...,1]-D[...,0]<1.1)
    o=g.colour(l+(BAY[Y%4,X%4]-.5)*.18,m,["550000","555500","AAAA55","FFFFAA","FFFFFF"],(.06,.30,.55,.86),None);e=m&~binary_erosion(m);o[e&(l<.5)]=[*H("550000"),255];o[e&(l>=.5)]=[*H("AAAA55"),255]
    for x in range(16):
        y=np.flatnonzero(m[:,x])
        if len(y) and n[3,x]>.1:o[y[0],x]=[*H("AAFF00"),255];o[min(15,y[0]+1),x]=[*H("55AA00"),255]
    return o
