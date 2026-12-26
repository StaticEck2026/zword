import csv,os,sys
from lib import *
from inv import K
import glb,inspect,fs
O="out/complete/"
def data():
    os.makedirs(O+"data/files",exist_ok=True);w=csv.writer(open(O+"data/file_index.csv","w",newline=""));w.writerow("file rom_offset stored_bytes unpacked_bytes compressed kind".split())
    tb=0xCE2752;off=[struct.unpack(">I",D[tb+4*i:tb+4*i+4])[0] for i in range(N+1)];cov=0;bad=0
    pf={};[pf.update({c["pf"]:("profile",c["name"]),c["pf"]+1:("ai and move table",c["name"]),c["pf"]+2:("move sheet",c["name"])}) for c in CH]
    def kind(i,g):
        if i==756:return "vertex list without triangles"
        if i in(1001,1115):return "texture (grey)"
        if i<3:return "font"
        if g[:3]==b"TEX":return "image"
        if i in(10,12,59) or 37<=i<=48:return "image archive"
        if 49<=i<=54:return "raw image"
        if 55<=i<=71:return "stage geometry or texture archive"
        if 294<=i<=298:return "table"
        if 299<=i<527:return "%s, %s"%pf[i] if i in pf else "wrestler table"
        if i==527:return "motion table"
        if 528<=i<=548:return "music"
        if i>=3641:return "motion"
        return {"tex":"texture","pal":"palette","model":"model"}.get(K.get(i),"unknown")
    for i in range(1,N+1):
        g=get(i);a=(off[i-1]&~1)+0xDAC50;b=(off[i]&~1)+0xDAC50 if i<N else None;c=off[i-1]&1
        n=(b or 0xCE2752)-a;cov+=n;k=kind(i,g);w.writerow([i,"%06X"%a,n,len(g),"yes" if c else "no",k]);open(O+"data/files/%04d.bin"%i,"wb").write(g)
    print("files",N,"stored bytes",cov,"first",hex((off[0]&~1)+0xDAC50),"table",hex(tb),hex(tb+4*N))
    segs=[(0,0x1000,"cartridge header and boot code"),(0x1000,0x3c770,"main code"),(0x3c770,0x834a0,"menus code"),(0x834a0,0xdac50,"match code"),(0xdac50,0xCE2752,"7,657 files"),(0xCE2752,0xCE9F00,"file table"),(0xCE9F00,0xCEC610,"music instrument table"),(0xCEC610,0xE35070,"music samples"),(0xE35070,0xE3B300,"effects instrument table"),(0xE3B300,0xFC0A80,"effects samples"),(0xFC0A80,len(D),"empty")]
    w=csv.writer(open(O+"data/rom_map.csv","w",newline=""));w.writerow("start end bytes contents".split());[w.writerow(["%06X"%a,"%06X"%b,b-a,t]) for a,b,t in segs];print("tail values",set(D[0xFC0A80:]))
    for a,b,n in((0,0x1000,"header_and_boot"),(0xCE2752,0xCE9F00,"file_table"),(0xCE9F00,0xE35070,"music_bank"),(0xE35070,0xFC0A80,"effects_bank")):open(O+"data/%s.bin"%n,"wb").write(D[a:b])
    q=get(527);w=csv.writer(open(O+"../anim_index.csv","w",newline=""));w.writerow("motion_file move_id seconds keys role partner_file used_by_wrestlers gif table_record_hex".split())
    J={x:name(j) for j in jobs() for x in j}
    for f in range(3641,7658):
        m=f-4363;a=Anim(f);r=q[36*(f-3641):36*(f-3641)+36];w.writerow([f,m if m>0 else "",a.keys/10,a.keys,"attacker" if m in PA else "receiver" if m in RP else "shared" if m<=0 else "single",(PA.get(m) or RP.get(m) or -4363)+4363 or "",len(WH[m]) if m>0 else "",J[f]+".gif",r.hex()])
def ani():
    d="out/anim3d/";os.makedirs(d,exist_ok=True);c=BYS["bret-hart"];a=attire(c["wid"],0);P=wrestler(c["wid"],a[0],a[1],15,a[2]);me=Mesh(P);rest=np.array([(*REST[j],0) for j in range(20)],float);PN=glb.JN+["hair"]
    for s in range(3641,7658,400):
        e=min(s+400,7658);glb.char(d+"motions_%04d-%04d.glb"%(s,e-1),"motions",me,1,[("%04d"%f,Anim(f)) for f in range(s,e)],["%s_%04d"%(PN[p[0]],p[2]) for p in P],rest)
globals()[sys.argv[1]]()
