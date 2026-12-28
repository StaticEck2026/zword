"""What is round the ice: glass, near boards, benches, steps; and where the people sit."""
from rink import *
from PIL import Image,ImageDraw
from bowl import Bowl
def poly(pts):
    im=Image.new("1",(W,H));ImageDraw.Draw(im).polygon(pts,fill=1);return np.array(im)
def line(*pts):
    im=Image.new("1",(W,H));ImageDraw.Draw(im).line(pts,fill=1);return np.array(im)
def goal(o,x,y,flip):
    "the net: the frame in red, the mesh in white strings"
    f=(lambda p:[(831-a,b) for a,b in p]) if flip else (lambda p:p);X=831-x if flip else x
    F1,F0,N1,N0=(98,114),(98,133),(87,139),(87,162);s=lambda m,c:o.__setitem__(m,N[c])
    inn=poly(f([F1,F0,(88,133),(88,137)]));s(inn,"net_k");s(inn&((X+y)%3==0),"net_d")
    top=poly(f([F1,(89,113),(82,118),(77,128),(79,137),N1]));side=poly(f([N1,(79,137),(77,146),(72,153),(72,159),(76,162),N0]))
    s(top,"net");s(top&(((X+y)%4==0)|((X-y)%4==0)),"net_l");s(side,"net_s");s(side&(((X+y)%4==0)|((X-y)%4==0)),"net_l")
    e=line(*f([(89,113),(82,118),(77,128),(79,137),(77,146),(72,153),(72,159),(76,162)]));s(e,"net_d");s(line(*f([(79,137),N1])),"net_d")
    s(line(*f([(76,162),N0])),"red_d");s(line(*f([(88,162),(87,162)])),"red_d")
    for a in((F1,F0),(N1,N0)):s(line(*f(list(a))),"red");s(line(*f([(p+1,q) for p,q in a])),"red_d")
    s(line(*f([F1,N1])),"red");s(line(*f([(F1[0]-1,F1[1]),(N1[0]-1,N1[1])])),"red_l");s(line(*f([F1,(89,113)])),"red")
