from views import *;import rink0
z=np.load("rink0.npz");R=z["R"];n=4+61440+8192+2048+32+2048;seen={}
CT=z["c"]
for f in sorted(glob.glob("cov/view*.bin")):
    for r in np.fromfile(f,"u1").reshape(-1,n):
        ram=r[-2048:]
        if r[3] not in(2,5) or ram[0x32]!=0 or r[2]in(0,1):continue
        cx=int(ram[0x40])+256*int(ram[0x41]);cy=int(ram[0x42]);b,c=rink0.back(r)
        q=np.vstack([b,b])[cy:cy+240][:,(np.arange(256)+cx)%512];h=min(240,290-cy);w=min(256,840-cx)
        a=c[q[:h,:w]];e=c[R[cy:cy+h,cx:cx+w]];Y=np.arange(h)+cy;d=(a!=e)&((Y>66)&(Y<250))[:,None]
        d[:, :max(0,150-cx)]=0;d[:,max(0,690-cx):]=0
        m=d.sum()
        k=(int(r[3]),int(r[2]),int(r[1]),int(r[0]),m//2000)
        if m>150 and k not in seen:seen[k]=(m,r[4:4+61440].reshape(240,256),c,[hex(int(ram[i])) for i in(0x36,0x6c,0x30,0x31)])
print(len(seen))
K=sorted(seen);S=Image.new("RGB",(8*256,-(-len(K)//8)*254));d=ImageDraw.Draw(S)
for i,k in enumerate(K):
    m,o,c,t=seen[k];S.paste(Image.fromarray(PAL[o&63].astype("u1")),(i%8*256,i//8*254+12));d.text((i%8*256,i//8*254),"%x %x %x %x m%d "%(*k[:4],m)+" ".join(t),fill=(255,255,0))
S.save("v_o.png");print(S.size)
