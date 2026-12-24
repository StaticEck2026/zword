import re,pickle,collections,bisect,sys
ins,subs,refs,inl,calls=pickle.load(open("../../nhl/t4.pkl","rb"));s=sorted(subs)
c=collections.Counter();F=collections.Counter();T=0
for p in sys.argv[1:]:
    for a,n in re.findall(r"G ([0-9a-f]{8}) ([0-9a-f]{8})",open(p+".ser",errors="replace").read()):
        a=int(a,16);n=int(n,16);T+=0
        if a<0x100000 and not a==0x100000:c[a]+=n;F[s[bisect.bisect(s,a+15)-1]]+=n
t=9000*len(sys.argv[1:])
print("game total %.1f%%"%(100*sum(c.values())/t))
for f,n in F.most_common(45):print("%x %.2f%%  "%(f,100*n/t)+" ".join("%x:%.2f"%(a,100*m/t) for a,m in c.most_common(400) if s[bisect.bisect(s,a+15)-1]==f)[:200])
