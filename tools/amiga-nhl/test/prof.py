import sys,re,subprocess,collections
p=sys.argv[1];S=sorted((int(a,16),n) for a,_,n in(l.split()[-3:] for l in subprocess.check_output(["m68k-linux-gnu-nm",f"../out/t_{p}/host.elf"],text=True).splitlines() if len(l.split())==3))
t=0;F=collections.Counter();G=collections.Counter()
for a,n in re.findall(r"P ([0-9a-f]{8}) ([0-9a-f]{8})",open(p+".ser",errors="replace").read()):
    a=int(a,16);n=int(n,16);t+=n
    if 0x2e000<=a<0x4b5c0:F[[x[1] for x in S if x[0]<=a+32][-1]]+=n
    else:F["GAME"]+=n;G[a if a<0x20000 and a<0x10000 else a]+=n
print(t);print(" ".join("%s:%.1f%%"%(k,v*100/t) for k,v in F.most_common(28)));print(" ".join("%x:%.1f"%(k,v*100/t) for k,v in G.most_common(45)))

if len(sys.argv)>2:
    d=subprocess.check_output(["m68k-linux-gnu-objdump","-d","--no-show-raw-insn","-m","68020",f"../out/t_{p}/host.elf"],text=True).splitlines()
    P={int(a,16):int(n,16) for a,n in re.findall(r"P ([0-9a-f]{8}) ([0-9a-f]{8})",open(p+".ser",errors="replace").read())}
    c="";seen=set()
    for l in d:
        m=re.match(r"[0-9a-f]+ <(.*)>:",l)
        if m:c=m[1];continue
        m=re.match(r"\s*([0-9a-f]+):\s*(.*)",l)
        if m and c==sys.argv[2]:
            k=int(m[1],16)&~15;print(l[:70].expandtabs().ljust(75),P.get(k,"") if k not in seen else "");seen.add(k)
