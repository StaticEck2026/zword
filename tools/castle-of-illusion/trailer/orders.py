"writes the orders of the tunes of the game, one picture after the other: orders.py; needs the tools of the folder above"
import sys,os,struct;T=os.path.dirname(os.path.abspath(__file__));os.chdir(T+"/..");sys.path.insert(0,T+"/..")
from snd import frames
for n in [int(a,16) for a in sys.argv[1:]]:
    fr,lp=frames(n,60*150);open(T+"/m%02x.o"%n,"wb").write(b"".join(struct.pack("<I",len(f))+bytes(f) for f in fr));print("%02x"%n,len(fr),lp)
