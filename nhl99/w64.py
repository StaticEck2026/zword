import collections
from reach import *
def dbl(x):
    op=x>>26;fn=x&63
    if op==0 and fn in(20,22,23,28,29,30,31,44,45,46,47,56,58,59,60,62,63):return {20:"dsllv",22:"dsrlv",23:"dsrav",28:"dmult",29:"dmultu",30:"ddiv",31:"ddivu",44:"dadd",45:"daddu",46:"dsub",47:"dsubu",56:"dsll",58:"dsrl",59:"dsra",60:"dsll32",62:"dsrl32",63:"dsra32"}[fn]
    if op in(24,25,26,27,44,45,55,63,39):return {24:"daddi",25:"daddiu",26:"ldl",27:"ldr",44:"sdl",45:"sdr",55:"ld",63:"sd",39:"lwu"}[op]
    if op==17 and (x>>21&31)in(1,5):return "dm%s1"%("fc" if x>>21&31==1 else "tc")
    if op==17 and (x>>21&31)==21:return "cvt.l"
    if op==17 and x&63 in(8,9,10,11,37):return "to_l"
if __name__=="__main__":
    for s in "mab":
        for f in sorted(STARTS[s].values()):
            if s=="m" and not game(f[0]) and not (0x8003b0a0<=f[0]<0x8003b110):continue
            k=collections.Counter(dbl(W[s][(a-SEG[s][0])//4]) for a in range(f[0],f[1],4));k.pop(None,0)
            if k:print(s,hex(f[0]),(f[1]-f[0])//4,dict(k))
