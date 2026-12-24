import re,sys
for n in sys.argv[1:]:
    v=[[int(x,16) for x in re.findall("[0-9a-f]{8}",l)] for l in open("d"+n+".ser",errors="replace") if l.startswith("DET ")];v=[q for q in v if len(q)>=7]
    if not v:print(n,"no data");continue
    q=v[-1];k=q[0]-30;print("%-10s %d pics: %.0f lines (%.2f frames), busy %.0f  [%s]  states %s"%(n,k,q[1]/k,q[1]/k/262,(q[1]-q[2])/k," ".join("%.0f"%((b[1]-a[1]-b[2]+a[2])/400) for a,b in zip([[30,0,0]]+v,v))," ".join("%08x"%(x[6]^x[5]^(x[7]*3&0xffffffff if len(x)>7 else 0)) for x in v)))
