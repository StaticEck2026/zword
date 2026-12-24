import csv,os,struct,glob,re,json,shutil
from d import s,B
p=s.p
def st(a):return p[a-B:p.index(b"\0",a-B)].decode("latin1")
i=p.index(b"ALBAUTBEL");CODE=[p[i+3*k:i+3*k+3].decode() for k in range(153)]
NAT={k:st(s.L(0x14e73e+4*k)+1) for k in range(100) if 0x14e73e+4*k in s.rel}
POS="GK RB LB D RW LW M A".split();SK=["passing","shooting","heading","tackling","ball_control","speed","finishing"]
i=p.index(b"4-4-2\0");TAC=p[i:].split(b"\0")[:18];TAC=[t.decode() for t in TAC]
COL=["grey","white","black","orange","red","blue","maroon","light blue","green","yellow"];KIT=["plain","coloured sleeves","vertical stripes","hoops"];HAIR=["light skin, dark hair","light skin, fair hair","dark skin, dark hair"]
def money(c):
    v=s.W(0x1533d0+2*p[0x153488-B+c]);return v*1000
def cs(b):return b.split(b"\0")[0].decode("latin1")
def player(b):
    sk=[b[28]&15,b[29]>>4,b[29]&15,b[30]>>4,b[30]&15,b[31]>>4,b[31]&15]
    # byte 28 low = passing, 29 = shooting,heading 30 = tackling,control 31 = speed,finishing; the top bit of a skill is a separate mark
    return dict(number=b[2],name=cs(b[3:25]),nationality=CODE[b[0]] if b[0]<len(CODE) else b[0],position=POS[b[26]>>5],look=HAIR[b[26]>>3&3],**{k:v&7 for k,v in zip(SK,sk)},marked_skills=" ".join(k for k,v in zip(SK,sk) if v&8),price_code=b[32],price=money(b[32]) if b[32]<50 else "")
def team(t):
    kit=lambda k:dict(style=KIT[k[0]],shirt=COL[k[1]],second=COL[k[2]],shorts=COL[k[3]],socks=COL[k[4]])
    return dict(raw=t,name=cs(t[5:24]),tactics=TAC[t[24]] if t[24]<len(TAC) else t[24],division=t[25],kit1=kit(t[26:31]),kit2=kit(t[31:36]),k1=list(t[26:31]),k2=list(t[31:36]),coach=cs(t[36:60]),order=list(t[60:76]),players=[player(t[76+38*j:114+38*j]) for j in range(16)],nation=t[0],num=t[1],id=struct.unpack(">H",t[2:4])[0])
TEAMS={}
for f in sorted(glob.glob("un/data/TEAM.*")):
    b=open(f,"rb").read();n=struct.unpack(">H",b[:2])[0];TEAMS[int(f[-3:])]=[team(b[2+684*i:686+684*i]) for i in range(n)]
CUP={n:[team(b[684*i:684*i+684]) for i in range(len(b)//684)] for n in("EUROCUP","EUROCWC","UEFACUP") for b in[open("un/data/%s.TMD"%n,"rb").read()]}
if __name__=="__main__":
    print(TAC);print({k:NAT.get(k) for k in TEAMS})
    E=[t for t in TEAMS[8] if t["name"] in("ARSENAL","MANCHESTER UTD","LIVERPOOL")]
    for t in E:
        print(t["name"],t["tactics"],t["division"],t["coach"],t["kit1"],t["kit2"],t["order"],t["num"],t["id"])
        for q in t["players"][:16]:print("  ",*q.values())
    b=open("un/data/POOLPLYR.DAT","rb").read()
    for i in(0,1,2,400):print(b[58*i:58*i+58].hex(" "))
    import collections
    print(collections.Counter(t["raw"][0]==k for k in TEAMS for t in TEAMS[k]),collections.Counter(t["num"]==i for k in TEAMS for i,t in enumerate(TEAMS[k])),max(q["price_code"] for k in TEAMS for t in TEAMS[k] for q in t["players"]),sum(1 for k in TEAMS for t in TEAMS[k] if sorted(t["order"])==list(range(16))))
    print(collections.Counter(len(q["marked_skills"].split()) for k in TEAMS for t in TEAMS[k] for q in t["players"]))
