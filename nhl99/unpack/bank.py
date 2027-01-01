# sound banks (BNKb, PT) -> list of samples
import glob
def g(d,o,n=4): return int.from_bytes(d[o:o+n],'big')
def bank(p):
    d=open(p,'rb').read(); n=g(d,6,2); out=[]
    for i in range(n):
        x=g(d,20+4*i)
        if not x: continue
        o=20+4*i+x+4; cur={}; lay=[]; head={}
        while True:
            t=d[o]
            if t==0xff: lay.append({**head,**cur}); break
            if t==0xfe: lay.append({**head,**cur}); cur={}; o+=1; continue
            if t==0xfc or t==0xfd: o+=1; continue
            l=d[o+1]; cur[t]=d[o+2:o+2+l]; o+=2+l
        out.append((i,lay))
    return d,out
if __name__=="__main__":
    import collections
    for p in sorted(glob.glob('un/files/*.bnk')):
        d,S=bank(p); C=collections.Counter(); ex={}
        for i,L in S:
            for a in L:
                c=('83',a.get(0x83,b'-').hex() if 0x83 in a else '-','rate',int.from_bytes(a.get(0x84,b''),'big') or '-','book' if 0x8f in a else '','ch',a.get(0x82,b'').hex()); C[c]+=1; ex.setdefault(c,(i,{'%02x'%k:v.hex()[:40] for k,v in a.items()}))
        print(p.split('/')[-1],len(S)); [print('   ',v,k,ex[k]) for k,v in C.items()]
