from nes import *;import random,pickle,os
SEQ=[int(x) for x in np.fromfile(H+"/sw.nes","u1")[16+4*0x2000+0x1dbe:][:0x60]]
def boot(ideal=False):
    n=Nes()
    for f in range(5000):
        p=STA if f%40<3 and f>100 else 0
        if ideal:n.ideal(p)
        else:n.real(p)
        if n.jam:raise SystemExit("jam %x"%n.jam)
        if n.m(0x31c)==1 and n.m(0x1a)>30:return n
def to(n,k,ideal=False):
    """go to step k of the game's order"""
    n.ram[0x494]=0x43
    for i in range(400):
        n.ideal(0) if ideal else n.real(0)
        if n.m(0x494)==0x43 and n.m(0x300)==6:break
        if n.jam:raise SystemExit("jam %x"%n.jam)
    n.ram[0x300]=k;return i
def play(rnd,f,st={}):
    if f==0 or st.get("m",0)==0:
        st["k"]=rnd.choice([RT,RT,RT|A_,RT|A_,LT,LT|A_,RT|B_,B_,A_,A_,DN,UP,UP|B_,DN|B_,0,RT|UP,LT|DN]);st["m"]=rnd.choice([4,8,16,24,40])
    st["m"]-=1;return st["k"]
