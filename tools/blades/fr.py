"""every figure of the two lists, drawn with the tiles that are loaded in a given moment"""
from see import *;from rom import prg
def frame(k,i):
    t=(0x8316 if k==0 else 0x83f6)+2*i;a=prg[t-0x8000]|prg[t-0x7fff]<<8
    if a<0x8000:return []
    q=a-0x8000;n=prg[q]
    return [tuple(prg[q+1+4*j:q+5+4*j]) for j in range(n)]
s=lambda v:v-256 if v>127 else v
if __name__=="__main__":
    for k,m in((0,112),(1,64)):
        for i in range(m):
            f=frame(k,i);a=(0x8316 if k==0 else 0x83f6)+2*i
            print(k,"%02x"%i,"%04x"%(prg[a-0x8000]|prg[a-0x7fff]<<8),len(f),end=" | ")
        print()
