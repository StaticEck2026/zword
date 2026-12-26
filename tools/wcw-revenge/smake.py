import os,csv,pickle,collections
from lib import BG,CH
import glb
from geo import *
import arena,stage
from w3 import *
from pairs import PAIR,K
O="out/complete/";AN=["monday-nitro","souled-out","superbrawl","bash-at-the-beach","halloween-havoc","starrcade"]
def shot(g,W,H,yaw,pit,sc,cx,cy,persp,cen=(0,0,0),bg=BG):
    a=g.draw(W*2,H*2,sc*2,cx*2,cy*2,view(yaw,pit),persp=persp,cen=cen);r=a[...,:3].copy();r[a[...,3]==0]=bg;return Image.fromarray(r).resize((W,H),Image.LANCZOS)
def arenas():
    d=O+"scenes/arenas/";os.makedirs(d,exist_ok=True);out={}
    for k in range(6):
        m=open("emu/o_ar%d/d2.bin"%k,"rb").read();g,i=arena.build(m);out[k]=g;glb.geo(d+AN[k]+".glb",AN[k],g)
        for nm,a in(("wide",(960,720,180,30,.9,480,400,1100)),("side",(960,720,235,25,.9,480,400,1100)),("top",(960,720,180,80,.9,480,360,1500))):shot(g,*a).save(d+"%s_%s.png"%(AN[k],nm))
        if k==0:
            e=np.cross(g.V[:,1]-g.V[:,0],g.V[:,2]-g.V[:,0]);ar=np.linalg.norm(e,axis=1)/2;fl=abs(e[:,1])>.99*np.linalg.norm(e,axis=1);h={}
            for y,a in zip(g.V[fl][:,0,1].round(),ar[fl]):h[float(y)]=h.get(float(y),0)+float(a)
            print("flat areas by y",sorted(h.items(),key=lambda x:-x[1])[:6])
    return out
def stages():
    d=O+"scenes/entrance_stages/";os.makedirs(d,exist_ok=True);out={}
    for k in range(9):
        g,p,l=stage.stage(k,extra=True);nm=(AN+["intro-truck","intro-bust-1","intro-bust-2"])[k];out[k]=g;glb.geo(d+nm+".glb",nm,g);lo=g.V.min((0,1));hi=g.V.max((0,1));c=(lo+hi)/2;s=640/max(hi[0]-lo[0],(hi[1]-lo[1])*1.33,(hi-lo)[2]*.6)
        g2=stage.stage(k,extra=False)[0] if k<6 else g
        for n2,q in(("",g),("_base",g2)):
            if n2 and k>=6:continue
            shot(q,960,720,180 if k<6 else 0,10,s,480,360,8000,c).save(d+nm+n2+".png")
    return out
