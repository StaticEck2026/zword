import re,subprocess,collections,sys
F=collections.Counter();L=collections.Counter()
for p in sys.argv[1:]:
    P=[(int(a,16),int(n,16)) for a,n in re.findall(r"P ([0-9a-f]{8}) ([0-9a-f]{8})",open(p+".ser",errors="replace").read())]
    P=[(a,n) for a,n in P if 0x2e000<=a<0x4b5c0]
    o=subprocess.run(["m68k-linux-gnu-addr2line","-f","-e",f"../out/t_{p}/hostg.elf"],input="\n".join("%x"%(a+8) for a,n in P),text=True,capture_output=True).stdout.splitlines()
    for (a,n),f,l in zip(P,o[0::2],o[1::2]):F[f]+=n;L[(f,l.split("/")[-1].split(" ")[0])]+=n
t=sum(int(n,16) for p in sys.argv[1:] for a,n in re.findall(r"P ([0-9a-f]{8}) ([0-9a-f]{8})",open(p+".ser",errors="replace").read()))/len(sys.argv[1:])*len(sys.argv[1:])/100
print(" ".join("%s:%.1f"%(k,v/t) for k,v in F.most_common(45)));print()
print("\n".join("%-34s %-14s %.2f"%(k+(v/t,)) for k,v in L.most_common(60)))
