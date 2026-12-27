"""layers and lists as the game reads them"""
from living import *
def dots(a,amt=None):
    v=ix(a)
    if amt is not None:
        k=(v!=255);q=v.copy();s=k&(amt>0);q[s&(v==63)&(amt==3)]=0x3e;v=np.where(s,q|(amt.astype("u1")<<6),q).astype("u1")
    return v
def sheet(f,a,drift=0.,around=0,amt=None,trim=True):
    v=dots(a[:180],amt);y0,y1=0,v.shape[0]
    if trim:
        k=np.flatnonzero((v!=255).any(1));y0,y1=(int(k[0]),int(k[-1])+1) if len(k) else (0,1)
    return struct.pack("<ffBBBH",f,drift,around,y0,y1-y0,v.shape[1])+v[y0:y1].tobytes()
def lst(q,f):return struct.pack("<H",len(q))+b"".join(f(z) for z in q)
def backpart(b):
    sheets=[]
    for f,a,*d in b["layers"]:sheets.append(sheet(f,a,d[0] if d else 0.,1 if d else 0,b.get("amt",{}).get(len(sheets))))
    return ix(b["sky"][:180,:320]).tobytes()+struct.pack("<H",len(sheets))+b"".join(sheets)+lst(b.get("movers",[]),pm)+lst(b.get("swarms",[]),ps)
KIND={k:i+1 for i,k in enumerate(("grass","weed","moss","tuft","icing","sand","rug","swamp","night","rubble","felt","garden"))}
