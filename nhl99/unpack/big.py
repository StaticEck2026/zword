import struct,sys,os
def big(d,o):
    assert d[o:o+4]==b'BIGF'; n=struct.unpack_from('>I',d,o+8)[0]; p=o+16; r=[]
    for i in range(n):
        a,s=struct.unpack_from('>II',d,p); e=d.index(0,p+8); r.append((d[p+8:e].decode('latin1'),a,s)); p=e+1
    return r
def walk(d,o=0x91690,pre=''):
    for n,a,s in big(d,o):
        b=d[o+a:o+a+s]
        if b[:4]==b'BIGF': yield from walk(d,o+a,pre+n+'/')
        else: yield pre+n,o+a,b
if __name__=='__main__':
    from collections import Counter
    d=open(sys.argv[1],'rb').read(); c={}
    for n,o,b in walk(d):
        e=n.rsplit('.',1)[-1].lower(); c.setdefault(e,[0,0,Counter(),[]]); c[e][0]+=1;c[e][1]+=len(b); c[e][2][b[:4]]+=1; c[e][3].append(n)
    for e,v in c.items(): print(e,v[0],v[1],v[2].most_common(5),v[3][:4])
