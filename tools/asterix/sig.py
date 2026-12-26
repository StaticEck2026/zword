# instruction signature of every routine: mnemonics with small constants, addresses hidden
import sys,pickle,re
from z2c import *
d={}
for e in E_:
    s=[]
    for p in sorted(BODY[e]):
        n,t,k,v=I[p];big=v is not None and (v>255 or k in("call","callc","jp","jpc"))
        s.append(t.replace("{t}","A" if big or k in("jr","jrc") else str(v)))
    calls=[tgt(p) for p in sorted(BODY[e]) if I[p][2] in("call","callc")]
    d[e]=(nm(e),tuple(s),calls)
pickle.dump(d,open(sys.argv[1],"wb"))
