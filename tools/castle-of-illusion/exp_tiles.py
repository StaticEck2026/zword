import pickle,sys,csv,os
import numpy as np
from PIL import Image
import fmt,rooms as R
OUT=sys.argv[1]+"/graphics/tiles";os.makedirs(OUT,exist_ok=True)
G=pickle.load(open("tset.pkl","rb"));U={}
for (a,v,b),(ctx,c) in G.items():U.setdefault((b,a),[]).append((ctx,v,c))
rows=[];tot=0
def png(d,c,path):
    T=R.tiles(d);n=len(T);W=16;im=np.zeros(((n+W-1)//W*8,W*8),"u1")
    for i,t in enumerate(T):im[i//W*8:i//W*8+8,i%W*8:i%W*8+8]=t
    P=Image.fromarray(im,"P");P.putpalette([int(x) for x in R.pal(c).reshape(-1)]);P.resize((W*16,im.shape[0]*2),0).save(path);return n
for (b,a),L in sorted(U.items()):
    p=fmt.phys(b,a);d,e=fmt.rle(p,4);v=L[0][1];c=L[0][2] or bytes(range(32))
    spr=v<0x2000;pal=c[16:] if spr else c[:16]
    if len(set(pal))<4:pal=max((x[2] for x in L if x[2]),key=lambda q:len(set(q)))[16 if spr else 0:][:16]
    nm="tiles_%05X"%p;n=png(d,pal,"%s/%s.png"%(OUT,nm));tot+=n
    rows.append([nm+".png","0x%05X"%p,"%d:%04X"%(b,a),e-p,n,"0x%04X"%v,"moving pictures (sprites)" if spr else "background",L[0][0]])
# Mickey's own tiles: banks 3 and 4, 3 colour planes, copied piece by piece while he moves
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import spr
    s=spr.boot();ROM=spr.ROM
for bk in(3,4):
    raw=np.frombuffer(ROM[bk*0x4000:bk*0x4000+0x4000//24*24],"u1").reshape(-1,8,3);z=np.zeros((len(raw),8,4),"u1");z[:,:,:3]=raw
    n=png(z.tobytes(),bytes(s.ram[0x50:0x60]),OUT+"/mickey_bank_%d.png"%bk);rows.append(["mickey_bank_%d.png"%bk,"0x%05X"%(bk*0x4000),"%d:8000"%bk,0x4000,n,"","Mickey","all levels"])
with open(OUT+"/tiles.csv","w",newline="") as f:w=csv.writer(f);w.writerow("file,rom_address,bank_address,packed_bytes,tiles,video_memory_address,used_for,first_seen_in".split(","));w.writerows(rows)
print("Z",len(rows),tot)
# check: which packed data in the code's lists was not met?
import re
miss=[]
for L in range(10):
    lv=fmt.LEV[L];k=(lv["bank"],lv["tiles"]);miss+=[("tiles",L)] if k not in U else []
    for A in range(fmt.NR[L]):
        for boss in(0,1):
            P=R.patches(L,A,boss)
            for x in("v900","v4900"):
                pass
            for x in("v900","a","v4900"):
                if P[x] and P[x]>=0x8000 and (P["bank"],P[x]) not in U:miss.append((L,A,boss,x,hex(P[x]),P["bank"]))
print("Z missing",miss)
