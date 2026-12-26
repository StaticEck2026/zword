import pickle,contextlib,io
from visit import *
def unlz2(p):
    o=bytearray()
    while 1:
        c=ROM[p];p+=1
        for i in range(8):
            if c>>i&1:o.append(ROM[p]);p+=1
            else:
                v=w(p);p+=2
                if v==0:return bytes(o),p
                d=0x1000-(v&0xfff)
                if d>len(o):raise ValueError
                for k in range((v>>12)+3):o.append(o[-d])
G={};M={}
for j in range(4):
    g,m=pickle.load(open("tset%d.pkl"%j,"rb"))
    for k,v in g.items():
        if k not in G or G[k][1] is None:G[k]=v
    for k,v in m.items():M.setdefault(k,v)
MAPS={};end=0
for p in sorted(M):
    if p<end:continue
    try:d,e=unlz2(p)
    except (ValueError,IndexError):continue
    MAPS[p]=(d,e,M[p][0]);end=e
