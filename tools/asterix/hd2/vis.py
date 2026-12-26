"""Which rooms have an exit through the ceiling or the floor (their neighbours are kept ready)."""
import sys,os;_o=os.getcwd();sys.path[:0]=["../w"]
from rooms import zones;import blk
LINKS={(a[0],a[1]) for a in blk.rooms if a[0] and any(z[0] in(1,2) for z in zones(a[0],a[1]))}
if __name__=="__main__":print(len(LINKS),sorted(LINKS))
