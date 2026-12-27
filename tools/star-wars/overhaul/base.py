import sys;sys.path.insert(0,"../assets")
from nesl import *
from PIL import Image,ImageDraw
import collections
LV=[1,2,3,4,5,6,8,9,10,11,12,13,14,15,16,17,18,21,22,23]
def win(l,L=None):
    """absolute 1 KB banks behind tile numbers 0-255 of a level"""
    c=(L or level(l))["chr"]
    if c in(44,46):return [48,49,c,c+1]
    return [c,c+1,c+2,c+3]
def blocks(l,T_=None):
    """-> index images (n,32,32) values 0-3, palettes per 16x16 quadrant (n,2,2)"""
    L=level(l);n=len(L["attr"]);w=win(l,L);t=np.concatenate([(T if T_ is None else T_)[c*64:c*64+64] for c in w])
    b=np.frombuffer(L["blocks"][:16*n],np.uint8).reshape(n,4,4)
    return t[b].transpose(0,1,3,2,4).reshape(n,32,32).copy(),np.array([[[a&3,a>>2&3],[a>>4&3,a>>6&3]] for a in L["attr"]]),b,L
