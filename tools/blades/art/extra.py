"""the scenes seen close: chapter 6 the shot, 7 the fight (picture, what, over, seats), 8 their figures, 9 the people of the fight"""
from near import *
ORDER2="stand cheer fist clap cap".split()
def add(CH,u16,fig,g):
    # the screens on the boards: rink, shot, fight; per dot how far along and which row, twice as big in the fight
    a,w,_=front();y,x=np.mgrid[0:H2,0:W2];k=(y>=35)&(y<43)&(a==N['white']);B1=(np.where(k,x+1+4096,0),np.where(k,y-35,0))
    a,w,_=ring();k=(y>=132)&(y<150)&(a==N['white']);B2=(np.where(k,x//2+1+4096,0),np.where(k,(y-132)//2,0))
    CH[15]=b''.join(u.astype('<u2').tobytes()+v.astype('u1').tobytes() for u,v in((g['led'],g['row']),B1,B2))
    KEY=".hsctdemwag"
    for ch,(o,w,L) in((6,front()),(7,ring())):CH[ch]=u16(W2,H2)+o.tobytes()+w.tobytes()+u16(len(L))+b"".join(u16(x,y)+bytes([h,s,c,k]) for x,y,h,s,c,k in L)
    A={n:fighter(n) for n in BOX};A.update({n:goalie(n) for n in(1,2,3,4,5,6,7,8,9,0x14)});A.update({n:puck(n) for n in(0xa,0xb,0xc,0x15,0x16,0x17,0x19,0x1a,0x1b)})
    CH[8]=bytes([len(A)])+b"".join(bytes([n])+fig(*A[n]) for n in sorted(A))
    Q=big_people();CH[9]=b"".join(bytes(KEY.index(v) for v in Q[n].ravel()) for n in ORDER2)
    CH[10]=open(D+"/../shotmap.bin","rb").read()
    # 16 the ice machine: two pictures of the game (from the left; the way back is turned), its colours with one light and one dark step
    Z=np.load(D+"/../zam.npy",allow_pickle=True)[:2];C3={15:("10121e",)*3,32:("f4f6fa","ffffff","ccd6e6"),0:("7482a4","98a6c4","56607e"),22:("d02c38","f05a5c","94182c"),26:("1c8c50","3cb470","10603c"),1:("3c5cc0","6488e0","283c8c"),40:("ffd838","fff0a0","d09818")}
    K=sorted(C3);b=bytes([3*len(K)])+b"".join(hexc(c).astype("u1").tobytes() for k in K for c in C3[k])
    for a in Z:
        a=np.asarray(a).astype(int);q=np.pad(a,1,constant_values=255);o=np.zeros(a.shape,int)
        for i,k in enumerate(K):
            m=a==k;up=q[:-2,1:-1]!=k;dn=q[2:,1:-1]!=k;o[m]=1+3*i;o[m&dn]=3+3*i;o[m&up&~dn]=2+3*i
        b+=u16(a.shape[1],a.shape[0])+o.astype("u1").tobytes()
    CH[16]=b
