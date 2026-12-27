# peek.py PACKAGE-SUFFIX NAME [OUT]
import sys,zlib
sys.path.insert(0,'./tools')
import survey
I=survey.I
for q in I.files:
    if q.endswith(sys.argv[1].upper()) and q.endswith('.VPP'):
        for n,o,s,p in survey.entries(q)[0]:
            if n.lower()==sys.argv[2].lower() or sys.argv[2]=='*':
                if sys.argv[2]=='*': print(q,n,s,p); continue
                d=I.read(q,o,p); d=zlib.decompress(d) if p!=s else d
                if len(sys.argv)>3: open(sys.argv[3],'wb').write(d)
                print(q,n,s,p); print(d[:256].hex(' ',4)); print(bytes(c if 32<=c<127 else 46 for c in d[:256]).decode())
