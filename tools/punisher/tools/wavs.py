import sys,struct,zlib,collections
sys.path.insert(0,'./tools')
import survey,iso
I=iso.Iso('./iso/game.iso'); C=collections.Counter(); ex={}
for q in I.files:
    if not q.endswith('.VPP'): continue
    try: E=survey.entries(q)
    except Exception as e: print(q,e); continue
    for n,o,s,p in E[0]:
        if n.lower().endswith('.wav'):
            d=I.read(q,o,min(p,600))
            if p!=s: d=zlib.decompressobj().decompress(d,200)
            i=d.find(b'fmt '); k=struct.unpack_from('<HHIIHH',d,i+8); t=(k[0],k[1],k[2],k[4],k[5]); C[t]+=1; ex.setdefault(t,(q,n,s,p))
for t,n in C.most_common(): print(t,n,ex[t])
