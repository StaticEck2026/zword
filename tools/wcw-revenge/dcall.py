import subprocess,sys,json,os
from mips import *
from mkelf import fnstarts,end
from concurrent.futures import ThreadPoolExecutor
Z=os.environ.get("ZWORD","zword")
J=[]
for s,e in(("m","ra"),("a","ra"),("b","rb")):
    for f in sorted(x for x in fnstarts(s) if x<end(s)):J.append((s,e,f))
def run(j):
    s,e,f=j;p="dc/%s_%08X.json"%(s,f)
    if os.path.exists(p):return
    r=subprocess.run([Z,"decompile",e+".elf",hex(f),"--store",".zw_"+e,"--no-debug-info","--budget-ms","20000"],capture_output=True,text=True)
    open(p,"w").write(r.stdout or json.dumps({"error":r.stderr[-500:]}))
if __name__=="__main__":
    os.makedirs("dc",exist_ok=True);print(len(J));list(ThreadPoolExecutor(3).map(run,J))
