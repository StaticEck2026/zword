BASE=256
"""the whole rink out of the game's own map: rink0.npz (colour numbers 0..63, dots as set*4+colour)"""
from views import *;import pickle
R=np.full((330,860),255,"u1");N_=np.zeros((330,860),"u1");seen=0
V={};n=4+61440+8192+2048+32+2048;rows=[]
for f in sorted(glob.glob("cov/view*.bin")):
    for r in np.fromfile(f,"u1").reshape(-1,n):
        ram=r[-2048:]
        if r[3] in(2,5) and r[2] in(5,6,7,8,9) and ram[0x32]==0:rows.append(r)
print(len(rows));cams=set();last=None
def back(r):
    t=r[4+61440:4+61440+8192];m=r[4+61440+8192:4+61440+8192+2048];c=r[4+61440+8192+2048:][:32]
    b=np.unpackbits(t.reshape(512,2,8),axis=-1).reshape(512,2,8,8);T=b[:,0]|b[:,1]<<1
    out=np.zeros((240,512),"u1")
    for k in(0,1):
        nt=m[k*1024:k*1024+960].reshape(30,32).astype(int);at=m[k*1024+960:k*1024+1024].reshape(8,8)
        for bank in(1,):
            pic=T[nt+BASE].transpose(0,2,1,3).reshape(240,256)
        A=np.zeros((30,32),int)
        for y in range(30):
            for x in range(32):A[y,x]=at[y//4,x//4]>>((y//2%2)*4+(x//2%2)*2)&3
        out[:,k*256:k*256+256]=pic+np.where(pic>0,4*A.repeat(8,0).repeat(8,1),0)
    return out,c
if __name__=="__main__":
    BASE=256;C=np.zeros((290,840,16),"u2");cols=None;good=0
    for r in rows:
        ram=r[-2048:];b,c=back(r);old=r[4:4+61440].reshape(240,256);cx=int(ram[0x40])+256*int(ram[0x41]);cy=int(ram[0x42])
        ix=(np.arange(256)+cx)%512;q=np.vstack([b,b])[cy:cy+240][:,ix]
        if (c[q]==old).mean()<.9:continue
        good+=1;yy,xx=np.mgrid[0:240,0:256];m=(yy+cy<290)&(xx+cx<840)&(c[q]==old);np.add.at(C,(yy[m]+cy,xx[m]+cx,q[m]),1)
        if ram[0x18]==5 and ram[0x30]==7:cols=c
    print(good);R=C.argmax(-1).astype("u1");n=C.sum(-1);np.savez("rink0.npz",R=R,n=n,c=cols);print((n==0).any(0).nonzero()[0],(n==0).any(1).nonzero()[0],[hex(x) for x in cols])
    im=PAL[cols[R]&63].astype("u1");im[n==0]=(255,0,255);Image.fromarray(im).resize((840*2,290*2),0).save("v_r.png")
