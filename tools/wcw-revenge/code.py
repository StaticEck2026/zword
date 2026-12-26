import json,glob,os,csv,collections
from mips import *
from mkelf import fnstarts,end
O="out/complete/code/";os.makedirs(O+"c",exist_ok=True);os.makedirs(O+"asm",exist_ok=True);os.makedirs(O+"bin",exist_ok=True)
NM={"m":("main","engine, always loaded"),"a":("menus","title, menus, intro, credits, entrances"),"b":("match","the match itself")}
rows=[];stat=collections.Counter()
for s in "mab":
    b,lo,hi=SEG[s][:3];e=end(s);F=sorted(f for f in fnstarts(s) if f<e);nm=NM[s][0];parts=[]
    for f in F:
        j=json.load(open("dc/%s_%08X.json"%(s,f)));p=j.get("pseudocode");p=p if isinstance(p,str) else (p or {}).get("text") or "\n".join(x if isinstance(x,str) else x.get("text","") for x in (p or []))
        st=j.get("analysis_status","none") if p else "none";stat[st]+=1;n=(F[F.index(f)+1] if F.index(f)+1<len(F) else e)-f
        parts.append("// ==== %08X  %d bytes  (%s) ====\n%s\n"%(f,n,st,p or "// no result; see the assembly"));rows.append(["%08X"%f,nm,n,st,"c/%s_%03d.c"%(nm,(len(parts)-1)//60)])
    for k in range(0,len(parts),60):open(O+"c/%s_%03d.c"%(nm,k//60),"w").write("// %s segment (%s), part %d\n\n"%(nm,NM[s][1],k//60+1)+"\n".join(parts[k:k+60]))
    W=list(words(s));fs=set(F)
    with open(O+"asm/%s.asm"%nm,"w") as h:
        h.write("; %s segment: RAM %08X, ROM %06X-%06X, code ends %08X\n"%(nm,b,lo,hi,e));a=b;t=dis(b,s,e-b)
        L=t if isinstance(t,list) else str(t).split("\n")
        h.write("\n".join(map(str,L[:3]))+"\n") if 0 else None
        globals()["L_"+s]=L
        for x in L:
            ad=x[0] if isinstance(x,tuple) else None
            if ad in fs:h.write("\nf_%08X:\n"%ad)
            h.write(("%08X  %08X  %s\n"%(ad,W[(ad-b)//4],x[1] if len(x)==2 else " ".join(map(str,x[1:])))) if ad else str(x)+"\n")
    open(O+"bin/%s_%08X.bin"%(nm,b),"wb").write(D[lo:hi])
w=csv.writer(open(O+"functions.csv","w",newline=""));w.writerow("address segment bytes status file".split());w.writerows(rows);print(len(rows),stat)
