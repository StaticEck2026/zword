# organ music (MIDx: delta, event, delta, event ...) -> standard midi files
import glob,os,sys
TICKS=int(sys.argv[1]) if len(sys.argv)>1 else 100
def parse(d):
    o=4; E=[]; t=0
    while o<len(d):
        t+=d[o]; s=d[o+1]; o+=2
        if s==0xf0 and d[o]==0x2f: return E,t,len(d)-o
        if s==0xff and d[o]==0xf8: o+=1; continue
        if s==0xf0 and d[o]!=0x2f: n=d[o+1] if d[o]!=0x51 else 3; print('meta',d[o:o+6].hex()); o+=1; continue
        if s<0x80: raise Exception('status %02x at %x'%(s,o-1))
        n=1 if s>>4 in(12,13) else 2; 
        if s>=0xf0: raise Exception('sys %02x at %x: %s'%(s,o-1,d[o-6:o+8].hex(' ',1)))
        E.append((t,bytes([s])+d[o:o+n])); o+=n
    return E,t,None
def var(v):
    r=[v&127]; v>>=7
    while v: r.insert(0,v&127|128); v>>=7
    return bytes(r)
if __name__=="__main__":
    import collections; os.makedirs('open/music',exist_ok=True); R=collections.Counter(); K=collections.Counter()
    for f in sorted(glob.glob('un/files/*.eam')):
        n=os.path.basename(f)[:-4]
        try: E,t,left=parse(open(f,'rb').read())
        except Exception as e: print(n,e); continue
        R[left]+=1; b=b'\0\xff\x51\x03'+(1000000).to_bytes(3,'big'); l=0
        for a,e in E: b+=var(a-l)+e; l=a; K[e[0]>>4]+=1; K['prog',e[1]]+=(e[0]>>4==12)
        b+=b'\0\xff\x2f\0'; open('open/music/%s.mid'%n,'wb').write(b'MThd\0\0\0\6\0\0\0\1'+TICKS.to_bytes(2,'big')+b'MTrk'+len(b).to_bytes(4,'big')+b)
    print(R,K)
