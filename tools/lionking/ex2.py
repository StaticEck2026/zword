"""Pictures, frame sheets, animations (GIF + CSV + JSON)."""
from ex1 import *
from PIL import ImageDraw
HZ=1193182/0x2e36/2
def bg(im,c=(58,74,92)): b=Image.new("RGB",im.size,c);b.paste(im,(0,0),im);return b
def sprites():
    os.makedirs(O+"graphics/sheets",exist_ok=True);rows=[]
    used=collections.Counter((n,i) for r in fr for *_,n,i in [comp(r)])
    for f in sorted(os.listdir("raw")):
        if not f.endswith(".MCH"): continue
        n=f[:-4];F=sp(n);d=O+"graphics/sprites/"+n;os.makedirs(d,exist_ok=True);ims=[rgba(n,i) for i in range(len(F))]
        for i,im in enumerate(ims):
            im.save(f"{d}/{n}_{i:02d}.png");rows.append([n,full(n),group(n),i,F[i][0],F[i][1],used[(n,i)],PN[palno(n)],f"graphics/sprites/{n}/{n}_{i:02d}.png"])
        W=max(200,min(1000,sum(i.width+4 for i in ims)));x=y=h=0;pos=[]
        for im in ims:
            if x+im.width+4>W and x: x=0;y+=h+14;h=0
            pos.append((x+2,y+12));x+=im.width+4;h=max(h,im.height)
        W=max(W,max(i.width for i in ims)+4);s=Image.new("RGB",(W,y+h+16),(58,74,92));dr=ImageDraw.Draw(s)
        for i,(im,p) in enumerate(zip(ims,pos)): s.paste(im,p,im);dr.text((p[0],p[1]-12),str(i),(255,255,160))
        s.save(f"{O}graphics/sheets/{n}.png")
    csv.writer(open(O+"graphics/sprites.csv","w")).writerows([["file","name","group","picture","width","height","times_used_by_frame_records","colours_from","png"]]+rows);print("pictures",len(rows))
def anims_():
    rows=[];J=[];big=[];os.makedirs(O+"animations",exist_ok=True)
    for n in sorted(nm,key=lambda n:(GROUPS.index(group(n)),n)):
        for k,v in enumerate(nm[n]):
            P,lp=play(v);g=group(n);t=full(n)+(f" ({k+1})" if len(nm[n])>1 else "");bx=[]
            for (tk,r,fx_,fy,x,y,_) in P:
                b,at,o,f,i=comp(r);tx,ty,w,h=trim(f,i);o=(o[0]-tx,o[1]-ty);l=x+(o[0]-w if fx_ else -o[0]);u_=y+(o[1]-h if fy else -o[1]);bx.append((l,u_,l+w,u_+h))
            if max(b[2] for b in bx)-min(b[0] for b in bx)>420 or max(b[3] for b in bx)-min(b[1] for b in bx)>420: bx=[(b[0]-p[4],b[1]-p[5],b[2]-p[4],b[3]-p[5]) for b,p in zip(bx,P)];big.append(t)
            L,T=min(b[0] for b in bx),min(b[1] for b in bx);W,H=max(b[2] for b in bx)-L,max(b[3] for b in bx)-T
            slug=re.sub("[^a-z0-9]+","_",g.lower()).strip("_");d=f"{O}animations/{slug}";os.makedirs(d,exist_ok=True)
            fn=f"{n}_{k+1}.gif" if len(nm[n])>1 else n+".gif"
            im=[];du=[]
            for (tk,r,fx_,fy,x,y,_),b in zip(P,bx):
                *_,f,i=comp(r);tx,ty,w,h=trim(f,i);q=rgba(f,i).crop((tx,ty,tx+w,ty+h))
                if fx_: q=q.transpose(0)
                if fy: q=q.transpose(1)
                c=Image.new("RGB",(W+4,H+4),(58,74,92));c.paste(q,(b[0]-L+2,b[1]-T+2),q);z=3 if max(W,H)<110 else 2 if max(W,H)<200 else 1
                im.append(c.resize((c.width*z,c.height*z),0));du.append(max(20,round(tk/HZ*100)*10))
            im[0].save(f"{d}/{fn}",save_all=True,append_images=im[1:],duration=du,loop=0)
            rows.append([t,g,n,hex(v),len(P),lp,sum(p[0] for p in P),round(sum(p[0] for p in P)/HZ,2),W,H,P[-1][4],P[-1][5]," ".join(f"{comp(p[1])[3]}:{comp(p[1])[4]}x{p[0]}" for p in P),f"animations/{slug}/{fn}"])
            J.append(dict(name=t,group=g,file=n,address=hex(v),loops_to_step=lp,steps=[dict(sprite=comp(p[1])[3],picture=comp(p[1])[4],ticks=p[0],flip_x=p[2],flip_y=p[3],x=p[4],y=p[5],origin=comp(p[1])[2],hit_box=comp(p[1])[0]) for p in P]))
    csv.writer(open(O+"animations/animations.csv","w")).writerows([["name","group","main_sprite_file","address","steps","loops_back_to_step","ticks","seconds","width","height","moves_x","moves_y","pictures_x_ticks","gif"]]+rows)
    json.dump(dict(ticks_per_second=round(HZ,2),animations=J),open(O+"animations/animations.json","w"),separators=(",",":"))
    csv.writer(open(O+"animations/frame_records.csv","w")).writerows([["address","sprite","picture","hit_x1","hit_y1","hit_x2","hit_y2","attach_x","attach_y","origin_x","origin_y"]]+[[hex(r),f,i,*b,*a,*o] for r in sorted(fr) for b,a,o,f,i in [comp(r)]])
    print("animations",len(rows),"rate",HZ,"camera follows:",big)
if __name__=="__main__": globals()[sys.argv[1]]()
