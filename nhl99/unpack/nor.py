# the game's models (NOR) -> obj
import sys,os,glob,struct
def parse(p):
    d=open(p,'rb').read(); H=lambda o:struct.unpack_from('>H',d,o)[0]; S=lambda o,n:struct.unpack_from('>%dh'%n,d,o); nm=lambda o,n=8:d[o:o+n].split(b'\0')[0].decode('latin1')
    parts=[(nm(H(0x2e)+32*i),H(H(0x2e)+32*i+0x14),S(H(0x2e)+32*i+8,6),S(H(0x2e)+32*i+0x14,2)) for i in range(H(0x2c))]
    nv,ov=H(0x44),H(0x46); nt,ot=H(0x48),H(0x4a); ne,oe=H(0x4c),H(0x4e)
    V=[S(ov+6*i,3) for i in range(nv)]; T=[S(ot+4*i,2) for i in range(nt)]
    E=[]
    for i in range(ne):
        a,b,c=d[oe+3*i:oe+3*i+3]; E.append((a<<4|b>>4,(b&15)<<8|c))
    J=[nm(H(0x42)+12*i) for i in range(H(0x40))]; G=[]; X=[(d[H(0x36)+8*i:H(0x36)+8*i+8]) for i in range(H(0x34))]
    for g in range(H(0x30)):
        o=H(0x32)+40*g; q=H(o+18); tris=[]; buf=[]; jt=at=0
        while q<len(d):
            b=d[q]; k=b>>6
            if k==0:
                w=int.from_bytes(d[q:q+4],'big'); a,bb,c,e=w>>21&127,w>>14&127,w>>7&127,w&63; tris.append((buf[a],buf[c],buf[bb])); q+=4
                if w>>29&1: tris.append((buf[a],buf[e],buf[c]))
            elif k==1:
                s=(b&31)<<8|d[q+1]; n=d[q+2]; q+=3
                if b&32: buf[n]=(buf[n][0],s,buf[n][2])
                else:
                    buf[at:at+n]=[(*E[i],jt) for i in range(s,s+n)]; at+=n
            elif k==2: jt=b&63; q+=1
            else:
                c=b&63; q+=2 if c in(5,7) else 1
                if c==0: break
            if k==0: at=0
        G.append(dict(name=nm(o),tex=nm(o+8,4),raw=d[o+8:o+40],tris=tris))
    return dict(parts=parts,V=V,T=T,E=E,J=J,G=G,X=X,name=nm(0x1c,16),d=d,n=(nv,nt,ne))
if __name__=="__main__":
    for p in sys.argv[1:]:
        try: m=parse(p); print(p.split('/')[-1],m['name'],m['n'],'J',m['J'][:5],len(m['J']),'X',[x.hex() for x in m['X'][:3]],len(m['X']),[(g['name'],g['tex'],len(g['tris']),g['raw'][8:].hex()) for g in m['G'][:3]],[(a,c,b) for a,_,b,c in m['parts']][:3], 'maxv',max(e[0] for e in m['E']),'maxt',max(e[1] for e in m['E']))
        except Exception as e: print(p,'FAIL',repr(e), open(p,'rb').read()[0x1c:0x50].hex(' ',2))
