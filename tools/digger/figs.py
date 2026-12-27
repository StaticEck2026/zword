from dg import *
def digger(f,side=0):
    """frame -> array of colour numbers (0 = nothing) with its corner offset"""
    lay=w(3,(0x8824 if side else 0x8776)+2*f);n=pr(3,0x871f+f,1)[0];g=w(3,0x96aa+2*f)
    if n==0 or n>24:return None
    T=tiles(pr(3,g,16*n));L=[]
    for i in range(n):x,y=pr(3,lay+2*i,2);L.append((x-256 if x>127 else x,y-256 if y>127 else y))
    x0=min(x for x,y in L);y0=min(y for x,y in L);o=np.zeros((max(y for x,y in L)-y0+8,max(x for x,y in L)-x0+8),np.uint8)
    for (x,y),t in reversed(list(zip(L,T))):
        t=t[:,::-1] if side else t
        q=o[y-y0:y-y0+8,x-x0:x-x0+8];q[t>0]=t[t>0]
    return o,(x0,y0)
if __name__=="__main__":
    pal=PAL[[0x0f,0x18,0x27,0x37]].copy()
    C=cave(0);sp=C["pal"][16:20];print([hex(x) for x in C["pal"]]);pal=PAL[np.array(sp)&63].copy();pal[0]=(70,70,110)
    N=87;S=Image.new("RGB",(15*110,6*150),(40,40,60));d=ImageDraw.Draw(S)
    for f in range(N):
        q=digger(f)
        if q is None:print("none",f);continue
        a,off=q;im=Image.fromarray(pal[a]).resize((a.shape[1]*3,a.shape[0]*3),0);x,y=f%15*110,f//15*150;S.paste(im,(x+4,y+14));d.text((x,y),"%d %s %dx%d"%(f,off,a.shape[1],a.shape[0]),fill=(255,255,0))
    S.save("out/digger.png")
    for i in range(0x3a):
        p=w(3,0x8296+2*i);o=[]
        while True:
            a,b,c=pr(3,p,3)
            if a&0x80 or len(o)>40:break
            o.append((a,b,c));p+=3
        print("%02x"%i,o[:14])
