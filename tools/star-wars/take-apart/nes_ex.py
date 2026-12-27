import os,re,json,csv,shutil,struct
from nesl import *
O=S+"pkg/star-wars-nes/";shutil.rmtree(O,ignore_errors=True)
for d in "graphics/tiles graphics/sprites graphics/screens levels text sound/tables".split():os.makedirs(O+d)
def save(a,f,k=1):Image.fromarray(a if k==1 else a.repeat(k,0).repeat(k,1)).save(O+f,optimize=True)
G=np.array([[0,0,0],[104,104,104],[184,184,184],[255,255,255]],np.uint8)
# raw tiles, 4 KB per sheet (256 tiles)
for i in range(32):
    t=T[i*256:i*256+256].reshape(16,16,8,8).transpose(0,2,1,3).reshape(128,128);save(G[t],"graphics/tiles/chr_%02X.png"%(i*4),3)
open(O+"graphics/tiles/chr.bin","wb").write(CHR)
# sprites
w=lambda b,a:w16(b,a)
bk=lambda a:10 if a<0xc000 else 5
SP=[];n=0
def frame(p,pal):
    b=bk(p);xo,yo,cb,W,H=pr(b,p,5)
    if not(0<W<=12 and 0<H<=12) or cb>127:return
    im=np.zeros((H*16,W*8,4),np.uint8);d=pr(b,p+5,2*W*H)
    for i in range(W*H):
        t,at=d[2*i],d[2*i+1]
        if not t:continue
        k=cb*64+(t&0x3e);q=np.concatenate([T[k],T[k+1]])
        if at&0x40:q=q[:,::-1]
        if at&0x80:q=q[::-1]
        y,x=divmod(i,W);c=pal[q];c=np.dstack([c,np.where(q>0,255,0)]).astype(np.uint8);im[y*16:y*16+16,x*8:x*8+8]=c
    return im,xo,yo,cb,W,H
