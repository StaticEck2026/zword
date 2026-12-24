"""Levels, pictures, sound, music, text."""
from common import *
from rmap import draw
from lv import planes
from PIL import ImageDraw
import csv,os,sys,struct,wave,subprocess,shutil,json
O="O/lion-king-dos/"
C1=open("obj1.bin","rb").read()
def cell(p): v=p[::2,::2].astype(int);return np.where(v,(((v&0x1f)>>1)+((v&0xfe0)>>2)),0)
def objdef(i):
    h,d=struct.unpack_from("<II",C1,0x5c5c+8*i)
    if h==0x16277 : return h,d,None
    r=None
    if h in(0x167fa,0x167d7,0x179fc,0x17945,0x17968): r=fx.get(d+6)
    return h,d,(r if r and frame(r) else None)
def comp(r): return struct.unpack_from("<4h",D,r-B+2),struct.unpack_from("<2h",D,r-B+14),bank[D[r-B+19]],D[r-B+18]
def save(a,pal,f):
    im=Image.fromarray(a,"P");im.putpalette(pal.tobytes());im.save(f,optimize=False);return im
def level(f,out,title,li):
    os.makedirs(out,exist_ok=True);pal,t,L=planes(f);info=[]
    T=np.concatenate([np.zeros((1,8,8),"u1"),t]);n=len(T);R=-(-n//32);g=np.zeros((R*32,8,8),"u1");g[:n]=T
    save(g.reshape(R,32,8,8).transpose(0,2,1,3).reshape(R*8,256),pal,out+"/tiles.png")
    for k,l in enumerate(L):
        q=[draw(pal,t,p[:,:,None],2) for p in l[:2 if len(l)<4 else 1]];s=f"_{k+1}" if len(L)>2 and len(l)==4 else ""
        if len(l)<4:
            nm_=f"picture_{k+1}" if len(L)>2 or "LEVEL4" in f else "background"
            a=q[0] if len(l)==1 else np.where(q[1],q[1],q[0]);save(a,pal,f"{out}/{nm_}.png");np.savetxt(f"{out}/{nm_}_tiles.csv",l[0],"%d",",");info.append((nm_,a.shape[1],a.shape[0],0));continue
        a=q[0];m=save(a,pal,f"{out}/map{s}.png").convert("RGB")
        fr=np.repeat(np.repeat((l[0]&0x2000)>0,8,0),8,1)&(a>0);fg=np.zeros(a.shape+(4,),"u1");fg[fr]=np.concatenate([pal[a[fr]],np.full((fr.sum(),1),255,"u1")],1);fg=Image.fromarray(fg)
        if fr.any(): fg.save(f"{out}/map{s}_in_front_of_characters.png")
        np.savetxt(f"{out}/tiles{s}.csv",l[0],"%d",",");ct=cell(l[1]);c=cell(l[2]);o=cell(l[3])
        np.savetxt(f"{out}/ground_contours{s}.csv",ct,"%d",",");np.savetxt(f"{out}/surface_types{s}.csv",c,"%d",",")
        ov=np.zeros((c.shape[0]*16,c.shape[1]*16,4),"u1");CC=open("raw/CONTOUR.CON","rb").read()
        im=Image.fromarray((np.asarray(m)*0.55).astype("u1")).convert("RGBA")
        for y,x in zip(*c.nonzero()): ov[y*16:y*16+16,x*16:x*16+16]=(255,60,40,110) if c[y,x]>=0xb0 else (60,160,255,110)
        for y,x in zip(*ct.nonzero()):
            for i in range(16):
                z=CC[int(ct[y,x])*16+i]&31
                if z: ov[max(0,y*16+z-2):y*16+z,x*16+i]=(255,240,60,255)
        im.alpha_composite(Image.fromarray(ov));im.convert("RGB").save(f"{out}/map{s}_collision.png")
        im=m.copy();d=ImageDraw.Draw(im);rows=[]
        for y,x in zip(*o.nonzero()):
            i=int(o[y,x]);h,df,r=objdef(i) if i<198 else (0,0,None);nme=""
            if r:
                hb,og,fn,pi=comp(r);nme=full(fn)
                if fn not in LOADED[li]: rows.append([i,int(x)*16,int(y)*16,nme+' (its pictures are not loaded in this level)','','',hex(h),hex(df)]);continue
                sp_=rgba(fn,pi,li);im.paste(sp_,(int(x)*16-og[0],int(y)*16-og[1]),sp_)
            else: d.rectangle((x*16,y*16,x*16+15,y*16+15),outline=(255,255,0));d.text((x*16+1,y*16+2),str(i),(255,255,0))
            rows.append([i,int(x)*16,int(y)*16,nme,fn if r else "",pi if r else "",hex(h),hex(df)])
        im.paste(fg,(0,0),fg)
        for r in rows:
            if not r[4]: x,y=r[1:3];d.rectangle((x,y,x+15,y+15),outline=(255,255,0));d.text((x+1,y+2),str(r[0]),(255,255,0))
        im.save(f"{out}/map{s}_with_objects.png")
        csv.writer(open(f"{out}/objects{s}.csv","w")).writerows([["object_id","x","y","first_picture","sprite_file","picture","spawn_routine","definition"]]+rows);info.append(("map"+s,a.shape[1],a.shape[0],len(rows),sum(1 for r in rows if r[4])))
    print(title,info,flush=True)
def lv(i):
    i=int(i)
    if i<10: level(f"raw/LEVEL{i+1}.MAP",f"{O}levels/{i+1:02d}_{re.sub('[^a-z]+','_',LEV[i].lower().replace(chr(39),''))}",PN[i],i)
    elif i==10: level("raw/BONUS.MAP",O+"levels/11_bonus_stages",PN[10],10)
    else:
        os.makedirs(O+"graphics/pictures",exist_ok=True)
        for n in("TITLES","CREDITS","PEOPLE_S"):
            pal,t,L=planes(f"raw/{n}.MAP")
            for k,l in enumerate(L): print(n,k,save(draw(pal,t,l[0][:,:,None],2),pal,f"{O}graphics/pictures/{n}_{k+1}.png").size)
        os.makedirs(O+"graphics/palettes",exist_ok=True)
        for n,p in zip(PN,PAL): Image.fromarray(np.repeat(np.repeat(p.reshape(16,16,3),12,0),12,1)).save(f"{O}graphics/palettes/{re.sub('[^A-Za-z0-9]+','_',n)}.png")
        json.dump({n:p.tolist() for n,p in zip(PN,PAL)},open(O+"graphics/palettes/palettes.json","w"))
if __name__=="__main__": lv(sys.argv[1])
