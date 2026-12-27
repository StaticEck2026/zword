"""Levels as arrays: map of blocks, what each block is like."""
import sys;from nesl import *
def lev(l):
    L=level(l);L["m"]=np.frombuffer(L["map"],"u1")[:L["w"]*L["h"]].reshape(L["h"],L["w"]);L["im"]=draw(L);L["col"]=np.frombuffer(L["col"],"u1");return L
KIND=np.zeros((256,4,4),"u1")
for i in range(256):
    a=pr(12,0xa000+i,1)[0]|pr(12,0xa100+i,1)[0]<<8
    if 0xa000<=a<0xbff1 and i:KIND[i]=np.frombuffer(pr(12,a,16),"u1").reshape(4,4)
def kinds(L):
    "what each 8x8 cell is to the game"
    k=KIND[L["col"]][L["m"]];return k.transpose(0,2,1,3).reshape(L["h"]*4,L["w"]*4)
