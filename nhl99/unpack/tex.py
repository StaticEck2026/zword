# the game's pictures (SHPN) -> png
import sys,os,glob,numpy as np
from PIL import Image
def b(d,o,n=4): return int.from_bytes(d[o:o+n],'big')
def pal(d,o,n):
    v=np.frombuffer(d[o:o+2*n],'>u2').astype(int); e=lambda s:((v>>s&31)*255+15)//31
    return np.stack([e(11),e(6),e(1),(v&1)*255],1).astype(np.uint8)
def load(p):
    d=open(p,'rb').read(); assert d[:4]==b'SHPN'; out=[]; n=b(d,8); last=None; E=[(d[16+8*i:20+8*i],b(d,20+8*i)) for i in range(n)]
    shared=next((pal(d,o+16,b(d,o+4,2)) for m,o in E if d[o]==0x27),None)
    for m,o in E:
        o0=o; P=None; notes=[]
        while True:
            t,nx=d[o],b(d,o+1,3)
            if t==0x27: P=pal(d,o+16,b(d,o+4,2))
            elif t in(0x6f,0x7c): notes.append((t,d[o+4:o+nx if nx else o+16].hex()))
            if not nx: break
            o+=nx
        t,nx,w,h=d[o0],b(d,o0+1,3),b(d,o0+4,2),b(d,o0+6,2); name=m.decode('latin1').strip('\0 ')
        if t==0x27: out.append((name,None,(P if P is not None else shared),notes,(w,h))); continue
        end=o0+nx if nx else min([x for _,x in E if x>o0]+[len(d)]); raw=np.frombuffer(d[o0+16:end],np.uint8); q=P if P is not None else shared
        if t==0x66: a=raw; row=(w+7)//8*8; 
        else: a=np.stack([raw>>4,raw&15],1).ravel(); row=(w+15)//16*16
        if row*h>len(a): row=w if t==0x66 else w+(w&1)
        a=a[:row*h].reshape(h,row)[:,:w]
        if t==0x61: im=np.stack([a*17]*3+[np.full_like(a,255)],2).astype(np.uint8)
        elif q is None: im=np.stack([a*(1 if t==0x66 else 17)]*3+[np.full_like(a,255)],2).astype(np.uint8)
        else: q=np.vstack([q,np.zeros((256-len(q),4),np.uint8)]) if len(q)<256 else q; im=q[a]
        out.append((name,im,q,notes,(w,h)))
    return out
if __name__=="__main__":
    k=0; bad=[]
    for p in sorted(glob.glob('un/files/**/*',recursive=True)):
        if not p.lower().endswith('.nsh'): continue
        try: L=load(p)
        except Exception as e: bad.append((p,repr(e),os.path.getsize(p))); continue
        q='open/textures/'+p[9:].rsplit('.',1)[0]; os.makedirs(q,exist_ok=True); used=set()
        for i,(n,im,pl,notes,_) in enumerate(L):
            if im is None: continue
            n="".join(c if c.isalnum() or c in '-_!' else '%%%02x'%ord(c) for c in n) or 'x'; s=n
            while s.lower() in used: s+='_'
            used.add(s.lower()); Image.fromarray(im,'RGBA').save('%s/%s.png'%(q,s)); k+=1
    print(k,'pictures'); print(*bad[:20],sep='\n')
