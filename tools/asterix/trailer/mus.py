import struct,sys,glob,numpy as np
def notes(f):
    d=open(f,"rb").read();at=0;L=[0]*3;V=[15]*4;ch=0;out=[]
    while at<len(d):
        n,=struct.unpack_from("<I",d,at)
        for v in d[at+4:at+4+n]:
            if v&128:ch=v>>4&7
            c=ch>>1
            if ch&1:V[c]=v&15
            elif c<3:L[c]=L[c]&0x3f0|v&15 if v&128 else L[c]&15|(v&63)<<4
        at+=4+n;out.append(L[:]+V[:])
    return np.array(out)
for f in["menu.o"]+sorted(glob.glob("o*.o")):
    a=notes(f);L,V=a[:,:3],a[:,3:]
    p=np.where((L>1)&(V[:,:3]<14),np.round(12*np.log2(3546893/32/np.maximum(L,2)/440)+69),0).astype(int)
    on=np.zeros(len(a));
    for c in range(4):on[1:]+=((V[1:,c]<V[:-1,c]-2)|((p[1:,c]!=p[:-1,c])&(p[1:,c]>0) if c<3 else False))
    o=(on>0).astype(float);z=o-o.mean();ac=np.correlate(z,z,"full")[len(z)-1:]/max((z*z).sum(),1e-9)
    big=np.argsort(-ac[8:120])[:6]+8;loop=np.argmax(ac[400:3500])+400 if len(ac)>1000 else 0
    first=[int(x) for x in p[np.flatnonzero(np.diff(p[:,0],prepend=0)),0] if x][:14]
    s=(V<14).any(1);q=[round(float(o[i:i+250].mean()*50),1) for i in range(0,len(o),500)]
    print(f,len(a),"onsets/s",round(o.mean()*49.7,1),"beats",sorted(big.tolist()),"loop",loop,round(float(ac[loop]),2),"first",first,"silent",round(1-float(s.mean()),2),"\n    ",q)
