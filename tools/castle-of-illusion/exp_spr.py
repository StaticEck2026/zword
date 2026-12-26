from otypes import *
from names import *
import csv,shutil,sys
from unseen import allp,typ,istab
OUT=sys.argv[1];rows=[]
def cell(ims,bg=None):
    """same-size cells side by side"""
    h=max(i.shape[0] for i in ims);wd=max(i.shape[1] for i in ims);return h,wd
def save(d,fr,label,ticks,info):
    """fr: list of (rgba array on a common box). writes frames, returns sheet strip"""
    for i,(tag,im) in enumerate(fr):Image.fromarray(im).save("%s/frames/%s_%02d%s.png"%(d,label,i//1,""))
def gif(ims,path,ticks,k=3):
    P=[]
    for im in ims:
        a=Image.fromarray(im).resize((im.shape[1]*k,im.shape[0]*k),0);b=Image.new("RGBA",a.size,(96,96,112,255));b.paste(a,(0,0),a);P.append(b.convert("RGB").quantize(64,dither=0))
    cs=[];acc=0
    for i in range(len(P)):
        acc+=ticks*100/60;c=max(2,round(acc-sum(cs)));cs.append(c)
    P[0].save(path,save_all=True,append_images=P[1:],duration=[c*10 for c in cs],loop=0,disposal=2)
def strip(anims,path,k=2):
    """one sheet: a line per animation"""
    from PIL import ImageDraw
    LIM=max(max(sum(i.shape[1]*k+4 for i in a) for _,a in anims),1700 if len(anims)>12 else 640)+20;pos=[];x=y=h=0;W=0
    for n,a in anims:
        ww=max(sum(i.shape[1]*k+4 for i in a),6*len(n)+12)+12
        if x+ww>LIM:x=0;y+=h;h=0
        pos.append((x,y));x+=ww;h=max(h,max(i.shape[0] for i in a)*k+20);W=max(W,x)
    H=y+h;C=Image.new("RGBA",(W+4,H),(0,0,0,0));D=ImageDraw.Draw(C)
    for (n,a),(x0,y) in zip(anims,pos):
        D.text((x0+2,y),n,fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,255));x=x0+2
        for i in a:g=Image.fromarray(i).resize((i.shape[1]*k,i.shape[0]*k),0);C.paste(g,(x,y+13));x+=i.shape[1]*k+4
    C.save(path)
def one(d,name,A,typ_s):
    """A: list of (anim name, ticks, frames[(image args)], note)"""
    os.makedirs(d+"/frames",exist_ok=True);sh=[]
    for an,ticks,F,note,addr in A:
        bx=bbox([f[1] for f in F],True);ims=[draw(f[0],f[1],f[2],bx,True)[0] for f in F]
        for i,im in enumerate(ims):Image.fromarray(im).save("%s/frames/%s_%02d.png"%(d,an,i+1))
        if len(ims)>1:gif(ims,"%s/%s.gif"%(d,an),ticks if ticks else 8)
        sh.append((an,ims));rows.append([os.path.relpath(d,OUT),name,an,typ_s,len(ims),ticks or "",("" if not ticks else round(60/ticks,2)),"0x%04X"%addr,-bx[0],-bx[1],note])
    strip(sh,d+"/sheet.png")
# --- Mickey
def mick():
    s=boot();pal=rgbpal(s.ram[0x40:0x60]);A=[];n=0
    for st,ptr,last,start,a,b,pl in mickey():
        if st==0:continue
        if st==21:last=2
        for c in(1,0):
            if st in(24,25,43,44) and c==0:continue
            F=[]
            fid=[ROM[w(pl+2*i)] for i in range(last+1)]
            for i in range(last+1):
                m=w(B7(ptr)+4*min(i,99)+2*c) if st!=21 else w(B7(ptr)+2*c);q=w(pl+2*i);F.append((mtiles(ROM[q],w(q+1),c==0),smap(m)[1],pal))
            ra=1
            for p in range(1,len(fid)):  # walking lists repeat the same steps; keep one round
                if len(fid)%p==0 and fid==fid[:p]*(len(fid)//p):F=F[:p];break
            A.append(("%02d_%s_%s"%(st,ST[st],"right" if c else "left"),a,F,"player state %d, tiles at list 0x%04X"%(st,pl),ptr))
    one(OUT+"/characters/00_Mickey_Mouse","Mickey Mouse",A,"player")
# checked by eye: pictures the ROM lists for these can't be drawn, because the game never loads tiles for them
SKIP={(0x18,2,0),(0x18,2,1),(0x34,4,0),(0x34,4,1),(0x6e,4,0),(0x6e,4,1),(0x71,1,1),(0x0e,6,0),(0x0e,6,1),(0x0c,1,1),(0x24,4,0),(0x24,4,1),(0x6d,6,0),(0x6d,6,1)}
CUT={(0x0c,1):2,(0x47,1):2}
def objects():
    T=anims();extra=collections.defaultdict(set)
    for v,c in allp.items():
        if v not in {k[1] for k in OB} and istab(v) and 0x8000<=v<0xc000:
            for t in {typ(q[0]) for q in c}:extra[t].add(v)
    num=collections.Counter();done=0;miss=[]
    # the gems of the ending use the pictures of story scene 5
    for t in sorted(N,key=lambda t:(["story","bosses","enemies","items","effects"].index(N[t][0]),t)):
        g,name=N[t];A=[];tabs=[(p,1) for p in sorted(T[t])] if t in T else []
        ctx=None
        tabs+=[(p,0) for p in sorted(extra.get(t,()))]
        k=0
        for p,seen in tabs:
            last=max([f for f in T[t][p]] if seen else [0]);
            la=[OB[q]["last"] for q in OB if q[0]==t and q[1]==p]
            if la and max(la)<16:last=max(last,max(la))
            tk=[OB[q]["spd"] for q in OB if q[0]==t and q[1]==p]
            per=[];sg=[]
            for c in(0,1):
                F=[];note=[]
                for f in range(last+1):
                    if (t,k+1) in CUT and c==0 and f>=CUT[t,k+1]:continue
                    if t==0x61 and (t,p,f,0) not in OB and (t,p,f,1) not in OB:continue
                    r=frame(t,p,f,c)
                    if r is None:continue
                    F.append(r[:3])
                    if (t,p,f,c) not in OB:note.append(f+1)
                if F:
                    bx=bbox([f[1] for f in F],True);sig=tuple(draw(f[0],f[1],f[2],bx,True)[0].tobytes() for f in F)
                    if sig in sg or all(not any(x) for x in sig):continue
                    sg.append(sig);per.append((c,F,note))
            if not per:miss.append((hex(t),hex(p)));continue
            k+=1
            for c,F,note in per:
                if (t,k,c) in SKIP or (t,k,2) in SKIP:continue
                an="animation_%02d%s"%(k,"" if len(per)==1 else "_a" if c==0 else "_b")
                A.append((an,min(tk) if tk else 0,F,("not seen while playing, taken from the ROM" if not seen else "" if not note else "frames %s taken from the ROM"%note if len(note)<len(F) else "this direction taken from the ROM"),p))
        if not A:miss.append((hex(t),name));continue
        num[g]+=1;done+=1
        base={"story":"characters/story","bosses":"characters/bosses","enemies":"characters/enemies","items":"items_and_effects/items","effects":"items_and_effects/effects"}[g]
        one("%s/%s/%02d_%s"%(OUT,base,num[g],name),name.replace("_"," "),A,"0x%02X"%t)
    print("Z",dict(num),done,"missing",miss)
def fr79(p,f,c):
    a=w(B7(p)+2*c)
    if not okmap(a):return None
    k=[q for q in OB if q[0]==0x7c][0];cr,v=SN[("scene",5)][0];v=v[1]
    v=np.frombuffer(v,"u1").reshape(-1,32)[:256];b=np.unpackbits(v.reshape(-1,8,4),axis=2).reshape(-1,8,4,8);tl=b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
    return tl,smap(a)[1],rgbpal(np.frombuffer(cr,"u1")),0
mick();objects()
with open(OUT+"/animations.csv","w",newline="") as f:
    W=csv.writer(f);W.writerow("folder,name,animation,object_type,frames,ticks_per_frame,frames_per_second,frame_table_address,origin_x,origin_y,note".split(","));W.writerows(rows)
print("Z",len(rows),"animations",sum(r[4] for r in rows),"frames")
