from spr import *
s=boot();pal=rgbpal(s.ram[0x40:0x60]);used={}
maps=collections_maps={}
for st,ptr,last,start,a,b,pl in mickey():
    for i in range((last+1) if st!=21 else 3):
        q=w(pl+2*i);fid,src=ROM[q],w(q+1);used[(4 if fid&128 else 3)*0x4000+(src&0x3fff)]=(st,i)
        m=w(B7(ptr)+4*i+2) if st!=21 else w(B7(ptr)+2)
        if okmap(m):maps.setdefault(tuple(smap(m)[1]),0);maps[tuple(smap(m)[1])]+=1
ad=sorted(used);print("X",len(ad),[hex(a) for a in ad][:80]);print("X maps",len(maps))
gaps=[];E=ad+[0x14000]
free=[]
def raw(a,n):
    b=np.frombuffer(ROM[a:a+n*24],"u1").reshape(-1,8,3);b=np.unpackbits(b,axis=2).reshape(-1,8,3,8);return b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2
for a,k in((0xdb00,56),(0xf4e0,10),(0x10cc0,14),(0x13600,60),(0x13e00,20)):
    t=raw(a,k);im=np.zeros((16*2,8*32,3),"u1")+110
    for i in range(0,k-1,2):
        g=np.vstack([t[i],t[i+1]]);z=pal[g+16].copy();z[g==0]=110;im[(i//2)//32*16:(i//2)//32*16+16,(i//2)%32*8:(i//2)%32*8+8]=z
    free.append(Image.fromarray(im))
sheet(free,1,"unm.png",5)
