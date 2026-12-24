from mp import *;import sys
def draw(pal,t,a,n,back=None,order=(0,1,2,3)):
    T=np.concatenate([np.zeros((1,8,8),"u1"),t]);v=np.stack([T,T[:,::-1],T[:,:,::-1],T[:,::-1,::-1]])
    def lay(w): 
        i=np.minimum(w&0xfff,len(T)-1);f=(w>>14)&3
        g=v[f,i];h,wd=w.shape
        return g.transpose(0,2,1,3).reshape(h*8,wd*8)
    if n==2: return lay(a[:,:,0])
    h,w,k=a.shape;b=np.zeros((h*2,w*2),"u2") if n==8 else None
    if n==8:
        for q,o in enumerate(order): b[o>>1::2,o&1::2]=a[:,:,q]
        return lay(b)
if __name__=="__main__":
    for f in sorted(glob.glob("raw/*.MAP")):
        nm=os.path.basename(f)[:-4];pal,t,L,_,_=load(f)
        for i,(w,h,n,a) in enumerate(L):
            if n==4: a=a.reshape(h,w*2,1);n=2
            im=Image.fromarray(draw(pal,t,a,n),"P");im.putpalette(pal.tobytes());im.save(f"m/{nm}_{i}.png",transparency=None);print(nm,i,im.size)
