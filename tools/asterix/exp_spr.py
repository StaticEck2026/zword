from plr import *
from onames import *
import csv,os,sys,glob
OUT="pkg";rows=[];SEEN_ONLY=len(sys.argv)>1
def bbox(L,_=True):
    P=[q for l in L for q in l];return (min(x for y,x,t in P),min(y for y,x,t in P),max(x for y,x,t in P)+8,max(y for y,x,t in P)+16)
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
        acc+=ticks*100/49.7;c=max(2,round(acc-sum(cs)));cs.append(c)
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
        bx=bbox([f[1] for f in F],True);ims=[draw(f[0],f[1],f[2],bx)[0] for f in F]
        for i,im in enumerate(ims):Image.fromarray(im).save("%s/frames/%s_%02d.png"%(d,an,i+1))
        if len(ims)>1:gif(ims,"%s/%s.gif"%(d,an),ticks if ticks else 8)
        sh.append((an,ims));rows.append([os.path.relpath(d,OUT),name,an,typ_s,len(ims),ticks or "",("" if not ticks else round(49.7/ticks,2)),"0x%04X"%addr,-bx[0],-bx[1],note])
    strip(sh,d+"/sheet.png")
def players():
    for who,name in((0,"Asterix"),(1,"Obelix"),(2,"Dogmatix")):
        A=[]
        for st in(range(28,35) if who==2 else [x for x in range(1,36) if not 28<=x<=34]):
            mp,last,start,spd,cnt,tp=state(who&1,st)
            if not(0x8000<=tp<0xc000 and 0x8000<=mp<0xc000):continue
            for c in(1,0):
                F=[]
                for f in range(last+1):
                    T,pa,_=pframe(mp,tp,f,c);F.append((T,pa,DOGPAL if who==2 else pal(who)))
                A.append(("%02d_%s_%s"%(st,STP[st],"right" if c else "left"),spd,F,"player state %d, tiles at list 0x%04X"%(st,tp),mp))
        if who<2:
            for n,tp,mp,ks in(("falling_other_picture",[0x8950,0x8c07][who],state(who,4)[0],1),("punching_down_other_picture",[0x8970,0x8c27][who],[0x8038,0x8124][who],1)):
                for c in(1,0):
                    try:T,pa,_=pframe(mp,tp,0,c);A.append(("40_%s_%s"%(n,"right" if c else "left"),0,[(T,pa,pal(who))],"used for a moment, tiles at list 0x%04X"%tp,mp))
                    except Exception as e:print(name,n,c,e)
        one(OUT+"/characters/%02d_%s"%(who,name),name,A,"player")
DOGPAL=rgbpal(max((e for k,e in PL.items() if e[3][1]==8),key=lambda e:e[0])[1])
DROP=[];OVER=[]
def hist(x):
    i=draw(*x)[0];return np.unique(i.reshape(-1,4),axis=0,return_counts=True)[1].tolist()
SKIP={(1,3),(0x115,7)};CUT={};CTX={(0x34,0x945f):(3,4,2,0)}
exec(open("skip.py").read()) if os.path.exists("skip.py") else None
def ctx_of(t,p):
    if (t,p) in CTX:return CTX[t,p]
    c=collections.Counter()
    for k,e in OB.items():
        if k[0]==t and k[1]==p:
            for i in e["img"].values():c[i[4]]+=i[1]*4+i[0]
    return c.most_common(1)[0][0]
def objects():
    T=anims();num=collections.Counter();miss=[]
    for t in sorted(N,key=lambda t:(["story","bosses","enemies","items","effects"].index(N[t][0]),t)):
        g,name=N[t];A=[];k=0
        for p in sorted(T.get(t,{})):
            fs={}
            for q in OB:
                if q[0]==t and q[1]==p:fs[q[2]]=fs.get(q[2],0)+OB[q]["n"]
            tot=sum(fs.values());cx=ctx_of(t,p)
            if tot<20:DROP.append(("%02x"%t,hex(p),tot));continue
            la=max(OB[q]["last"] for q in OB if q[0]==t and q[1]==p)
            for f in [f for f in fs if f>la and fs[f]<.02*max(fs.values())]:OVER.append(("%02x"%t,hex(p),f,fs.pop(f)))
            last=max(fs);dirs={q[3] for q in OB if q[0]==t and q[1]==p};shape=None
            tk=[OB[q]["spd"] for q in OB if q[0]==t and q[1]==p and OB[q]["spd"]];per=[];sg=[]
            for c in(1,0):
                F=[];note=[]
                for f in range(last+1):
                    r=frame(t,p,f,c,cx)
                    if r is None:continue
                    F.append(r[:3])
                    if (t,p,f,c) not in OB:note.append(f+1)
                if not F:continue
                h=[hist(x) for x in F]
                if c in dirs and shape is None:shape=h
                if c not in dirs and h!=(shape or [hist(frame(t,p,f,1-c,cx)[:3]) for f in range(last+1) if frame(t,p,f,1-c,cx)]):continue
                bx=bbox([f[1] for f in F]);sig=tuple(draw(f[0],f[1],f[2],bx)[0].tobytes() for f in F)
                if sig in sg or all(not any(x) for x in sig):continue
                if len(note)==len(F) and c==0 and per:pass
                sg.append(sig);per.append((c,F,note))
            if not per:continue
            k+=1
            for c,F,note in per:
                if (t,k) in SKIP or (t,k,c) in SKIP:continue
                an="animation_%02d%s"%(k,"" if len(per)==1 else "_right" if c else "_left")
                A.append((an,min(tk) if tk and len(F)>1 else 0,F[:CUT.get((t,k),99)],"" if not note else "frames %s taken from the ROM"%note if len(note)<len(F) else "this direction taken from the ROM",p))
        if not A:miss.append((hex(t),name));continue
        num[g]+=1
        base={"story":"characters/story","bosses":"characters/bosses","enemies":"characters/enemies","items":"items_and_effects/items","effects":"items_and_effects/effects"}[g]
        one("%s/%s/%02d_%s"%(OUT,base,num[g],name),name.replace("_"," "),A,("figure 0x%02X"%(t-256) if t>255 else "0x%02X"%t))
    print("Z",dict(num),"missing",miss,"rare",DROP,"past the end",len(OVER))
import shutil
for d in("characters","items_and_effects"):shutil.rmtree(OUT+"/"+d,ignore_errors=True)
players();objects()
with open(OUT+"/animations.csv","w",newline="") as f:
    W=csv.writer(f);W.writerow("folder,name,animation,object_type,frames,ticks_per_frame,frames_per_second,frame_table_address,origin_x,origin_y,note".split(","));W.writerows(rows)
print("Z",len(rows),"animations",sum(r[4] for r in rows),"frames","unnamed kinds",[hex(k) for k in {q[0] for q in OB} if k not in N])
