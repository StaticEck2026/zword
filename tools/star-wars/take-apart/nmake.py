from nspd import *;from PIL import Image,ImageDraw;import os,shutil,base64,zlib,re
LR=lambda *a:[x+d for x in a for d in(" right"," left")]
RL=lambda *a:[x+d for x in a for d in(" left"," right")]
C="characters";E="creatures";V="vehicles_and_droids";O_="items_shots_and_effects"
N={10:(C,"Luke Skywalker",["Run right","Run left","Walk with blaster right","Climb","Walk with blaster left","Walk with lightsaber right","Walk with lightsaber left","Lightsaber spin attack right","Lightsaber spin attack left","Jump with lightsaber right","Jump with lightsaber left","Jump with blaster right","Jump with blaster left","Arms up (hit or falling) A","Arms up (hit or falling) B","Crouch with lightsaber left","Crouch with lightsaber right","Crouch with blaster left","Crouch with blaster right","Look up with blaster left","Look up with blaster right","Look up with lightsaber left","Look up with lightsaber right","Idle left","Idle right","Braced left","Braced right","Braced with lightsaber left","Braced with lightsaber right","Enter lift A","Leave lift A","Enter lift B","Leave lift B","Stand with lightsaber right","Stand with lightsaber left","Stand with blaster left","Stand with blaster right"]),
6:(C,"Han Solo",["Look up right","Stand left","Stand right","Look up left","Idle A","Idle B","Arms up (hit or falling) A","Arms up (hit or falling) B","Jump right","Jump left","Walk right","Walk left","Climb","Enter lift A","Leave lift A","Enter lift B","Leave lift B","Jump left B","Jump right B","Crouch left","Crouch right","Run right","Run left"]),
7:(C,"Princess Leia",["Walk left","Walk right","Run right","Run left","Crouch left","Crouch right","Jump left","Jump right","Idle A","Idle B","Arms up (hit or falling) A","Arms up (hit or falling) B","Look up left","Look up right","Climb","Enter lift A","Leave lift A","Enter lift B","Leave lift B","Jump left B","Jump right B","Stand left","Stand right"]),
35:(C,"Han Solo in the cantina",["Stand"]),36:(C,"Obi-Wan Kenobi",["Stand"]),33:(C,"R2-D2",["Stand"]),
34:(C,"Luke, Han and Leia at the ceremony",["Luke","Han","Leia"]),63:(C,"Rebel pilot",["Run"]),
14:(C,"Stormtrooper",["Walk right","Crouch right","Walk left","Crouch left"]),39:(C,"Stormtrooper (diving)",["Walk right","Dive and shoot right","Walk left","Dive and shoot left"]),
31:(C,"Stormtrooper with mounted gun",LR("Fire")),11:(C,"Jet pack trooper",LR("Walk")+["Fly left","Fly right"]),
13:(C,"Jawa",LR("Shoot")),57:(C,"Tusken Raider boss",["Move left","Move right","Attack left","Attack right"]),
12:(C,"Cantina alien (purple)",LR("Walk")),22:(C,"Cantina alien (green)",LR("Walk")),
5:(E,"Horned desert creature (from above)",["Move up","Move down"]) ,52:(E,"Blue cave creature",["Rock large","Rock small","Break out","Fall A","Leap A","Fall B","Leap B"]),
54:(E,"Cave crawler",["Move A","Turn A","Move B","Turn B"]),55:(E,"Cave grub",RL("Move")),56:(E,"Insect monster boss",["Walk A","Walk B","Attack A","Attack B"]),
1:(V,"Landspeeder (from above)",["Turn all the way round"]),48:(V,"X-wing (from above)",["Fly level A","Fly level B","Bank right","Bank left"]),28:(V,"X-wing (from behind)",["Fly away"]),27:(V,"X-wing (distant)",["Hidden (blank)","Fly level","Fly away A","Fly away B","Fly away C"]),
49:(V,"Millennium Falcon",["Turn","Fly away"]),21:(V,"Millennium Falcon icon",["Show"]),37:(V,"TIE fighter",["Turn A","Front","Turn B","Turn C"]),44:(V,"Scout walker",["Step A left","Step B left","Step A right","Step B right"]),
24:(V,"Red dome droid",RL("Move")[::-1]),25:(V,"One-wheeled droid",LR("Move")),26:(V,"Power droid",LR("Walk")),46:(V,"Small wheeled droid",["Drive A","Drive B","Tip over A","Tip over B"]),
45:(V,"Rotating drone",["Turn A","Turn B"]),32:(V,"Hovering eye droid",["Look A","Look B","Look C","Blink","Small part"]),9:(V,"Gun turret (from above)",["Turn all the way round"]),38:(V,"Desert mine or probe (from above)",["Turn"]),
3:(V,"Grey machine (side)",["Move A","Move B"]),4:(V,"Twin-engine craft (from above)",["Fly up","Fly down"]),61:(V,"Hovering platform",["Show"]),47:(V,"Steel pillar",["Move"]),
2:(O_,"Shot 02",["Fly","Vanish"]),16:(O_,"Shot 16",["Fly","Vanish"]),17:(O_,"Shot 17",["Fly"]),19:(O_,"Shot 19",["Fly","Vanish"]),41:(O_,"Shot 41",["Fly","Vanish"]),42:(O_,"Shot 42",["Fly"]),43:(O_,"Shot 43",["Fly A","Fly B","Fly C","Fly D"]),
8:(O_,"Blue energy ball small",["Pulse"]),58:(O_,"Blue energy ball large",["Pulse"]),15:(O_,"Explosion",["Explode"]),18:(O_,"Green shards",["Piece 1","Piece 2","Piece 3"]),20:(O_,"Blue panel",["Show"]),23:(O_,"Laser beams",["Beam 1","Beam 2","Beam 3"]),
29:(O_,"Blue spinner",["Spin"]),30:(O_,"Green drip",["Form and fall","Fall","Splash","Fall and vanish"]),50:(O_,"Round station, shrinking",["Shrink"]),51:(O_,"Dots and stars",["Shrink","Star 1","Star 2","Star 3","Star 4"]),53:(O_,"Orange sparks",["Spark"]),
59:(O_,"Blaster pick-up",["Show"]),60:(O_,"Luke pick-up",["Show"]),62:(O_,"Spinning bar",["Spin"])}
assert set(N)==set(TY),set(TY)^set(N)
TY[63]["an"]=TY[63]["an"][:1]
for t in TY:assert len(N[t][2])==len(TY[t]["an"]),(t,len(N[t][2]),len(TY[t]["an"]))
PLAYER={1,6,7,10,48,49,27,28,34,50,51,63,23}
BOR={2,16,17,19,41,42,43}
def pal(t):p=TY[t]["pal"];return p if t not in BOR else [0,0x16,0x26,0x30]
def ticks(t,s):
    v,src=speed(t,s);d=DY[t,s].most_common()
    ob=[(a,n) for a,n in d if a>0 and n>300]
    if ob and t not in PLAYER:v,src=ob[0][0],"seen in play"
    if t in PLAYER and t not in(6,7,10):src="seen in play" if DY[t,s] else "assumed"
    if t in(6,7,10):v,src=5,"assumed (varies with walking speed)"
    if t in PLAYER:return v+1,src
    return 2*(v+1),src
