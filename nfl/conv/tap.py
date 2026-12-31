import struct,re,collections,numpy as np
def runs(f):
    d=open(f,'rb').read();i=0;cur=None
    while i<len(d):
        c=d[i:i+1]
        if c==b'S':
            t=d[i+1:i+2001].decode('cp437');i+=2001;cur=dict(text=[t[k*80:k*80+80] for k in range(25)],f=[])
        elif c==b'F':
            t=struct.unpack_from('<Q',d,i+1)[0];q=np.frombuffer(d,'<i2',70,i+9);i+=9+140
            if cur: cur['f'].append((t,q[:69].reshape(23,3)[:,1:].copy(),int(q[69])))
        elif c==b'E':
            i+=1
            if cur: yield cur
            cur=None
        else: raise Exception((i,c))
if __name__=='__main__':
    import sys
    R=list(runs(sys.argv[1]));print(len(R))
    for r in R[:3]:
        print('\n'.join(x for x in r['text'] if x.strip()));t0=r['f'][0][0]
        for t,q,l in r['f'][:6]+r['f'][6::12]: print(t-t0,l,q[[2,5,6,7,8,9,10,22]].tolist())
