from gfx1 import *
from spr import T1,T2
SP={q["n"]:q for q in T1+T2}
FACES=[{6:6,5:5,4:4,13:3,9:3,12:3},{6:6,5:5,4:4,13:6,9:5,12:4},{6:4,5:4,4:3,13:3,9:3,12:3}]
KC=[1,2,3,6,10,11,12,13,14,15]
FILE={0:"CJCTEAM1",1:"CJCTEAM2",2:"CJCTEAM1",3:"CJCTEAM3"}
_c={}
def sheet(f):
    if f not in _c:
        b=open("un/grafs/"+f+".RAW","rb").read();_c[f]=planes(b,320,256) if len(b)==40960 else planes(b,352,272)
    return _c[f]
def kitmap(kit,face):
    """kit=(type,shirt1,shirt2,shorts,socks) in team-file colours -> 16 colour map as the game builds it"""
    m=[0,1,2,3,0,0,0,0,8,0,0,0,0,0,0,0]
    for k,v in FACES[face].items():m[k]=v
    t,a,b,c,d=kit;a=KC[a];b=KC[b] if t else a
    if t==2:a,b=b,a
    m[11],m[10],m[14],m[15]=a,b,KC[c],KC[d];return np.array(m,np.uint8)
def raw(n,kit=None,face=0):
    q=SP[n];f=q["file"]
    if f is None:return None
    if f=="@101b24":f="CJCTEAM1" if not kit else FILE[kit[0]]
    elif f=="@101b28":f=FILE[kit[0]] if kit else "CJCTEAM1"
    else:f=f.split("/")[1].split(".")[0].upper()
    s0=sheet(f);x=q["x"]&~15
    a=s0[q["y"]:q["y"]+q["h"],x:x+q["w"]]
    if kit:a=kitmap(kit,face)[a]
    return a
def seq(a):
    """one frame list -> [(sprite,ticks)], how it ends. Rules from the routine at $108cc8"""
    out=[];d=None;i=0;seen=set()
    while i<80:
        v=s.SW(a+2*i)
        if v>=0:out.append((v,d));i+=1
        elif v==-999:return out,"loop"
        elif v==-101:return out,"hold"
        elif v<=-100:return out,"back%d"%(-100-v)
        else:d=-v;i+=1
    return out,"?"
def anim(t):
    dl=s.W(t);L=[];e=min([x for x in TAB if x>t]+[t+130])
    for i in range(min(32,(e-t-2)//4)):
        r=t+2+4*i
        L.append(seq(s.L(r)) if r in s.rel else None)
        if L[-1]:L[-1]=([(q,x or dl) for q,x in L[-1][0]],L[-1][1])
    return L
TAB=[0x11bf8c,0x11c00e,0x11c090,0x11c112,0x11c194,0x11c216,0x11c298,0x11c31a,0x11c39c,0x11c3ee,0x11c480,0x11c4c2,0x11c544,0x11c5c6,0x11c648,0x11c6ca,0x11c74c,0x11c7ce,0x11c850,0x11c8d2,0x11c954,0x11c9d6,0x11ca58,0x11cada,0x11cb5c,0x11cbde,0x11cc60,0x11cce2,0x11cd64,0x11cd86,0x11cdb8,0x11cdda,0x11cdfc]
if __name__=="__main__":
    print("file kinds",{str(q["file"]) for q in T1+T2})
    import collections
    g=collections.OrderedDict()
    for q in T2:
        k=q["file"];g.setdefault(k,[]).append(q["n"])
    for k,v in g.items():
        r=[];
        for n in v:
            if r and r[-1][1]==n-1:r[-1][1]=n
            else:r.append([n,n])
        print(k,r)
    for t in TAB:
        L=anim(t);print(hex(t),"delay",s.W(t));
        for i,x in enumerate(L):
            if x and i%8 in(0,1):print("   ",i,x[1],[q for q,_ in x[0]],[d for _,d in x[0]][:6])