Q="../pkg3/star-wars-nes-characters/";san=lambda s:re.sub(r"[^A-Za-z0-9]+","_",s).strip("_")
def png(im,p,fn):
    i=Image.fromarray(np.ascontiguousarray(im.astype(np.uint8)),"P");i.putpalette(p);i.save(fn,optimize=True,transparency=0)
rows=[];tot=0
def build():
    global tot
    shutil.rmtree(Q,ignore_errors=True)
    for t in sorted(TY):
        cat,nm,st=N[t];d=Q+"%s/%02d_%s/"%(cat,t,san(nm));os.makedirs(d+"animations");os.makedirs(d+"frames")
        P_=PALN[np.array(pal(t))].astype(np.uint8);P_=P_.tobytes();fr=TY[t]["fr"];g=[(i,f) for i,f in enumerate(fr) if f]
        x0=min(-f["xo"] for _,f in g);y0=min(-f["yo"] for _,f in g);x1=max(-f["xo"]+f["W"]*8 for _,f in g);y1=max(-f["yo"]+f["H"]*16 for _,f in g);w_,h_=x1-x0,y1-y0
        def place(i):
            im=np.zeros((h_,w_),np.uint8);f=fr[i]
            if f:q=pix(f);y,x=-f["yo"]-y0,-f["xo"]-x0;im[y:y+q.shape[0],x:x+q.shape[1]]=q
            return im
        cols=min(12,len(fr));sh=np.zeros((-(-len(fr)//cols)*(h_+2),cols*(w_+2)),np.uint8)
        for i,f in g:
            y,x=divmod(i,cols);sh[y*(h_+2)+1:y*(h_+2)+1+h_,x*(w_+2)+1:x*(w_+2)+1+w_]=place(i);png(pix(f),P_,d+"frames/%02d.png"%i)
        png(sh.repeat(2,0).repeat(2,1),P_,d+"all_frames.png")
        pt=sorted({(f["cb"]*64+(a&0x3e)) for _,f in g for a,_,_,_ in f["c"]});m=-(-len(pt)//16);b=np.zeros((m*18,16*10),np.uint8)
        for k,a in enumerate(pt):y,x=divmod(k,16);b[y*18+1:y*18+17,x*10+1:x*10+9]=np.concatenate([T[a],T[a+1]])
        png(b.repeat(4,0).repeat(4,1),P_,d+"parts.png")
        for s,((l,e),sn) in enumerate(zip(TY[t]["an"],st)):
            tk,src=ticks(t,s);fs=[place(i) for i in l];du=[];a=0
            for k in range(len(l)):b0=round(a*100/60);a+=tk;du.append(max(2,round(a*100/60)-b0)*10)
            if e!="loop":du[-1]=max(du[-1],800)
            ims=[]
            for im in fs:q=Image.fromarray(np.ascontiguousarray(im.repeat(3,0).repeat(3,1)),"P");q.putpalette(P_);ims.append(q)
            fn=d+"animations/%02d_%s.gif"%(s,san(sn))
            if len(ims)>1:ims[0].save(fn,save_all=True,append_images=ims[1:],duration=du,loop=0,transparency=0,disposal=2,optimize=False)
            else:ims[0].save(fn,transparency=0,optimize=False)
            tot+=1;rows.append((t,nm,s,sn," ".join(map(str,l)),{"loop":"repeats","hold":"stops on last frame","remove":"disappears at the end"}[e],tk,src))
    csv.writer(open(Q+"animations.csv","w",newline="")).writerows([("type","name","animation","action (my label)","frames","at the end","ticks per frame (60 = 1 second)","where the speed comes from")]+rows)
    print("anims",tot,Counter(r[-1] for r in rows),"frames",sum(1 for t in TY.values() for f in t["fr"] if f))
def roster():
    o=Image.new("RGB",(1400,1700),(60,84,130));d=ImageDraw.Draw(o);y=6
    for cat in(C,E,V,O_):
        d.text((8,y),cat.replace("_"," ").upper(),fill=(255,230,120));y+=18;x=8;h=0
        for t in sorted(k for k in N if N[k][0]==cat):
            f=max((TY[t]['fr'][i] for i in TY[t]['an'][{52:4,27:1}.get(t,0)][0] if TY[t]['fr'][i]),key=lambda f:(pix(f)>0).sum()) if t in(27,52,34) else next(TY[t]['fr'][i] for i in TY[t]['an'][0][0] if TY[t]['fr'][i]);m=pix(f);im=np.dstack([PALN[np.array(pal(t))][m],(m>0)*255]).astype(np.uint8);z=2;m=Image.fromarray(im,"RGBA").resize((im.shape[1]*z,im.shape[0]*z),0);w=max(m.width,d.textlength(N[t][1])+4)+12
            if x+w>1390:x=8;y+=h+22;h=0
            d.text((x,y),N[t][1],fill=(255,255,255));o.paste(m,(int(x),y+13),m);x+=w;h=max(h,m.height)
        y+=h+30
    o.crop((0,0,1400,y)).save(Q+"roster.png",optimize=True)
def viewer():
    D=dict(chars=[dict(t=t,cat=N[t][0].replace("_"," "),name=N[t][1],pal=["%02x%02x%02x"%tuple(int(v) for v in PALN[c]) for c in pal(t)],
      fr=[[f["xo"],f["yo"],f["W"],f["H"],[[(a&0x3e)+f["cb"]*64,b&0xc0,x,y] for a,b,x,y in f["c"]]] if f else 0 for f in TY[t]["fr"]],
      an=[[sn,l,e,ticks(t,s)[0]] for s,((l,e),sn) in enumerate(zip(TY[t]["an"],N[t][2]))]) for t in sorted(TY,key=lambda k:([C,E,V,O_].index(N[k][0]),k not in(10,6,7),k!=10,k))])
    for c in D["chars"]:
        for f in c["fr"]:
            if f:
                for q in f[4]:q[0]=q[0]&~1
    b=lambda x:base64.b64encode(zlib.compress(x,9)).decode()
    h=open("nviewer.tpl").read().replace("@@DATA@@",b(json.dumps(D,separators=(",",":")).encode())).replace("@@GFX@@",b(CHR));open(Q+"viewer.html","w").write(h);print("viewer",len(h))
if __name__=="__main__":build();roster();viewer()
