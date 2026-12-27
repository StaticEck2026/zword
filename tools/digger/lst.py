import pickle,glob,numpy as np;from op import *
prg=open("rom/digger.nes","rb").read()[16:];cov=0;calls=set()
for f in glob.glob("cov/h*.pkl"):r=pickle.load(open(f,"rb"));cov=cov|r[0];calls|=r[1]
tg={b for a,b in calls}
for b in range(4):
    o=open("v/b%d.txt"%b,"w");last=None;n=0
    for p in np.flatnonzero(cov[b*0x8000:b*0x8000+0x8000]&1):
        a=0x8000+int(p);m,k,v,l,raw=dec(prg,b,a);n+=1
        if last!=a:o.write("---- gap\n")
        if b*0x8000+int(p) in tg:o.write("\nsub_%04X:\n"%a)
        o.write("%04X  %-9s %s %s\n"%(a,raw.hex(" "),m,F[k]%v if l>1 else ""));last=a+l
    print(b,n,"vec",[hex(prg[b*0x8000+x]|prg[b*0x8000+x+1]<<8) for x in(0x7ffa,0x7ffc,0x7ffe)])