def finish():
    g=paint();o,y,x,ice,board,up,near,r=[g[k] for k in "o y x ice board up near r".split()];s=lambda m,c:o.__setitem__(m,N[c]);seat=np.zeros((H,W),"u1")
    goal(o,x,y,0);goal(o,x,y,1)
    stand=~ice&~board&(up!=16);far=stand&(y<near)|(stand&(y<250))
    # the bowl: rows along the boards, stairs away from the ice
    s(stand,"night");seat[stand]=1;bowl=g["bowl"]=Bowl(g);bowl.paint(o,seat,stand)
    # the board of lights under the roof
    k=y<9;s(k,"line");s(k&(y==8),"rail");s(k&(y==0),"step");seat[k]=3
    bare=o.copy();bseat=seat.copy();pane=np.zeros((H,W),"u1")
    # glass above the boards, all the way round: a clear edge, posts, a cool tint on whoever sits behind it
    hi=20;gl=(up>=17)&(up<=16+hi)&(y<near)&~((x>=262)&(x<570))&~ice&~board
    ed=gl&(up==16+hi);px=np.zeros((H,W),bool);E=bowl.X;run=bowl.s
    for q in np.arange(0,run[-1],32.0):
        i=int(np.argmin(abs(run-q)))
        if bowl.n[i,1]<.35:
            a,b_=E[i].round().astype(int)
            for k in range(17,16+hi+1):
                if 0<=b_-k<H and 0<=a<W:px[b_-k,a]=1
    q=(x+y)%64;sh=gl&((q>10)&(q<16)|(q>18)&(q<21))&((x+y*3)%4==0)
    seat[gl&(seat==1)]=5
    # which pane a dot belongs to: 1.. behind the ice, 100.. on our side
    from scipy.spatial import cKDTree
    gy_,gx_=np.nonzero(gl);far_=np.nonzero(bowl.n[:,1]<.45)[0];q_=cKDTree(E[far_]).query(np.c_[gx_,gy_+up[gl]])[1];pane[gl]=1+(run[far_[q_]]/32).astype(int)
    s(gl&(o==N["night"]),"dark");s(sh,"glass");seat[sh]=0
    # frost creeps up from the boards
    rf=np.random.default_rng(5);wv=nd.gaussian_filter1d(rf.random(W),5,mode="wrap");wv=(wv-wv.min())/(wv.max()-wv.min());fr=gl&(up-17<wv[x]*7-1.5)&((x+y)%2==0)|gl&(up==17)&((x*7+y)%5!=0);s(fr,"glass_l");seat[fr]=0
    p=gl&px;s(p,"post");seat[p]=0;s(gl&np.roll(px,1,1)&~px&~ed,"glass");s(ed,"glass_l");seat[ed]=0
    # the benches: glass and a wall behind them, the bench itself; between them two tunnels that lead to the gates
    b0=(x>=262)&(x<570)&(y>=15)&(y<48);seat[b0]=4;m_=np.minimum(x-262,569-x);s(b0,"dark")
    k=b0&(y>=17)&(y<30);s(k,"night");s(k&((x+y)%22<4),"dark");s(k&((x+y)%22==8),"dark");s(b0&(y==15),"post");s(b0&(y==16),"grey_d");s(b0&(y<30)&(y>16)&(m_%31==0),"grey_d")
    k=b0&(y>=30);s(k,"grey_k");s(b0&(y==30),"grey");s(k&(y>=33)&(y<36),"blue_d");s(k&(y>=33)&(y<36)&(x>415),"red_d");s(k&(y>=39),"wood");s(k&(y==39),"wood_l");s(k&(y>=42),"wood_d");s(k&(y>=43),"dark");s(b0&(m_<2),"grey");s(b0&(m_==2),"grey_k")
    for c_ in(400,431):
        d=np.abs(x-c_-.5) if c_==400 else np.abs(x-c_-.5);k=b0&(d<14);s(k,"grey");s(k&(d>13),"grey_k");s(k&(y==15),"post")
        s(k&(d<11)&(y>=18),"grey_d");t=k&(d<10)&(y>=19);s(t,"line")
        # it goes back: walls, floor and a far lamp
        q=(d+(y-19)*0)/10.;s(t&(d<10-(48-y)*.12)&(y>=22),"night");s(t&(y>=38)&(d<9-(48-y)*.35),"rubber");s(t&(y>=38)&(d<9-(48-y)*.35)&((x+y)%4==0),"step_l");s(t&(d<4)&(y==23),"lamp");s(t&(d<3)&(y==24)&((x+y)%2==0),"lamp")
        s(k&(d<11)&(y>=16)&(y<18),"blue" if c_<416 else "red")
    s(b0&(np.abs(x-416)<2),"grey_k")
    # the two gates in the boards
    for a in(390,421):
        k=(x>=a)&(x<a+22)&(y>=50)&(y<62);g["led"][k]=0;s(k,"grey_d");s(k&(x>a)&(x<a+21)&(y>50),"white");s(k&(x>a+2)&(x<a+19)&(y>51)&(y<59),"blue" if a<400 else "red");s(k&(x==a+17)&(y==55),"ady");s(k&(y>=59),"kick")
    g["led"][(x>=390)&(x<443)]=0
    # near boards seen from behind
    n=~ice&(y>=near)&(y<near+17)&(x>=25)&(x<807);d=y-near;seat[n]=0
    for i,c in enumerate("cap_l cap line blue_l blue blue blue blue blue blue_d blue_d blue_d blue_d line grey_k step line".split()):s(n&(d==i),c)
    k=n&(d>=3)&(d<13)&((x-16)%40==0)&(x>60)&(x<772);s(k,"blue_d");s(n&(d>=4)&(d<13)&((x-16)%40==1)&(x>60)&(x<772),"blue_l")
    # the glass on our side, before the players: edge and posts, a few streaks of light, nothing that hides the play
    over=np.zeros((H,W),"u1");v=lambda m,c:over.__setitem__(m,N[c]);E=bowl.X;run=bowl.s;nh=24;cg=np.zeros((H,W),bool)
    for i in np.nonzero(bowl.n[:,1]>.02)[0]:
        a,b_=E[i].round().astype(int);t=min(1,(bowl.n[i,1]-.02)/.1);h_=int(round(nh))
        for k in range(1,h_+1):
            if 0<=b_-k<H and 0<=a<W and ice[b_-k,a]:cg[b_-k,a]=1;pane[b_-k,a]=100+int((run[i]-24)%run[-1]/64)
        if ice[max(b_-nh,0),a]:over[b_-nh,a]=N["glass_l"]
    q=(x+2*y)%96;v(cg&((q>6)&(q<12)|(q>16)&(q<18))&((x+y*3)%4==0)&(over==0),"ice_w")
    for q in np.arange(24,run[-1],64.0):
        i=int(np.argmin(abs(run-q)))
        if bowl.n[i,1]>.02:
            a,b_=E[i].round().astype(int)
            for k in range(1,nh+1):
                if ice[b_-k,a]:over[b_-k,a]=N["post" if k%2==0 or k>nh-3 else "glass_l"]
    info=[]
    for q in range(int(run[-1]/32)+1):
        i=int(np.argmin(abs(run-(q*32+16))));info.append((q+1,*E[i],*bowl.D[i]))
    for q in range(int(run[-1]/64)+1):
        i=int(np.argmin(abs(run-((q*64+56)%run[-1]))));info.append((100+q,*E[i],*bowl.D[i]))
    g["pane"]=pane;g["info"]=[v for v in info if (pane==v[0]).sum()>60];g["bare"]=np.where(pane>0,bare,0);g["bseat"]=np.where(pane>0,bseat,0)
    g["over"]=over;g["seat"]=seat;return g
