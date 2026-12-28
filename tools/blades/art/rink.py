"""The rink, one dot for one dot of the game, few flat colours. The lines, the nets and the boards stand where the game has them.
Gives: ground (colour numbers), over (what stands in front of the players), seats of the people."""
import os,sys;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D]
import numpy as np;from scipy import ndimage as nd
H,W=290,840
PAL=[];NAME={}
def col(n,s):
    NAME[n]=len(PAL);PAL.append(tuple(int(s[i:i+2],16) for i in(0,2,4)));return NAME[n]
for l in """none 000000|ice d3e9f6|ice_l ebf7fd|ice_d b4d5ea|ice_w ffffff|ice_s 93bcd9|red d8283c|red_l f27a84|red_d 94142c|blue 2c5cd0|blue_l 86a8ee|blue_d 1c3a92|line 10121e|dark 1a1e34|night 0c0e1a|step 262c48|step_l 384066|cap e03044|cap_l ff8c90|white f4f6fa|grey c6cede|grey_d 8c96b0|grey_k 545c7a|kick f4c020|kick_d b87808|glass 5a7098|glass_l a8c4e0|post dfe7f2|net c9d4e2|net_l ffffff|net_d 7f8fac|adg 12804a|adr c01830|adb 1a3c9c|ado e87818|adk 20222e|ady ffd838|adp 7a2c9c|rubber 3c4460|wood b87838|wood_d 7c4c20|lamp ffe890|crease 9cc8f0|rail 7078a0|net_k 34405c|net_s b4c0d6|wood_l e0a860|kick_r e2dcae|paint a4c6e6""".split("|"):col(*l.split())
N=NAME
z=np.load(D+"/../rink0.npz");R=z["R"][:H,:W].copy()
def mirror(a):
    "the right half is the left one turned round; the middle lies at 415/416"
    b=a.copy();b[:,416:416+408]=a[:,8:416][:,::-1];return b
FONT={}
def font():
    F="""A .#.#.######.##.#|B ##.#.###.#.###.|C .###..#..#...##|D ##.#.##.##.###.|E ####..##.#..###|F ####..##.#..#..|G .###..#.##.#.##|H #.##.####.##.#|I ###.#..#..#.###|J ..#..#..##.#.#.|K #.##.###.#.##.#|L #..#..#..#..###|M #...###.###.#.##...##...#|N #..###.##.###..##..#|O ####.##.##.####|P ####.#####..#..|Q ####.##.####..#|R ##.#.###.#.##.#|S .###...#...###.|T ###.#..#..#..#.|U #.##.##.##.####|V #.##.##.##.#.#.|W #...##...##.#.##.#.#.#.#.|X #.##.#.#.#.##.#|Y #.##.#.#..#..#.|Z ###..#.#.#..###|0 ####.##.##.####|1 .#.##..#..#.###|2 ##...#.#.#..###|3 ##...#.#...###.|4 #.##.####..#..#|5 ####..##...###.|6 .###..####.####|7 ###..#.#..#..#.|8 ####.#####.####|9 ####.####..###.|! ##.#.|. ....#|- ......###......|& .#.#.#.#.#.#.##|' ##...|$ .####.###.####."""
    for e in F.split("|"):
        c,b=e[0],e[2:]
        if c=="H":b="#.##.####.##.##"[:0]+"#.##.#####.##.#"
        if c=="A":b=".#.#.####.##.##"[:0]+".#.#.#####.##.#"
        w=len(b)//5;FONT[c]=np.array([[b[y*w+x]=="#" for x in range(w)] for y in range(5)])
    FONT[" "]=np.zeros((5,2),bool)
    for c,b in((",",[0,0,0,1,1]),(":",[0,1,0,1,0])):FONT[c]=np.array(b,bool)[:,None]
    FONT["?"]=np.array([[1,1,0],[0,0,1],[0,1,0],[0,0,0],[0,1,0]],bool)
font()
def text(s,gap=1):
    L=[]
    for c in s:L+= [FONT[c],np.zeros((5,gap),bool)]
    return np.hstack(L[:-1])
def bold(s):
    "seven dots tall: every letter stretched by two rows, two dots thick strokes down"
    a=text(s,2);r=[0,1,1,2,3,3,4];b=a[r];c=np.zeros((7,b.shape[1]+1),bool);c[:,:-1]|=b;c[:,1:]|=b;return c