for ty in range(1,64):
    a,c=w(10,0xa761+2*ty),w(10,0xa7e1+2*ty)
    if a==0xffff:continue
    pl=pr(15,0xfdba+4*ty,4);pal=PALN[[0]+[x&63 for x in pl[1:]]]
    if not any(pl):pal=G
    fr=[]
    for i in range((c-a)//2):
        p=w(bk(a),a+2*i);f=frame(p,pal) if 0xa000<=p<0xe000 else None
        fr.append(f)
        SP.append((ty,i,"%04X"%p,bk(p))+((f[4],f[5],f[1],f[2],f[3]) if f else("","","","","")))
    g=[f for f in fr if f]
    if not g:continue
    cw=max(f[0].shape[1] for f in g)+4;chh=max(f[0].shape[0] for f in g)+4;cols=min(12,len(fr));im=np.zeros((-(-len(fr)//cols)*chh,cols*cw,4),np.uint8)
    for i,f in enumerate(fr):
        if f:y,x=divmod(i,cols);h,wd=f[0].shape[:2];im[y*chh+2:y*chh+2+h,x*cw+2:x*cw+2+wd]=f[0]
    save(im,"graphics/sprites/type_%02d.png"%ty,2);n+=len(g)
    # animations
with open(O+"graphics/sprites/frames.csv","w",newline="") as f:csv.writer(f).writerows([("type","frame","address","bank","tiles_wide","tiles_high_8x16","x_origin","y_origin","chr_bank_1k")]+SP)
an=[("type","state","address","frames")]
for ty in range(1,64):
    a,c=w(10,0xa761+2*ty),w(10,0xa7e1+2*ty)
    if a==0xffff:continue
    first=0xffff;s=0
    while c+2*s<first and s<64:
        p=w(bk(c),c+2*s)
        if not 0xa000<=p<0xe000:break
        if p>c:first=min(first,p)
        q=pr(bk(p),p,64);l=[]
        for x in q:
            if x in(0xfd,0xfe,0xff):l.append({0xff:"loop",0xfe:"hold",0xfd:"remove"}[x]);break
            l.append(str(x))
        an.append((ty,s,"%04X"%p," ".join(l)));s+=1
csv.writer(open(O+"graphics/sprites/animations.csv","w",newline="")).writerows(an)
print("sprite frames",n,"anim",len(an)-1)
# levels
seen={};lines=[("level","blocks_wide","blocks_high","tile_bank","same_map_as","objects","music","palette")];objs=[("level","x_pixels","y_pixels","object_type","slot")]
MUS=pr(13,0xdef5,40)
for l in range(1,40):
    if lw(0xdb85,l) in(0,0xffff) or l in(7,20):continue
    L=level(l)
    r=L["obj"];cnt=r[0]|r[1]<<8;c=r[2:258];o=r[258:];k=0;ft=w(8,0xb783+2*l);n_=0
    tyt=P[(14 if ft<0xa000 else 1)*8192+(ft&8191):][:128]
    for i in range(256):
        for _ in range(c[i]):
            if k<cnt:
                t,s,x=o[k],o[cnt+k],o[2*cnt+k];y=i^x
                if L["h"]<256:y%=L["h"] if L["h"]&(L["h"]-1)==0 else 256
                objs.append((l,x*32+(s&15)*2,y*32+(s>>4)*2,tyt[t&127],t&127));n_+=1
            k+=1
    assert k==cnt,(l,k,cnt)
    key=(L["map"],L["blocks"],L["pal"]);same=seen.get(key,"")
    lines.append((l,L["w"],L["h"],L["chr"],same,n_,"$%02X"%MUS[l],L["pal"].hex(" ")))
    b="levels/level_%02d"%l
    if same=="":
        seen[key]=l;im=draw(L);save(im,b+".png")
        n0=len(L["attr"]);B=dict(L,w=16,h=16,map=bytes(range(256)));Bm=draw(B);save(Bm[:-(-n0//16)*32],b+"_blocks.png")
        with open(O+b+"_map.csv","w",newline="") as f:
            for y in range(L["h"]):csv.writer(f).writerow(L["map"][y*L["w"]:(y+1)*L["w"]])
        with open(O+b+"_blocks.csv","w",newline="") as f:
            f.write("block,attributes,collision,"+",".join("tile%d"%i for i in range(16))+"\n")
            for i in range(n0):f.write("%d,%d,%d,%s\n"%(i,L["attr"][i],L["col"][i],",".join(map(str,L["blocks"][i*16:i*16+16]))))
csv.writer(open(O+"levels/levels.csv","w",newline="")).writerows(lines);csv.writer(open(O+"levels/objects.csv","w",newline="")).writerows(objs)
print("levels",len(lines)-1,"unique",len(seen),"objects",len(objs)-1)
# screens
RAM=open(S+"nes/ram.bin","rb").read()
def nt(d,cb,pal,c2=None,colour=True):
    t=np.concatenate([T[c*64:c*64+64] for c in(cb,cb+1)+((c2,c2+1) if c2 is not None else(cb+2,cb+3))]);d=bytes(d)+bytes(1024-len(d));im=np.zeros((240,256),np.uint8)
    for y in range(30):
        for x in range(32):
            p=d[960+y//4*8+x//4]>>((y%4//2)*4+(x%4//2)*2)&3;q=t[d[y*32+x]];im[y*8:y*8+8,x*8:x*8+8]=np.where(q,q+4*p,0)
    return (PALN[np.array([x&63 for x in pal])] if pal is not None else np.tile(G,(4,1)))[im]
g=lambda a,i:pr(0,a+i,1)[0]
SCR=[]
PAL=json.load(open(S+"assets/scrpal.json")) if os.path.exists(S+"assets/scrpal.json") else {}
for i in range(9):
    b,cb,src,sz=g(0xb69a,i),g(0xb6a3,i),g(0xb6ac,i)|g(0xb6b5,i)<<8,g(0xb6be,i)|g(0xb6c7,i)<<8
    d,_=unpack(b,src,sz);pp=PAL.get(str(i));save(nt(d,cb,bytes.fromhex(pp) if pp else None),"graphics/screens/screen_%d.png"%i,2);SCR.append(("screen_%d"%i,b,"%04X"%src,sz,cb))
d,_=unpack(7,0xd39e,0x400);save(nt(d,12,pr(0,0xbcbf,16)),"graphics/screens/status_screen.png",2)
for i in range(3):
    at=lambda a:pr(2,a+i,1)[0]
    o=0x1000+0;cbank=at(0xa575);adr=at(0xa581)<<8|at(0xa57e);n_=at(0xa58a)|at(0xa58d)<<8;off=cbank*1024+(adr-0x1000 if adr<0x1800 else adr-0x1000)
    raw=CHR[off:off+n_+16]
    globals()["P"]=P+b"";sv=P;q=bytearray(P);q[2*8192:2*8192+len(raw)]=raw
    import nesl;nesl.P=bytes(q)+b"";d,_=nesl.unpack(2,0xa000,at(0xa584)|at(0xa587)<<8);nesl.P=sv
    save(nt(d,0,RAM[0x1d74+32*i:0x1d84+32*i],at(0xa578)),"graphics/screens/cockpit_%d.png"%i,2)
# scripts
LEN=pr(0,0xa07b,14);OPS="newline palette cursor timer wait tile_bank show_picture hide show clear print end call return".split()
txt=[];used=set()
def script(a,out,pics,sid,st,depth=0):
    for _ in range(400):
        o=g(a,0)
        if o>13:out.append("%04X ?%02X"%(a,o));return
        x=pr(0,a+1,8);s="%04X %s"%(a,OPS[o])
        if o==1:s+=" %d: %s"%(x[0],x[1:5].hex(" "));st["pal"][x[0]*4:x[0]*4+4]=x[1:5]
        elif o==2:s+=" x=%d y=%d"%(x[0],x[1]);st["x0"]=st["x"]=x[0];st["y"]=x[1]
        elif o in(3,4):s+=" %d"%x[0]
        elif o==5:s+=" %d"%x[0];st["c2"]=x[0]
        elif o==6:
            src=x[2]|x[3]<<8;sz=x[4]|x[5]<<8;pp=x[6]|x[7]<<8;s+=" bank=%d tiles=%d data=%04X size=%d palette=%04X"%(x[0],x[1],src,sz,pp)
            if st["dirty"]:pics.append(snap(st))
            d,_=unpack(x[0],src,sz);st.update(nt=bytearray(d)+bytearray(1024-len(d)),cb=x[1],c2=x[1]+2,pal=bytearray(pr(0,pp,16)),dirty=True)
        elif o==9:
            if st["dirty"]:pics.append(snap(st))
            st["nt"]=bytearray(1024);st["dirty"]=False
        elif o==0:st["y"]+=2;st["x"]=st["x0"]
        elif o==10:
            p=x[1]|x[2]<<8;p0=p;t="";st["dirty"]=True
            while True:
                c=g(p,0);p+=1
                if c&0x80:break
                if c==0:t+="\n";st["y"]+=2;st["x"]=st["x0"];continue
                t+=chr(c)
                if st["y"]<30:st["nt"][st["y"]*32+st["x"]%32]=c+0x60&255
                st["x"]+=1
                if st["x"]>=32:st["x"]=0;st["y"]+=1
            st["y"]+=2;st["x"]=st["x0"];used.add(p0);s+=" speed=%d text=%04X %r"%(x[0],p0,t);txt.append((sid,"%04X"%p0,t))
        out.append(s)
        if o==12:
            if depth<4:script(x[0]|x[1]<<8,out,pics,sid,st,depth+1)
        if o in(11,13):return
        a+=LEN[o]
def snap(st):return nt(st["nt"],st["cb"],st["pal"],st["c2"])
with open(O+"text/cutscene_scripts.txt","w") as f:
    f.write("Cutscene scripts (bank 0). Command table at $A089, lengths at $A07B, script table at $A9EB.\n")
    import collections
    todo=[(0x40+i,w(0,0xa9eb+2*i)) for i in range(30)]+[("logo_1",0xa468),("logo_2",0xa4ba)]
    for sid,a in todo:
        nm=sid if isinstance(sid,str) else "%02X"%sid;out=[];pics=[];st=dict(nt=bytearray(1024),cb=0,c2=18,pal=bytearray(b"\x0f\x10\x20\x30"*4),x=0,x0=0,y=0,dirty=False)
        script(a,out,pics,nm,st);
        if st["dirty"]:pics.append(snap(st))
        f.write("\n== scene %s ==\n"%nm+"\n".join(out)+"\n")
        for i,p in enumerate(pics):save(p,"graphics/screens/scene_%s_%d.png"%(nm,i),2)
print("scene text",len(txt))
with open(O+"text/cutscene_text.txt","w") as f:
    for s,a,t in txt:f.write("[scene %s, $%s]\n%s\n\n"%(s,a,t))
# every other string: bytes 20-7E ended by >=80 or 00
with open(O+"text/all_strings.csv","w",newline="") as f:
    c=csv.writer(f);c.writerow(("bank","cpu_address","text"));k=0
    for m in re.finditer(rb"[ -~]{4,}",P):
        s=m[0].decode();L_=[ch for ch in s if ch.isalpha() or ch==" "]
        bnk=m.start()>>13;ad=(m.start()&8191)+{14:0x8000,15:0xe000}.get(bnk,0xc000 if bnk in(4,5,6,7,8,9,12,13) else 0xa000)
        if len(L_)>=.75*len(s) and re.search("[aeiouAEIOU]",s) and (len(s)>6 or bnk==0) and len(set(s))>3:c.writerow((bnk,"%04X"%ad,s));k+=1
print("strings",k)
