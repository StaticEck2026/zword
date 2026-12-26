from sms import *
import random
w=lambda p:ROM[p]|ROM[p+1]<<8
B=lambda b,a:b*0x4000+(a&0x3fff)
NR=[6,21,14,17,21,21,18,3,3]
STAGE=[tuple(ROM[B(14,0xba4e)+6*i+k] for k in(0,1,2,5)) for i in range(43)]
def unlz(p):
    o=bytearray()
    while 1:
        c=ROM[p];p+=1
        for i in range(8):
            if c>>i&1:o.append(ROM[p]);p+=1
            else:
                v=w(p);p+=2
                if v==0:return bytes(o)
                d=0x1000-(v&0xfff)
                for k in range((v>>12)+3):o.append(o[-d])
def mapof(W,A):
    q=B(16,w(B(16,0x9e54)+2*W))+3*A;return unlz(B(ROM[q+2],w(q)))
WID={(W,A):len(mapof(W,A))//10 for W in range(9) for A in range(NR[W])}
def rnd_of(W,A):
    X={(3,15):3,(6,17):3,(3,9):2,(3,10):2,(4,8):1,(1,20):0,(5,17):2,(6,4):1,(6,5):1}      # rooms that belong to another round than their number says
    if (W,A) in X:return X[W,A]
    r=0
    for a,b,c,p in STAGE:
        if a==W and A>=c:r=max(r,b)
    return r
REC=0x2c579;NREC=104
def restore(s):
    for i in range(REC,REC+8*NREC):s.rom[i]=bytes([ROM[i]])
def boot():
    s=SMS()
    for i in range(3000):
        s.run(1,B1 if i>400 and i%60<4 else 0)
        if s.ram[0x60]==3:return s
    raise SystemExit("no start")
def enter(s,W,A,x=0x40,y=0x30,player=0,facing=0,rnd=None,cam=None):
    cols=WID[W,A];lim=max(0,(cols*16-256)//256)
    sc=min(max(0,x-128),lim*256) if cam is None else cam
    rec=bytes([0,sc&255,sc>>8,lim,facing,y&255,(x-sc)&255,A])
    for r in range(NREC):
        for i,v in enumerate(rec):s.rom[REC+8*r+i]=bytes([v])
    R=s.ram;R[0x90]=W;R[0x91]=rnd_of(W,A) if rnd is None else rnd;R[0x92]=A;R[0x71]=sc&255;R[0x72]=sc>>8;R[0x87]=player;R[0x8e]=0;R[0x240:0x680]=0;R[0x60]=2
    for r in range(600):
        s.fast(1)
        if R[0x60]==3 and R[0x92]==A and r>20:break
    return r
if __name__=="__main__":
    print(WID);s=boot();b=s.save();ims=[]
    for W,A,x,p in((0,1,200,0),(0,3,300,1),(1,1,300,0),(1,7,400,1),(2,2,300,0),(3,1,300,0),(4,2,400,1),(5,0,300,0),(6,1,300,0),(7,0,300,0),(8,0,200,0),(6,13,300,1)):
        s.load(b);r=enter(s,W,A,x,0x40,p);s.run(60);ims.append(s.img());print(W,A,r,s.ram[0x60],s.ram[0x92],[hex(v) for v in s.ram[0x70:0x79]],[hex(s.ram[0x340+32*i]) for i in range(26)])
    sheet(ims,4,"vis.png")
