# compact view of the listing: v.py FROM TO (hex)
import sys,re
a,b=(int(x,16) for x in sys.argv[1:3]);o=[];cur=""
for l in open("all.txt"):
    if l[0]=="L":
        p=int(l[1:6],16)
        if a<=p<b:
            if cur:o.append(cur);cur=""
            cur="%05x<%s: "%(p,",".join(x for x in l.split("<-")[1].split()[:4]))
        continue
    p=int(l[:5],16)
    if not a<=p<b:continue
    if " db " in l[:10]:
        if cur:o.append(cur);cur=""
        o.append(l.strip().replace(" db ","db").replace(" ","") if 0 else l.strip()[:75]);continue
    t=l[17:].strip().replace("ld ","").replace("$","")
    if not cur:cur="%05x: "%p
    cur+=t+"; "
    if re.match(r"(jp |jr |ret|rst|jp$)",t) and "z" not in t.split(",")[0][-2:] or len(cur)>150:o.append(cur);cur=""
if cur:o.append(cur)
print("\n".join(o))
