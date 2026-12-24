from rmap import *
def planes(f):
    pal,t,L,_,_=load(f);d=[]
    for w,h,n,a in L:
        a=a.reshape(-1);d.append([a[k*w*h:(k+1)*w*h].reshape(h,w) for k in range(n//2)])
    return pal,t,d
def P(pal,t,p): return draw(pal,t,p[:,:,None],2)
if __name__=="__main__":
    import collections
    for i in list(range(1,11))+["BONUS"]:
        f=f"raw/LEVEL{i}.MAP" if i!="BONUS" else "raw/BONUS.MAP"
        pal,t,d=planes(f)
        for k,L in enumerate(d):
            for j,p in enumerate(L):
                c=collections.Counter(p.ravel().tolist())
                if len(L)==4 and j>1 : print(i,k,j,p.shape,len(c),"flags",{hex(x&0xf800) for x in c},"vals",sorted({x&0x7ff for x in c})[:70])
        if len(d[0])==4:
            a=P(pal,t,d[0][0]);b=P(pal,t,d[0][1]);a=np.where(b,b,a);im=Image.fromarray(a,"P");im.putpalette(pal.tobytes());im.convert("RGB").save(f"m/L{i}.png")
