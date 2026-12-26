from w3 import *
import collections,re
GRP=["nWo White","nWo Red","Raven's Flock","WCW 1","WCW 2","WCW 3","Cruiserweight","EWF","DAW","Managers","Valets"]
def clean(s):s=s.replace("{.}",".") if 0 else re.sub(r"\{[^}]*\}","",s);return re.sub(r"[<>]","",s).strip()
def st(p):return D[o(p):o(p)+60].split(b"\0")[0].decode("latin1") if isp(p) else ""
CH=[]
for g in range(11):
    p=u32(0x8003a4f8+8*g)
    for k in range(u16(0x8003a4fc+8*g)):
        r=u32(p+4*k);raw=st(u32(r+8));CH.append(dict(group=GRP[g],wid=u16(r),id=D[o(r)+2],name=clean(raw),raw=raw,m1=u16(r+4),m2=u16(r+6),height=st(u32(r+12)),weight=st(u32(r+16)),flags=u32(r+20)))
SO=[u16(0x80030570+2*i) for i in range(279)]+[763]
def sheetf(wid):return u16(u32(0x80038a64+4*(wid>>8))+2*((wid&31)-1)) if 0 else None
PF=lambda w:u16(u32(0x80038a64+4*(w>>8&31))+2*((w&31)-1))
SH={}
for c in CH:
    c["pf"]=PF(c["wid"]);c["sheet"]=struct.unpack(">763H",get(c["pf"]+2));c["profile"]=get(c["pf"])
    n=c["name"];c["slug"]=re.sub(r"[^a-z0-9]+","-",n.lower()).strip("-")
seen={}
for c in CH:
    if c["slug"] in seen:c["slug"]+="-"+c["group"].lower().replace(" ","-")
    seen[c["slug"]]=1
