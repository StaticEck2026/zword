import sys,csv,os
from maps import *
from lev import rle,tiles,rgb,style,nstyles,blkpix,blocks
from PIL import Image
OUT="pkg/graphics/tiles";os.makedirs(OUT,exist_ok=True)
U={}
for (p,v),(ctx,c) in G.items():U.setdefault(p,[]).append((ctx,v,c))
rows=[];tot=0
def png(d,pal,path):
    T=tiles(d);n=len(T);W=16;im=np.zeros(((n+W-1)//W*8,W*8),"u1")
    for i,t in enumerate(T):im[i//W*8:i//W*8+8,i%W*8:i%W*8+8]=t
    P=Image.fromarray(im,"P");P.putpalette([int(x) for x in rgb(pal).reshape(-1)]);P.resize((W*16,im.shape[0]*2),0).save(path);return n
for p,L in sorted(U.items()):
    d,e=rle(p);v=L[0][1];c=L[0][2] or max((x[2] for x in L if x[2]),key=lambda q:len(set(q)),default=bytes(range(32)))
    spr=v<0x2000;pal=c[16:] if spr else c[:16]
    if len(set(pal))<4:pal=c[:16] if spr else c[16:]
    nm="tiles_%05X"%p;n=png(d,pal,"%s/%s.png"%(OUT,nm));tot+=n
    rows.append([nm+".png","0x%05X"%p,"%d:%04X"%(p>>14,0x8000|p&0x3fff),e-p,n,"0x%04X"%v,"moving pictures (sprites)" if spr else "background",L[0][0]])
import plr
seen={}
for who in(0,1):
    for st in range(1,36):
        mp,last,start,spd,cnt,tp=plr.state(who,st)
        if not 0x8000<=tp<0xc000:continue
        for f in range(last+1):
            for c in(0,1):
                q=plr.w(plr.B7(tp)+4*f+2*c)
                if not 0x8000<=q<0xc000:continue
                r=plr.B7(q);bank,=ROM[r:r+1]
                if bank<32:seen.setdefault((bank,"Dogmatix" if 28<=st<=34 else ["Asterix","Obelix"][who]),set()).add(r)
for (bank,who),S_ in sorted(seen.items()):
    raw=ROM[bank*0x4000:bank*0x4000+0x4000];nm="player_bank_%02d_%s.png"%(bank,who);n=png(raw,plr_c:=bytes(max((e for k,e in plr.PL.items() if k[7]==(who=="Obelix") and e[3][0]==3),key=lambda e:e[0])[1])[16:],OUT+"/"+nm);rows.append([nm,"0x%05X"%(bank*0x4000),"%d:8000"%bank,0x4000,n,"0x0000",who+", copied to the screen as needed, not packed","all rounds"])
miss=[(W,r) for W in range(9) for r in range(nstyles(W)) if B(style(W,r)[0],style(W,r)[2]) not in U]
csv.writer(open(OUT+"/tiles.csv","w",newline="")).writerows([["file","rom_address","bank_address","packed_bytes","tiles","video_memory_address","used_for","first_seen_in"]]+rows)
print(len(rows),tot,"round tiles not met",miss)
