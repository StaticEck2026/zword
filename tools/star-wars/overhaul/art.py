from tex import *
def comp(s,l,tex,pal,skip=(),empty=(),gap=2,ok=None,area=None,cleanpal=None):
    """scenery behind the playfield: every map cell gets the part of the big picture that shows through it"""
    m=s.map[l];o=m.copy();H,W=tex.shape;P_=s.pal[l];ok=ok if ok is not None else [q for q in range(4) if P_[q*4+1]<0x0f]
    emp=set(empty);cache={}
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            i=int(o[y,x])
            if i in skip or (area is not None and not area(y,x)):continue
            key=(i,y*32%H,x*32%W)
            if key not in cache:
                b=s.I[i];t=tile_at(tex,y,x);p=s.p[i].copy()
                if i in emp or not b.any():cache[key]=s.add(t.copy(),[[pal]*2]*2,s.col[i])
                else:
                    pb=np.pad(b>=1,6,mode="edge");k=nd.binary_closing(pb,np.ones((5,5)))|pb;k=nd.binary_dilation(k,iterations=gap)[6:38,6:38];n=b.copy()
                    for u in range(2):
                        for v in range(2):
                            a=(slice(u*16,u*16+16),slice(v*16,v*16+16))
                            if not b[a].any() and not(i<len(s.lock) and s.lock[i][a].any()):p[u,v]=pal
                            if p[u,v]==pal:n[a]=np.where(k[a],b[a],t[a])
                            elif p[u,v] in ok:n[a]=np.where(k[a],b[a],np.minimum(t[a],1))
                    if i<len(s.lock):
                        z=s.lock[i];n=np.where(z,b,n)
                    cache[key]=s.add(n,p,s.col[i]) if ((n!=b).any() or (p!=s.p[i]).any()) else i
            m[y,x]=cache[key]
def grad(h,w,a,b):return np.repeat(np.linspace(a,b,h)[:,None],w,1)
def D(y,x,c=2):return (y+x)%c==0
def imperial(seed=0,dark=False):
    """128x64 Death Star bay wall: ribs, recessed plates, slit lights, pipework"""
    H,W=64,128;im=np.zeros((H,W),np.uint8);Y,X=np.mgrid[:H,:W];r=rnd(seed)
    v=.62-.45*(Y%32)/32-.12*((X%32)/32);im[:]=quant(v,[(.42,1)],1.7)
    for x in(0,64):                                     # ribs
        im[:,x:x+10]=0;im[:,x+1]=1;im[:,x+2:x+5]=np.where(D(Y,X)[:,x+2:x+5],1,0);im[:,x+3]=1;im[:,x+7]=1
        for y in range(3,H,8):im[y,x+2:x+8]=2;im[y+1,x+2:x+8]=0
    for x in(42,106):im[:,x-1:x+5]=0;im[:,x]=1;im[:,x+2]=2;im[::8,x+2]=0;im[:,x+3]=1
    for y in(0,32):                                     # seams
        im[y,:]=0;q=im[y+1];q[q==0]=1;q[::2]=np.maximum(q[::2],1)
    for x0,y0 in((14,6),(78,38)):                       # recessed plate with slits
        im[y0:y0+20,x0:x0+24]=0;im[y0+20,x0:x0+24]=1;im[y0:y0+20,x0+24]=1
        for k in range(0,16,4):im[y0+3+k,x0+3:x0+21]=1;im[y0+4+k,x0+3:x0+21]=np.where(np.arange(18)%2,1,0)
    for x0,y0 in((78,6),(14,38)):                       # control box with lamps
        im[y0-1:y0+21,x0-1:x0+25]=0;im[y0:y0+20,x0:x0+24]=1;im[y0,x0:x0+24]=2;im[y0:y0+20,x0]=2;im[y0+2:y0+9,x0+2:x0+22]=0
        for k in range(4):im[y0+4:y0+7,x0+4+k*5:x0+6+k*5]=2 if (k+x0)%3 else 1
        for k in range(12,19,2):im[y0+k,x0+3:x0+21]=0
    for x0 in(50,114):
        for y0 in(6,38):
            im[y0-1:y0+21,x0-1:x0+12]=0;im[y0:y0+20,x0:x0+11]=np.where(D(Y,X)[:20,:11],1,0);im[y0,x0:x0+11]=1;im[y0:y0+20,x0]=1;im[y0+3,x0+3]=2;im[y0+3,x0+8]=2;im[y0+16,x0+3]=2;im[y0+16,x0+8]=2
    return im
