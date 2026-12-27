from life import *
from pack import *
TH={
 2:dict(R=("100812","30141c","5c2c20","96502a","c88040","ecb868","fff0b4"),W=("0a0716","171022","271a2c","362633","46343c","57444a"),F=("0c0818","1c1430","342446","58385a","8c5460","cc8058","f8c878"),M=("10200c","204018","407020","78a830","c0dc60"),C=("082038","105878","20a0c0","80e8f0","f0ffff"),hole=.28,g="40c0ff",lava=("180c10","5c1c14","b83c14","f08828","ffd860","fffce0")),
 8:dict(R=("06100c","0e2418","1c4424","3a6c34","689848","a4c468","e8f0a8"),W=("050c10","0c1a1e","16282a","203836","2e4a42","3e5e50"),F=("06101a","0e2430","1a4048","2c6460","4c9078","84c098","d0f0c0"),M=("0c2810","1c5020","3c8828","80c838","d8f470"),C=("301040","702080","c050c0","f0a0f0","fff0ff"),hole=.22,g="e060ff",lava=("081408","184018","309030","80e040","e0ff80","ffffe0")),
 9:dict(R=("080820","141c44","24386c","3c6098","6090c0","98c8e0","e8fcff"),W=("06061a","0e1030","181c44","242c56","323e68","42527a"),F=("080824","141848","24306c","3c5494","6888b8","a0c0d8","e8f8f0"),M=("0c1c30","184858","288880","60c8a0","c8f8c8"),C=("402008","904810","e09028","ffd870","fffce0"),hole=.18,g="ffb040",lava=("0c1430","204c88","40a0d8","a0e8ff","f0ffff","ffffff")),
 10:dict(R=("0c0824","1c1448","342a74","5448a0","7c74c8","b0a8e8","f0e8ff"),W=("08061c","120e30","1e1844","2c2456","3c3268","4e4478"),F=("080a28","101c4c","1c3c74","30689c","5498bc","94ccd4","e0f8e8"),M=("101840","203c78","3878a8","70b8d0","c8f0f0"),C=("3c0828","901850","e04080","ffa0b8","fff0f0"),hole=.24,g="ff5090",lava=("0c1430","204c88","40a0d8","a0e8ff","f0ffff","ffffff")),
 11:dict(R=("081410","102c24","1c5040","347860","60a080","9cccA0","e4f8d0"),W=("060e10","0c1c20","142c30","1e3e40","2a5250","3a6662"),F=("06101c","0c2434","184450","2c706c","509c84","8ccc9c","d8f8c8"),M=("103010","246020","50a028","98d848","e8ff90"),C=("382808","887018","e0c830","fff490","ffffe8"),hole=.20,g="ffe060",lava=("081408","184018","309030","80e040","e0ff80","ffffe0")),
 17:dict(R=("140820","301044","5a2068","8a3c84","b8609c","e4a0b8","ffecd8"),W=("0c0618","1a0c2c","2a1640","3c2252","503264","644676"),F=("10082c","241454","442878","74449c","b070b0","e8a8b8","fff0c8"),M=("0c2038","1c4c68","309494","70d0b0","d0f8c8"),C=("083038","10707c","28c0b8","90f4dc","f0fff8"),hole=.24,g="40e8d0",lava=("201028","602060","b84090","f080b0","ffd0d0","fff8f0")),
}
def cave(l):
    T=TH[l];L=lev(l);k=kinds(L);h,w=L["h"]*32,L["w"]*32;r=G(l);rp=lambda n,c:ramp(*T[c],n=n);R,W,F,M,C=rp(10,"R"),rp(7,"W"),rp(11,"F"),rp(6,"M"),rp(7,"C")
    p=Pic(w,h);pad=np.pad(k==1,1,mode="edge");m=rough(pad,r)[8:-8,8:-8];lt,o=backwall(h,w,r,T["hole"],m=m);o=clean(o);d=edt(~o);p.set(~o,tone(lt,W))
    # thin shadow beneath openings' rims is already in the wall; darker towards the edges of the level
    spikes(p,k==4,r,ramp(*T["lava"],n=8),W)
    l_,ab,be,dd=rocks(m,R,r);p.set(m,tone(l_,R));moss(p,m,r,M,-.05)
    hang=undersides(m,40);O=Out(p);O.solid=(k==1)|(k==2)
    # hanging roots and stone teeth under the roof
    for x,y in hang[::1]:
        if r.random()<.10:
            n=int(abs(r.normal(0,1))*9)+4;xx=float(x);dr=r.uniform(-.25,.25)
            for j in range(n):
                xx+=dr+np.sin(j*.5+x)*.25;yy=y+1+j
                if yy<h and 0<=int(xx)<w and not m[yy,int(xx)]:p.c[yy,int(xx)]=M[int(np.clip((1-j/n)*4+.6,0,5))] if r.random()<.93 else M[0];p.a[yy,int(xx)]=True
    G_=grass(r,6,M,(4,10));[O.sprite("g%d"%i,g) for i,g in enumerate(G_)]
    O.sprite("bat",bats());O.sprite("drop",drop());O.sprite("mote",motes((T["M"][3],T["M"][4])));O.sprite("glow",[glow(34,T["g"])]);O.sprite("hot",[glow(40,T["lava"][3])]);O.sprite("lamp",[glow(26,T["F"][5])])
    danger=up8(k==4);tp=[t for t in tops(m) if not danger[max(0,t[1]-6):t[1]+2,max(0,t[0]-3):t[0]+4].any()];byx={}
    seen=set();lastc=-99
    n1=noise(1,w,50,r,2)[0]
    for x,y in tp:
        if (x//7,y//24) not in seen and n1[x]>-.25 and r.random()<.8:
            seen.add((x//7,y//24))
            if not(m[min(h-1,y+3),max(0,x-6)] and m[min(h-1,y+3),min(w-1,x+8)]):continue
            O.add("g%d"%r.integers(6),1,9,x-6,y+2-12)
        if abs(x-lastc)>70 and r.random()<.012:lastc=x;crystals(p,(x,y+2),r,C,int(r.integers(4,8)),r.uniform(.55,1.05));O.add("glow",8,8,x-34,y-8-34,r.uniform(28,50),90)
    for x,y in hang:
        if r.random()<.006:
            q=np.flatnonzero(m[y+4:,x]|danger[y+4:,x]);n=(q[0] if len(q) else 200)
            if n>30:O.add("drop",3,8,x-1,y+1,float(n),.10,r.uniform(190,420))
    fr=~m&~danger
    for _ in range(w*h//52000):
        x,y=int(r.integers(60,w-60)),int(r.integers(40,h-60))
        if fr[max(0,y-22):y+22,x-40:x+40].mean()>.93:O.add("bat",4,8,x,y,r.uniform(26,46),r.uniform(8,18),r.uniform(34,60),5)
    for _ in range(14):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(-.10,.12),r.uniform(3,14),232.,.9)
    lab,n=label(k==4)
    for o_ in find_objects(lab):
        for x in range(o_[1].start*8+20,o_[1].stop*8,60):O.add("hot",8,8,x-40,o_[0].start*8-34,r.uniform(20,40),70)
    fa=far(768,max(330,int(216+(h-216)*.35)+8),F,r,glow=[(.3,.52,130),(.78,.45,100)]);O.back(fa,.35,.35 if h>300 else .3)
    ex=[b for b in np.unique(L["m"]) if is_exit(L,b)]
    for b in ex:
        for y,x in np.argwhere(L["m"]==b):p.put(sign(),x*32,y*32+0)
    O.save(l);return p,fa
def is_exit(L,b):
    "the block with the word on it: its upper half shows nothing but the sign's one colour in a full rectangle"
    c=int(L["chr"]);b=int(b)
    if (b+1)*16>len(L["blocks"]):return False
    ch=np.concatenate([T_[(c+i)*64:(c+i)*64+64] for i in range(4)]);B=L["blocks"][b*16:b*16+16];q=np.concatenate([ch[B[0]],ch[B[1]]],1);return (q>0).mean()>.6 and (q==0).sum()>8 and len(np.unique(q[q>0]))==1 and (q[0]>0).all()
import nesl;T_=nesl.T
if __name__=="__main__":
    for l in map(int,sys.argv[1:]):
        p,fa=cave(l);b=np.tile(fa,(-(-p.h//fa.shape[0]),-(-p.w//768),1))[:p.h,:p.w];p.im(b).save(HERE+"/../v/c%02d.png"%l)