PEOPLE=r"""
sit|..hhh..|.hhhhh.|.hsssh.|.seses.|..sss..|.ccccc.|ccccccc|cdcccdc|sdcccds
sit2|.......|..hhh..|.hhhhh.|.hsssh.|.seses.|..sss..|.ccccc.|ccccccc|sdcccds
up|s.hhh.s|chhhhhc|chsssht|cseses.c|c.sss.c|ccccccc|.ccccc.|.dcccd.|.dcccd.
clap|..hhh..|.hhhhh.|.hsssh.|.seses.|..sss..|.ccccc.|ccssscc|cdsssdc|.dcccd.
shout|..hhh..|.hhhhh.|.hsssh.|.seses.|..sms..|.ccccc.|ccccccc|cdcccdc|sdcccds
cap|..ccc..|.ccccc.|.ssssw.|.seses.|..sss..|.ccccc.|ccccccc|cdcccdc|sdcccds
back|..hhh..|.hhhhh.|.hhhhh.|.hhhhh.|..hhh..|.ccccc.|ccccccc|cdcccdc|cdcccdc
backup|s.hhh.s|shhhhhs|chhhhhc|chhhhhc|c.hhh.c|ccccccc|.ccccc.|.dcccd.|.dcccd.
bench|.......|..hhh..|.hhhhh.|.hhhhh.|.sssss.|..sss..|.ccccc.|ccdcdcc|cccgccc
sideS|..hhh..|.hhhhh.|.hhsss.|.hhses.|..hsss.|.cccc..|cccccs.|cdcccss|cdcddd.
sideU|..hhh.s|.hhhhhs|.hhsssc|.hhsesc|..hsscc|.ccccc.|cccccc.|.dccc..|.dcdc..
sideC|..hhh..|.hhhhh.|.hhsss.|.hhses.|..hsss.|.cccc..|cccccss|cdccccs|cdcddd.
flag|..hhh.w|.hhhhhw|.hsssaaa|.sesaaa|..ssaaa|.ccccaw|cccccsw|cdcccc.|sdcccd."""
def people():
    D_={}
    for l in PEOPLE.strip().split("\n"):
        n,*q=l.split("|");D_[n]=np.array([list((e+".......")[:7]) for e in q])
    return D_
HAIR="7c4c20 3c2414 181420 d8a848 a83c18 8c8c98".split();SKIN="f8c090 d89060 8c5430 f8d0a8".split();CLOTH="c02838 2848a8 e8e8f0 30805c e8b830 6c3c90 484c5c d86820 78a0d0".split()
def hexc(s):return np.array([int(s[i:i+2],16) for i in(0,2,4)])
def seats(g,seed=8):
    "x, y, hair, skin, cloth (9 home, 10 away), kind: 0 front, 1 bench, 2 from behind, 3 from the side"
    r=np.random.default_rng(seed);L=g["bowl"].people(g["seat"],seed)
    return L
def crowd(img,g,L,home,away,t=0,cheer=0):
    P_=people();S=g["seat"];r=np.random.default_rng(3+t)
    for xx,yy,h_,s_,c,k in L:
        cl=hexc(CLOTH[c]) if c<9 else hexc(home if c==9 else away);kind=k&3;q=r.random()
        n="bench" if kind==1 else ("sideU" if q<cheer*.8+.03 else "sideC" if q<.2 else "sideS") if kind==3 else ("backup" if q<cheer else "back") if kind==2 else "up" if q<cheer*.8+.03 else "clap" if q<.12+cheer*.2 else "cap" if k>>4&1 else "sit2" if q>.75 else "shout" if q<.2 else "sit"
        a=P_[n];far=1-(k>>5)*.09
        if kind==3 and xx>416:a=a[:,::-1]
        C_={"h":hexc(HAIR[h_]) if kind!=1 else cl*.8,"s":hexc(SKIN[s_]),"c":cl,"d":cl*.62,"e":hexc("302018"),"m":hexc("802020"),"w":hexc("f0f0f8"),"t":cl,"a":cl,"g":hexc("e8e8f0")}
        for i in range(9):
            for j in range(7):
                v=a[i,j];Y,X=yy+i,xx+j
                if v!="." and 0<=Y<H and 0<=X<W and S[Y,X]in(1,4,5):img[Y,X]=C_[v]*far if S[Y,X]!=5 else C_[v]*far*.8+np.array([150,190,225])*.16
if __name__=="__main__":
    g=finish();L=seats(g);print(len(L));im=np.array(PAL,"u1")[g["o"]];crowd(im,g,L,"c02838","2848a8",0,0);k=g["over"]>0;im[k]=np.array(PAL,"u1")[g["over"]][k]
    I=Image.fromarray(im);I.save("rink.png");I.resize((1680,580),0).save("../v_k.png");I.crop((16,0,376,240)).resize((1800,1200),0).save("../v_k1.png");I.crop((290,0,650,240)).resize((1800,1200),0).save("../v_k2.png");I.crop((16,150,376,290)).resize((1800,700),0).save("../v_k3.png")