def bay():
    """64x64 dark sandstone blocks of the docking bay"""
    H=W=64;im=np.zeros((H,W),np.uint8);r=rnd(4);Y,X=np.mgrid[:16,:32]
    for j in range(4):
        for k in range(2):
            q=quant(.8-.6*Y/16-.25*X/32+r.uniform(-.12,.12)+.05*r.standard_normal((16,32)),[(.40,1)],1.7);q[0]=0;q[:,0]=0;q[1,1:]=1;q[1:,1]=1;q[-1]=0
            x=(k*32+16*(j%2))%64;im[j*16:j*16+16]=np.where(np.isin(np.arange(64),(x+np.arange(32))%64)[None],np.roll(np.pad(q,((0,0),(0,32))),x,1),im[j*16:j*16+16])
    return im
def bricks(bw=16,bh=8,seed=3,H=64,W=64,th=.45):
    im=np.zeros((H,W),np.uint8);r=rnd(seed);Y,X=np.mgrid[:bh,:bw]
    for j in range(H//bh):
        for k in range(W//bw):
            q=quant(.8-.55*Y/bh-.25*X/bw+r.uniform(-.2,.2),[(th,1)],1.6);q[0]=0;q[:,0]=0
            for a in range(bh):im[j*bh+a,(k*bw+j%2*bw//2+np.arange(bw))%W]=q[a]
    return im
def shaft():
    """64x64 reactor shaft wall seen far away"""
    im=np.zeros((64,64),np.uint8);Y,X=np.mgrid[:64,:64];im[:]=np.where((X%16<9)&D(Y,X),1,0);im[:,::16]=1;im[:,9::16]=0
    for y in range(0,64,16):im[y:y+3]=0;im[y+1,::1]=1
    for x in range(3,64,16):
        for y in range(6,64,16):im[y-1:y+7,x-1:x+4]=0;im[y:y+6,x:x+3]=1;im[y,x:x+3]=2 if (x+y)%3==0 else 1
    return im
def one(ls,l=None):return Set(ls)
def flat_sand():pass
def plates(b,f=1,hi=2,seed=0,minw=9,strong=True):
    """flat sheets of one colour become built-up panels: light edge, falling shade, seam, rivets, vents"""
    o=shade(b,f,hi,0);lab,n=nd.label(nd.binary_opening(b==f,np.ones((minw,minw)),border_value=0));Y,X=np.indices(b.shape);r=rnd(seed)
    for k in range(1,n+1):
        M=lab==k;ys,xs=np.nonzero(M);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;h,w=y1-y0,x1-x0
        t=(X-x0)/w*.75+((Y%32)/32)*.35;d=bay_(b.shape);o[M&(o==f)&(t-.45>d*.9)]=0
        if h>=26:
            for sy in(15,):
                q=M[sy]&(o[sy]!=hi);o[sy][M[sy]]=0;o[sy+1][M[sy+1]]=hi;o[sy+2][M[sy+2]&(X[0]%2==0)]=f
            for yy in(4,20):
                for xx in(x0+3,x1-4):
                    if M[yy,xx]:o[yy,xx]=3;o[yy+1,xx]=0;o[yy,min(31,xx+1)]=0
            if w>=13:
                c=(x0+x1)//2
                for v in range(23,29,2):o[v,c-3:c+4]=0;o[v+1,c-3:c+4]=hi
                o[7:12,c-3:c+4]=0;o[8:11,c-2:c+3]=f;o[8,c-2:c+3]=hi;o[9,c-1]=3;o[9,c+1]=3
        elif h>=10 and w>=10:
            yy,xx=y0+2,x0+2
            for a,c in((y0+2,x0+2),(y0+2,x1-3),(y1-3,x0+2),(y1-3,x1-3)):o[a,c]=3;o[min(31,a+1),c]=0
            if h>=14 and w>=14:
                a,c=(y0+y1)//2-3,(x0+x1)//2-4;o[a:a+6,c:c+8]=0;o[a+1:a+5:2,c+1:c+7]=hi
    return o
def bay_(sh):return bay(*sh) if False else B4[np.arange(sh[0])[:,None]%4,np.arange(sh[1])%4]
def sky(phase):
    """32x32 strip of morning sky with a cloud, 4 variants"""
    Y,X=np.mgrid[:32,:128];v=.05+Y/32*.75;q=np.where(v>B4[Y%4,X%4],2,1);r=rnd(12);n=nd.gaussian_filter(r.standard_normal((32,128)),(2,7),mode=("nearest","wrap"));n/=n.max();c=n-abs(Y-19)/22
    q=np.where(c>.12,np.where((c>.3)|D(Y,X),3,2),q);return q[:,phase*32:phase*32+32].astype(np.uint8)
def tilefloor(b):
    return b
