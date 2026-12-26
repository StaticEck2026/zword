import os,csv
from img import *
from pairs import *
import glb,img
raw=img.raw;O="out/complete/graphics/"
for d in("images","effects_and_masks","fonts","textures"):os.makedirs(O+d,exist_ok=True)
rows=[];n=0
def rawname(i,k,x):return "%03d%s"%(i,"" if k is None else "_%02d"%k)
def put(d,nm,im,src,note):
    Image.fromarray(im).save(O+d+"/"+nm+".png");rows.append([d+"/"+nm+".png",src,im.shape[1],im.shape[0],note])
fx=[]
def one(i,k,x):
    nm=rawname(i,k,x);src="file %d"%i+("" if k is None else " entry %d"%k)
    if x[:3]==b"TEX":
        L=teximg(x)
        for z,im in enumerate(L):put("images",nm+("" if len(L)==1 else "_%d"%(z+1)),im,src,"%d colours"%(1<<x[8]))
    else:
        w=64 if len(x)<8192 else 256
        if len(x)==512:w=32
        im=raw(x,"i4",w);im=np.dstack([im[...,:3],np.full(im.shape[:2],255,np.uint8)]);put("effects_and_masks",nm,im,src,"4-bit grey (intensity)");fx.append((nm,Image.fromarray(im[...,:3])))
for i in range(3,294):
    g=get(i)
    if g[:3]==b"TEX" :one(i,None,g)
    elif i in(10,12,*range(37,49)):
        for k,x in enumerate(ents(g)):one(i,k,x)
    elif i in range(49,55):one(i,None,g)
for k,x in enumerate(ents(get(59))):one(59,k,x)
A,B=fonts();sheet(A,16,(0,0,0),4).save(O+"fonts/font_small_16x14.png");sheet(B,16,(0,0,0),4).save(O+"fonts/font_large_24x23.png")
# model textures: with the palettes the game pairs them with
from mv import *
use=collections.defaultdict(dict)
for c in CH:
    w=c["wid"];H=heads(w)
    for a in range(ncost(body(w))):
        for h in range(len(H) if a==0 else 1):
            for j,mi,ti,p in wrestler(w,a,h):use[ti].setdefault(tuple(p),j)
    for k in range(4):
        a=attire(w,k)
        for j,mi,ti,p in wrestler(w,a[0],a[1],15,a[2]):use[ti].setdefault(tuple(p),j)
for m,v in PAIR.items():
    for p,t,wh in v:
        if p and K.get(t)=="tex" and K.get(p)=="pal":use[t].setdefault(tuple(pal(p)),-1)
q=csv.writer(open(O+"textures.csv","w",newline=""));q.writerow("png texture_file palette_variant width height part".split());miss=[];cnt=0;JN=glb.JN+["hair"]
for t in [i for i in K if K[i]=="tex"]:
    u=use.get(t)
    if not u:
        pf=t-1 if K.get(t-1)=="pal" else t+1 if K.get(t+1)=="pal" else None
        if t<760:pf=611 if 591<=t<=610 else next(i for i in range(t,548,-1) if K[i]=="pal")
        u={tuple(pal(pf) if pf else [((v<<11)|(v<<6)|(v<<1)|1) for v in range(1,32,2)]):-2};miss.append((t,pf))
    for z,(p,j) in enumerate(u.items()):
        im=tex(t,p)[0];nm="tex_%04d"%t+("_%d"%(z+1) if z else "");Image.fromarray(im).save(O+"textures/"+nm+".png");q.writerow([nm+".png",t,z+1,im.shape[1],im.shape[0],JN[j] if j>0 else "scene or prop" if j==-1 else "palette chosen by file order"]);cnt+=1
for t,s in((1001,32),(1115,64)):  # a little too long for the test in inv.py; no palette
    im=img.raw(get(t)[8:],"i4",s)[:s];im=np.dstack([im[...,:3],np.full(im.shape[:2],255,np.uint8)]);Image.fromarray(im).save(O+"textures/tex_%04d.png"%t);q.writerow(["tex_%04d.png"%t,t,1,s,s,"4-bit grey, no palette"]);cnt+=1
w=csv.writer(open(O+"images.csv","w",newline=""));w.writerow("png source width height note".split());w.writerows(rows)
print(len(rows),"images",cnt,"textures",len(miss),"guessed palettes",[m for m in miss if not m[1]][:10])
