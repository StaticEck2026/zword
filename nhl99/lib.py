from mips import *
import collections
C=collections.Counter();who=collections.defaultdict(set);L=0x8001c5b0
for s in "mab":
    b=SEG[s][0]
    for i,x in enumerate(words(s)):
        a=b+4*i
        if x>>26==3:
            t=0x80000000|(x&0x3ffffff)<<2
            if L<=t<0x8002ee08 and not(s=="m" and a>=L) and not (s=="a" and a>0x800c5acc) and not (s=="b" and a>0x800e2b10):C[t]+=1;who[t].add(s)
if __name__=="__main__":
    print(len(C))
    for t in sorted(C):
        f=func(t,"m");print("%x n%d %s len%d: "%(t,C[t],"".join(sorted(who[t])),len(f))+"|".join((m+" "+o).strip() for a,m,o in f[:26]))