def put(o,m,x,y,c):
    ys,xs=np.nonzero(m);k=(ys+y>=0)&(ys+y<o.shape[0])&(xs+x>=0)&(xs+x<o.shape[1]);o[ys[k]+y,xs[k]+x]=c

CT=z["c"]
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
def ramp(o,m,v,names):
    "brightness 0..1 in the few colours there are, the steps between them woven of dots as the old machines did it"
    h,w=o.shape;y,x=np.mgrid[0:h,0:w];n=len(names)-1;k=np.floor(np.clip(v,0,.9999)*n+(B4[y%4,x%4]+.5)/16).astype(int).clip(0,n);o[m]=np.array([N[c] for c in names],"u1")[k[m]]
def shift(a,dy,dx=0):
    o=np.zeros_like(a);h,w=a.shape;o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=a[max(-dy,0):h-max(dy,0),max(-dx,0):w-max(dx,0)];return o
def line_of(red,y,x):
    "the goal lines, right through"
    m=np.zeros((H,W),bool)
    for q in range(64,232):
        X=127.5-(q-64)*(127.5-61)/(231-64);a=int(np.floor(X-.2));m[q,a:a+2]=1;m[q,831-a-1:831-a+1]=1
    return m&red
def paint(seed=4):
    r=np.random.default_rng(seed);C=CT[mirror(R)];y,x=np.mgrid[0:H,0:W];lt,dk,bk=C==0x10,C==0,C==0x0f;red,blu=C==6,C==1
    # ice: what the light colour, the lines and the nets fill inside the black foot of the boards
    inside=np.zeros((H,W),bool);lab,_=nd.label((lt|red|blu)&(y>63)&(y<253));k=lab==lab[100,300]
    k=nd.binary_fill_holes(np.vstack([np.zeros((64,W),bool),k[64:253],np.zeros((H-253,W),bool)])|((y==253)&(x>60)&(x<772)))&(y<253);inside=mirror(k)
    inside=nd.binary_opening(inside,iterations=1)
    near=np.full(W,253)
    for q in range(W):
        v=np.nonzero(red[224:256,q])[0];near[q]=224+v[-1] if len(v) else 253
    near[59:773]=253;near[:25]=224;near[807:]=224;near=np.minimum(near,near[::-1]) if 0 else near
    for q in range(25,416):near[831-q]=near[q]
    first=np.array([int(np.nonzero(inside[:,q])[0][0]) if inside[:,q].any() else 999 for q in range(W)])
    ice=inside|((y>=np.minimum(first,900))&(y<near)&(x>=26)&(x<806)&(y>180))
    o=np.full((H,W),N["night"],"u1");put_=lambda m,c:o.__setitem__(m,N[c])
    up=np.zeros((H,W),int);acc=ice.copy()
    for k_ in range(1,44):
        n=shift(ice,-k_)&~acc;up[n&(y<near)]=k_;acc|=n
    # the edge of the ice for each column, for whatever is painted along the boards
    ef=np.where(first<900,first,0)
    board=(up>0)&(up<=15);b=up
    # --- ice
    put_(ice,"ice");sh=(x*1.0+y*1.9);sheen=np.zeros((H,W),bool);soft=np.zeros((H,W))
    for a,w in((150,46),(215,10),(420,70),(515,14),(700,40),(770,8),(960,58),(1050,12),(1230,40)):
        d=np.minimum(sh-a,a+w-sh);sheen|=d>3;soft=np.maximum(soft,np.clip((d+5)/min(16,w/2+4),0,1)*min(1,.45+w/60))
    # light of the lamps under the roof: pools on the ice, dimmer along the boards and in the corners
    lamp=np.zeros((H,W))
    for a in(128,272,416,560,704):
        for b_,r_ in((112,1.),(196,1.15)):lamp=np.maximum(lamp,1-np.hypot((x-a)/(84*r_),(y-b_)/(40*r_)))
    rim=np.clip(nd.distance_transform_edt(ice,sampling=(1.5,1))/46,0,1)
    ramp(o,ice,.02+.31*rim**.7+.24*np.clip(lamp,0,1)+.2*soft,("ice_d","ice","ice_l","ice_w"))
    for _ in range(150):   # marks of skates: short flat curves
        cx,cy=r.integers(40,W-40),r.integers(70,250);l=int(r.integers(8,34));bend=r.uniform(-.02,.02);sl=r.uniform(-.5,.5);c=N["ice_w"] if r.random()<.45 else N["ice_d"]
        for t in range(l):
            X,Y=cx+t,int(round(cy+sl*t+bend*t*t))
            if 0<=X<W and 64<=Y<250 and ice[Y,X] and r.random()<.85:o[Y,X]=c
    # shade and mirrored colours below the boards
    t=np.zeros((H,W),int);acc2=~ice&(y<near)
    for k_ in range(1,13):n=shift(~ice&(y<near-1),k_)&ice&(t==0);t[n]=k_
    side=ice&(t>0);put_(side&(t<=2),"ice_s");put_(side&(t==3)&((x+y)%2==0),"ice_s");put_(side&(t>=3)&(t<=5)&((x+y)%2==1),"kick_r");put_(side&(t>=6)&(t<=11)&((x+2*y)%4==0),"ice_w")
    # --- painted on the ice
    for word,xx in(("BLADES",376),("STEEL",431)):
        m=text(word);mm=np.zeros((H,W),bool);mm[145:150,xx:xx+m.shape[1]]=m;put_(mm&ice,"paint")
    lines=(red|blu)&inside
    # goal creases: the box in front of the net is light blue
    lab,_=nd.label(ice&~red&~blu&~bk&~dk);cr=np.zeros((H,W),bool)
    for px in(100,731):
        l_=lab[148,px]
        if l_ and (lab==l_).sum()<3000:cr|=lab==l_
    put_(cr,"crease");put_(cr&((x+y)%2==0)&sheen,"ice")
    put_(red&inside,"red");put_(blu&inside,"blue")
    wide=red&inside&(np.abs(x-415.5)<4.1);put_(wide&(x==412),"red_l");put_(wide&(x==419),"red_d")
    bl=blu&inside&shift(blu,0,1);pass
    for q in range(232,253):   # the goal lines go on behind the glass
        X=int(round(60-(q-232)*.40));
        for v in(X,X+1,831-X,830-X):
            if ice[q,v]:o[q,v]=N["red"]
    k=nd.binary_dilation(inside&(dk|bk)&(y>=108)&(y<=168)&((x>=66)&(x<=104)|(x>=727)&(x<=765)),iterations=1);k|=(red&~cr&(y>=112)&(y<=162)&((x>=70)&(x<=99)|(x>=732)&(x<=761)))
    gl_=line_of(red&inside,y,x);put_(k&inside&~gl_&~cr,"ice")
    # --- boards: from the ice upwards: line, yellow kick plate, grey edge, white, cap
    put_(board,"white");put_(board&(b<=1),"line");put_(board&(b>=2)&(b<=4),"kick");put_(board&(b==2),"kick_d");put_(board&(b==5),"grey_d");put_(board&(b==13),"grey");put_(board&(b==14),"line");put_(board&(b==15),"cap");put_((up==16),"cap_l")
    straight=board&(ef[None,:]==64)&(x>=128)&(x<=703)
    post=board&(x%16==0)&(b>=6)&(b<=13);put_(post,"grey_d");put_(board&(x%16==0)&(b>=2)&(b<=4),"kick_d")
    steep=board&((x<128)|(x>703));put_(steep&(b>=6)&(b<=13)&(b>10),"grey")
    # the boards are white screens all the way round; where each dot lies on them: along (from 1; 0 none; +4096 straight enough for letters), down
    lit=board&(b>=6)&(b<=13);put_(lit,"white");led=np.where(lit,x+1,0);led[lit&(x>=130)&(x<=701)&(ef[None,:]==64)]+=4096;row=np.where(lit,13-b,0)
    g=dict(led=led,row=row,C=C,inside=inside,ice=ice,board=board,up=up,near=near,y=y,x=x,r=r,o=o,red=red,blu=blu,first=first);return g
def show(o,f,z_=2,crop=None):
    from PIL import Image
    im=Image.fromarray(np.array(PAL,"u1")[o]);im=im.crop(crop) if crop else im;im.resize((im.width*z_,im.height*z_),0).save(f)
if __name__=="__main__":
    g=paint();o=g["o"];show(o,"../v_k.png",2);show(o,"../v_k1.png",5,(16,30,376,270));show(o,"../v_k2.png",5,(300,30,560,200))