def boxsheet(items,S=128,cols=12):
    """items: (label,Geo-like draw fn)"""
    from PIL import ImageDraw
    I=Image.new("RGB",(cols*S,-(-len(items)//cols)*(S+14)),BG);d=ImageDraw.Draw(I)
    for n,(t,im) in enumerate(items):x,y=n%cols*S,n//cols*(S+14);I.paste(im,(x,y+12));d.text((x+3,y),t,fill=(255,255,255))
    return I
def single(m,ti,pl,body=True):
    xyz,uv,col,lit,f,_=model(m)
    if not lit and not body:col=np.clip(col/max(col.max(),1)*255,0,255)   # these are drawn at full texture brightness in the game
    t=tex(ti,pl) if ti else None;c=col/255. if not lit else np.clip(.6+.4*(col.astype(np.int8)/127.)[:,1:2],0,1).repeat(3,1)
    return Geo(xyz[f],uv[f]+.25,c[f],[0]*len(f),[(t[0],t[1],t[2],"t%d"%ti)] if t else [(np.full((8,8,4),255,np.uint8),0,0,"plain")])
def thumb(g,S=128,yaw=30):
    vm=view(yaw,15);q=g.V.reshape(-1,3)@vm;lo=q.min(0);hi=q.max(0);s=S*.88/max((hi-lo)[:2].max(),1);c=(lo+hi)/2;a=g.draw(S,S,s,S/2-c[0]*s,S/2+c[1]*s,vm);r=a[...,:3].copy();r[a[...,3]==0]=BG;return Image.fromarray(r)
def library():
    """every model file with one texture it is used with"""
    d=O+"models/";os.makedirs(d+"glb",exist_ok=True);use={}
    JN=glb.JN+["hair"]
    for c in CH:
        w=c["wid"];H=heads(w)
        for a in range(ncost(body(w))):
            for h in range(len(H) if a==0 else 1):
                for j,mi,ti,p in wrestler(w,a,h):use.setdefault(mi,[]);((ti,j) not in [x[:2] for x in use[mi]]) and use[mi].append((ti,j,p,"body part "+JN[j]))
    for m,v in PAIR.items():
        for p,t,wh in v:use.setdefault(m,[]).append((t if p else 0,-1,pal(p) if p else [0]*16,wh))
    rows=[];it=[]
    for m in [i for i in K if K[i]=="model"]:
        xyz,uv,col,lit,f,s=model(m);u=use.get(m,[]);best=u[0] if u else (0,-1,None,"not referenced by the tables I found")
        try:g=single(m,best[0],best[2],best[3].startswith("body"))
        except Exception as e:print("ERR",m,best[0],e);continue
        kind=best[3];glb.geo(d+"glb/model_%04d.glb"%m,"model_%04d"%m,g);it.append((m,kind,thumb(g,yaw=210 if 864<=m<=1024 or m in(797,798,799,800,803,804) else 30)))
        rows.append([m,len(xyz),len(f),"normals" if lit else "colours",kind," ".join(sorted({str(x[0]) for x in u if x[0]})[:40])])
    w=csv.writer(open(d+"models.csv","w",newline=""));w.writerow("file vertices triangles vertex_data use textures".split());w.writerows(rows)
    A=[x for x in it if x[1].startswith("body")];B=[x for x in it if not x[1].startswith("body")]
    for n in range(0,len(A),144):boxsheet([("%d %s"%(m,k[10:]),i) for m,k,i in A[n:n+144]]).save(d+"body_parts_%d.png"%(n//144+1))
    boxsheet([("%d %s"%(m,k[:16]),i) for m,k,i in B]).save(d+"other_models.png");print(len(it),len(A),len(B),collections.Counter(r[4].split(",")[0] for r in rows).most_common(30))
def costumes():
    """all 147 costumes"""
    from wmake import still
    bodies={}
    for c in CH:bodies.setdefault(body(c["wid"]),[]).append(c)
    d=O+"models/";print(bodies.keys())
    for b,cs in sorted(bodies.items()):
        c=cs[0];it=[]
        for a in range(ncost(b)):
            me=Mesh(wrestler(c["wid"],a,0));im=np.concatenate([still(me,bscale(c["wid"]),110,190,y) for y in(35,215)],1);it.append(("%d"%a,Image.fromarray(im)))
        cols=8;I=Image.new("RGB",(cols*220,-(-len(it)//cols)*204),BG)
        from PIL import ImageDraw;dd=ImageDraw.Draw(I)
        for n,(t,im) in enumerate(it):I.paste(im,(n%cols*220,n//cols*204+12));dd.text((n%cols*220+3,n//cols*204),"costume "+t,fill=(255,255,255))
        I.save(d+"costumes_body%d_shown_on_%s.png"%(b,c["slug"]))
if __name__=="__main__":
    import sys,time
    t=time.time();a=sys.argv[1]
    if a=="scenes":
        A=arenas();S=stages();pickle.dump({k:{x:(g.V,g.UV,g.C,g.TI,g.tex) for x,g in q.items()} for k,q in(("a",A),("s",S))},open("scenes.pkl","wb"))
    if a=="lib":library()
    if a=="cos":costumes()
    print(a,time.time()-t)
