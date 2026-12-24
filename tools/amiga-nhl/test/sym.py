import sys,re,subprocess,os
o=os.environ.get("NHLOUT",os.path.dirname(os.path.abspath(__file__))+"/../out/")+"host.elf"
S=sorted((int(a,16),n) for a,_,n in(l.split()[-3:] for l in subprocess.check_output(["m68k-linux-gnu-nm",o],text=True).splitlines() if len(l.split())==3))
def f(m):
    v=int(m[0],16)
    if 0x2e000<=v<0x4b7a0 or 0x1ec000<=v<0x200000:
        b=[x for x in S if x[0]<=v][-1];return "%s+%x"%(b[1],v-b[0]) if v-b[0] else b[1]
    return m[0].lstrip("0") or "0"
for l in sys.stdin:print(re.sub(r"\b[0-9a-f]{8}\b",f,l),end="")
