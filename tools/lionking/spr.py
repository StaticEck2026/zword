import numpy as np,struct,glob,os
def mch(f):
    d=open(f,"rb").read();n,=struct.unpack_from("<H",d,0);F=[];used=0
    for i in range(n):
        w,h,o,z=struct.unpack_from("<HHHH",d,2+i*8);o|=z<<16
        a=np.zeros((h,w),"u1");m=np.zeros((h,w),bool);p=o;err=0
        while p<len(d) and d[p]!=255:
            x,y,k=d[p],d[p+1],d[p+2];p+=3
            if k==0: err|=1
            if y>=h or x+k>w or p+k>len(d): err|=2;p+=k;continue
            a[y,x:x+k]=np.frombuffer(d,"u1",k,p);m[y,x:x+k]=True;p+=k
        if p>=len(d): err|=4
        used=max(used,p+1);F.append((w,h,o,a,m,err))
    return F,len(d)-used
if __name__=="__main__":
    from mp import load
    pals={os.path.basename(f)[:-4]:load(f)[0] for f in sorted(glob.glob("raw/*.MAP"))}
    k=list(pals);A=np.stack([pals[x] for x in k]);
    print(k);
    for i in range(0,256,16): print("%02x"%i," ".join(str(len(np.unique(A[:12,c],axis=0))) for c in range(i,i+16)))
    tot=0;ix={}
    for f in sorted(glob.glob("raw/*.MCH")):
        F,l=mch(f);tot+=len(F);e=[x[5] for x in F if x[5]];u=np.unique(np.concatenate([x[3][x[4]] for x in F])) ;ix[f]=u
        if e or l: print("!!",f,len(F),"err",e[:5],"left",l,F[0][:3])
    print("files",len(ix),"frames",tot)
    for f,u in ix.items(): print(os.path.basename(f)[:-4],f"{u.min():x}-{u.max():x}" if len(u) else "-",end="; ")
