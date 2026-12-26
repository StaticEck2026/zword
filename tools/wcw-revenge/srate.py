from sx import *
import csv,collections,shutil,sys,pickle
k=int(sys.argv[1]);R=collections.defaultdict(collections.Counter)
if k<3:
    for i in range(528,549)[k::3]:
        s=Song(get(i),b)
        for f in range(60*60):
            s.f=f;s.tick(None,0)
            if not any(c.on for c in s.ch):break
        for v in s.ev:R[("music",v[3])][v[2]]+=1
else:
    F=D[0x1000:0x3c770];pt=0x8002fecc-0x80000400
    for i in range(210):
        a=struct.unpack(">I",F[pt+4*i:pt+4*i+4])[0]-0x80000400;s=Song(F[a:],e,"fx",0)
        for f in range(300):
            s.f=f;s.tick(None,0)
            if not s.ch[0].on:break
        for v in s.ev:R[("effects",v[3])][v[2]]+=1
pickle.dump(R,open("sr%d.pkl"%k,"wb"))
