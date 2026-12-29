"""python fists.py -> app/fists.bin: the man's own bare hands, closed, in place of the gloves"""
import sys,types,struct
import wear,crew,numpy as np
o=crew.hands(wear,1.,1.,900);L=wear.light(o);open("app/fists.bin","wb").write(struct.pack("<I",1)+wear.pack(o,L,True))
