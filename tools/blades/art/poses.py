"""Chapter 12: the pieces of the jointed skater (shirts, shorts, helmets), chapter 11: all movements as keys, for a skater who moves without steps.
A key is how long it lasts and 39 numbers; the puck is left out, snow and pieces of a stick are kept apart."""
from moves import *
import struct
# what the game shows with two or three pictures of its own
EXTRA=[
("PASS","",0,[M_(2,hip=12.4,lean=.3,twist=.3,blade=(9,9,.8),grip=(4,3.4,14)),M_(5,hip=12.2,lean=.34,twist=-.15,blade=(17,0,1),grip=(5.4,2.4,14),fr=(-4,2.2,.5),pr=.4,fl=(2.6,-2.2,0)),
 M_(6,hip=12.6,lean=.26,twist=-.45,blade=(17,-5,5),grip=(6,1,14.6),turn=-.4,fr=(-6,2.2,1.4),pr=.5,fl=(2.6,-2.2,0)),M_(8,hip=13,lean=.2)]),
("SLAP SHOT","",0,[M_(9,hip=12.8,lean=.16,twist=.5,blade=(-6,10,11),grip=(1,5,17),low=.6,fl=(2,-2.4,0),fr=(-2,2.6,0)),M_(9,hip=13.2,lean=-.02,twist=.95,blade=(-11,6,27),grip=(-2,6,21),low=.5,turn=2.4,fl=(3.4,-2.4,0),fr=(-3,2.6,0),hyaw=-.6),
 M_(3,hip=12.4,lean=.2,twist=.6,blade=(-6,11,14),grip=(1,5.6,17),low=.6,turn=1.2,fl=(4,-2.4,0),fr=(-4,2.6,.2),pr=.4,hyaw=-.4),M_(4,hip=11,lean=.42,twist=-.05,blade=(14,4,.6),grip=(5,3,13),low=.7,fl=(4.4,-2.4,0),fr=(-6,2.4,.6),pr=.7),
 M_(5,hip=11.4,lean=.34,twist=-.6,blade=(17,-6,9),grip=(6,0,14),low=.7,turn=-.6,fl=(4.4,-2.4,0),fr=(-8,2.2,1.6),pr=.8),M_(8,hip=12.4,lean=.14,twist=-.95,blade=(7,-9,25),grip=(5,-3,17),low=.6,turn=-1.6,fl=(3.6,-2.4,0),fr=(-8.5,2.2,2.4),pr=.8),M_(9,hip=12.8,lean=.2,twist=-.3,blade=(14,2,4),fl=(1.6,-2.2,0),fr=(-3,2.2,.4),pr=.2)]),
("ARMS UP","",1,[M_(16,hip=13,lean=-.1,nod=-.1,hl=(1,-7.6,25),grip=(1,6.6,23),blade=(2,12,36),turn=.8,sfront=5),M_(16,hip=12.6,lean=-.06,nod=0,hl=(2,-7.2,27),grip=(2,6.4,24.4),blade=(4,11,38),turn=.8,sfront=5)]),
]
ALL=MOVES+EXTRA
NUM=["hip","sway","adv","lean","tilt","twist","hyaw","nod","yaw","fl","fr","tl","tr","pl","pr","kl","kr","grip","blade","hl","hr","lay","roll","rise","stick","turn","sfront"]
def flat(q):
    p={**BASE,**q};g,b=np.array(p["grip"],float),np.array(p["blade"],float)
    if p["hl"] is None:p["hl"]=g
    if p["hr"] is None:p["hr"]=g+(b-g)*p["low"]*.5
    if p["turn"] is None:p["turn"]=0
    if p["sfront"] is None:p["sfront"]=1.2
    o=[]
    for n in NUM:o+=list(map(float,p[n])) if hasattr(p[n],"__len__") else [float(p[n])]
    assert len(o)==39;return o
def f32(v):return struct.pack("<%df"%len(v),*v)
def add(CH,u16,fig=None):
    b=bytes([len(ALL)])
    for name,_,loop,F in ALL:
        b+=bytes([loop,len(F)]);last=0
        for t,q in F:
            v=flat(q)
            if name=="SPIN MOVE":
                if last>5 and v[8]<1:v[8]=2*pi
                last=v[8]
            sn=[e[1:6] for e in q.get("fx",[]) if e[0]=="snow"];pc=[(*e[1],*e[2],e[3]) for e in q.get("fx",[]) if e[0]=="piece"];pf=[e[1:5] for e in q.get("fx",[]) if e[0]=="puff"]
            b+=bytes([t,len(sn),len(pc),len(pf)])+f32(v)+b"".join(map(f32,sn+pc+pf))
    CH[11]=b;b=b""
    for k in("E","SE","S","NE","N"):
        g,a,_,_=BODY[k];b+=bytes([g.shape[1],g.shape[0],*a])+g.astype("u1").tobytes();g=HD[k];b+=bytes([g.shape[1],g.shape[0]])+g.astype("u1").tobytes()
    CH[12]=b
