from see import *;from fr import *;import pickle
def dots(chr,f,flip=0):
    """picture of a figure: 0 empty, else colour set*4+colour; returns (array, x0, y0)"""
    A=np.zeros((160,160),"u1")
    if len(f)>60:return A
    for dy,t,at,dx in f[::-1]:
        dx,dy=s(dx),s(dy)
        for k in range(2):
            b=((t&1)<<12)|((t&0xfe)<<4)|(k<<4)
            for y in range(8):
                p,q=int(chr[b+y]),int(chr[b+8+y])
                for x in range(8):
                    c=(p>>(7-x)&1)|(q>>(7-x)&1)<<1
                    yy=k*8+y;xx=x
                    if at&0x80:yy=15-yy
                    if at&0x40:xx=7-x
                    if c:A[(80+dy+yy)%160,(80+dx+xx)%160]=(at&3)*4+c
    return A
def pal(n):return PAL[np.array(n.pal)&63]
if __name__=="__main__":
    n=Nes();sc=0
    for i in range(4000):
        n.ideal(0)
        if n.ram[0x18]==2 and n.ram[0x30]==7:break
    pickle.dump((n.chr.copy(),n.pal.copy(),n.ram.copy(),n.nt.copy()),open("play.pkl","wb"))
    P_=pal(n);chr=n.chr.copy();print([hex(x) for x in n.pal])
    W=16;S=np.zeros((7*56+0,W*56,3),"u1")+70
    for i in range(112):
        A=dots(chr,frame(0,i));c=P_[16+A];c[A==0]=(120,130,150)
        y,x=i//W*56,i%W*56;S[y:y+54,x:x+54]=c[48:102,54:108]
    Image.fromarray(S).resize((W*56*2,7*56*2),0).save("v_f.png")
