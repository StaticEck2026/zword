import sys,os,csv,json,shutil
from lib import *
import glb
from PIL import ImageDraw,ImageFont
O="out/wrestlers/";PN=glb.JN+["hair"];rest=np.array([(*REST[j],0) for j in range(20)],float)
FT=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",11) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
def comp(im,bg=BG):r=im[...,:3].copy();r[im[...,3]==0]=bg;return r
def still(me,sc,W,H,yaw,f=3641,z=None):
    M,T=Anim(f).pose(0);z=z or H/215;return comp(draw([(me,(M*sc,T*sc))],W,H,z,W/2,H*.93,view(yaw,6)))
def partimg(me,t,S=96):
    k=me.TI==t;F=me.F;me2=object.__new__(Mesh);me2.__dict__.update(me.__dict__);me2.F=F[k];me2.TI=me.TI[k]
    v=me.V[np.unique(me2.F)];R=[]
    for yaw in(35,215):
        vm=view(yaw,8);q=(v*[1,1,1])@vm;c=(q.min(0)+q.max(0))/2;e=max((q.max(0)-q.min(0))[:2].max(),8);s=S*.86/e
        R.append(comp(draw([(me2,RESTPOSE)],S,S,s,S/2-c[0]*s,S/2+c[1]*s,vm)))
    return np.concatenate(R,1)
def slotname(i,k,n):return ("attacker","receiver")[k] if n==2 else "motion" if n==1 else "motion_%d"%(k+1)
def make(ci,c):
    d=O+"%02d_%s/"%(ci+1,c["slug"]);
    if os.path.exists(d+"done"):return
    shutil.rmtree(d,ignore_errors=True);os.makedirs(d+"textures");os.makedirs(d+"gifs");w=c["wid"];sc=bscale(w);A=[attire(w,k) for k in range(4)];ME=[];PR=[]
    ms=sorted({m+4363 for m in c["sheet"] if m}|{x for x in(c["m1"],c["m2"]) if 3641<=x<=7657});rows=[];seen={}
    for k,a in enumerate(A):
        P=wrestler(w,a[0],a[1],15,a[2]);me=Mesh(P);ME.append(me);nm=[]
        for t,(j,mi,ti,p) in enumerate(P):
            key=(ti,tuple(p),13<=j<20 and j!=15 and ti<0x9ed)
            if key not in seen:seen[key]="%s_%04d%s.png"%(PN[j],ti,"" if not any(x.startswith("%s_%04d"%(PN[j],ti)) for x in seen.values()) else "_c%d"%(k+1));Image.fromarray(me.tex[t][0]).save(d+"textures/"+seen[key])
            nm.append(seen[key][:-4]);rows.append([k+1,PN[j],mi,ti,seen[key],int((me.TI==t).sum())])
        glb.char(d+c["slug"]+("" if k==0 else "_attire%d"%(k+1))+".glb",c["name"],me,sc,[("%04d"%f,Anim(f)) for f in (ms if k==0 else [3641])],nm,rest)
    f=open(d+"parts.csv","w",newline="");q=csv.writer(f);q.writerow("attire part model_file texture_file texture_png triangles".split());q.writerows(rows);f.close()
    Image.fromarray(np.concatenate([np.concatenate([still(m,sc,190,320,y) for m in ME],1) for y in(215,35)],0)).save(d+"attires.png")
    n=len(ME[0].tex);col=5;S=Image.new("RGB",(col*200,-(-n//col)*116),BG);dr=ImageDraw.Draw(S)
    for t in range(n):
        x,y=t%col*200+4,t//col*116;S.paste(Image.fromarray(partimg(ME[0],t)),(x,y+16));dr.text((x,y+2),nm0(c,A,t),fill=(255,255,255),font=FT)
    S.save(d+"body_parts.png")
    H=heads(w)
    if len(H)>1:
        L=[]
        for h in range(len(H)):
            me=Mesh(wrestler(w,A[0][0],h,15,A[0][2]));M,T=RESTPOSE;z=REST[4][1]*sc;L.append(comp(draw([(me,(M*sc,T*sc))],160,160,4,80,85+(z+12)*4,view(25,4))))
        Image.fromarray(np.concatenate(L,1)).save(d+"heads_and_masks.png")
    f=open(d+"moves.csv","w",newline="");q=csv.writer(f);q.writerow("slot role motion_file seconds partner_motion_file wrestlers_using_it library_gif own_gif".split());own=set()
    for m in {m for m in c["sheet"] if m}:
        if len(WH[m])<=4:own.add(m)
    J={}
    for j in jobs_:
        for x in j:J[x]=name(j)
    for i in range(279):
        v=c["sheet"][SO[i]:SO[i+1]]
        for k,m in enumerate(v):
            if m:
                pt=PA.get(m) or RP.get(m);q.writerow([i,slotname(i,k,len(v)),m+4363,Anim(m+4363).keys/10,pt+4363 if pt else "",len(WH[m]),J[m+4363]+".gif",("gifs/"+J[m+4363]+".gif") if m in own else ""])
    for x,r in((c["m1"],"extra_1"),(c["m2"],"extra_2")):
        if 3641<=x<=7657:q.writerow(["",r,x,Anim(x).keys/10,"","",J[x]+".gif","gifs/"+J[x]+".gif"])
    f.close();op=BYS["bret-hart"] if c["slug"]!="bret-hart" else BYS["goldberg"]
    todo={}
    for m in own:
        a=RP.get(m,m);b=PA.get(a);todo[J[m+4363]]=([(c,a+4363),(op,b+4363)] if b and (m==a or a not in own) and m==a else [(op,a+4363),(c,m+4363)] if m!=a else [(c,m+4363)])
        if m!=a and a in own:todo[J[m+4363]]=[(c,a+4363),(op,m+4363)]
    for x in(c["m1"],c["m2"]):
        if 3641<=x<=7657:todo[J[x]]=[(c,x)]
    for nme,ac in todo.items():gif(d+"gifs/"+nme+".gif",ac,S=128)
    p=c["profile"];json.dump(dict(name=c["name"],name_in_rom=c["raw"],group=c["group"],height=c["height"],weight=c["weight"],id="0x%03x"%w,body_scale=round(sc,4),body_type=body(w),costumes_available=ncost(body(w)),heads=len(H),profile_file=c["pf"],ai_file=c["pf"]+1,move_sheet_file=c["pf"]+2,profile_bytes=p.hex(" "),flags="0x%08x"%c["flags"],motions=len(ms),own_gifs=len(todo)),open(d+"profile.json","w"),indent=1)
    open(d+"done","w").close()
def nm0(c,A,t):
    P=wrestler(c["wid"],A[0][0],A[0][1],15,A[0][2])[t];return "%s  m%d t%d"%(PN[P[0]],P[1],P[2])
jobs_=jobs()
if __name__=="__main__":
    k,n=int(sys.argv[1]),int(sys.argv[2])
    for i,c in enumerate(CH):
        if i%n==k:make(i,c)
