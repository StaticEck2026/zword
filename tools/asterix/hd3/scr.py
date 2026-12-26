import pickle,numpy as np
def tiles(e):
    "the picture of the tiles alone: colour numbers 0..31, and the map"
    v=np.frombuffer(e["v"],"u1");r=np.frombuffer(e["r"],"u1");T=v[:0x3800].reshape(-1,8,4)
    d=sum(((T[:,:,k,None]>>np.arange(7,-1,-1))&1)<<k for k in range(4));n=v[0x3800:0x3f00].reshape(28,32,2);e16=n[...,0]|n[...,1].astype(int)<<8
    o=np.zeros((224,256),int)
    for y in range(28):
        for x in range(32):
            q=e16[y,x];t=d[q&511]
            if q&0x200:t=t[:,::-1]
            if q&0x400:t=t[::-1]
            o[y*8:y*8+8,x*8:x*8+8]=t+(16 if q&0x800 else 0)
    o=np.roll(np.roll(o,-int(r[9]),0),int(r[8]),1);return o[:192],e16
def pal(e):c=np.frombuffer(e["c"],"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
def pic(e):o,_=tiles(e);return pal(e)[o]
def load():
    R={}
    for i in range(3):R.update(pickle.load(open("cap%d.pkl"%i,"rb")))
    return R
