import sys
from who import *
for x in sys.argv[2:]:
    a=int(x,16);print(x,"<-",", ".join("%s%x"%(s,z) for s,z in sorted(call[a])))
