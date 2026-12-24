"""Animated scenery, object table, text, code listing and raw data."""
from ex3 import *
import pickle
SKIP=(0x52700,0x52c00) # start-up question from the manual: never listed or decoded
def blk():
    # level 6: 45 tiles replaced from the tile named at column 30 of the top row; level 10: runs named in the background layer; 4 pictures, 5 steps each
    f="raw/LEVEL6.MAP";pal,t,L=planes(f);b=np.frombuffer(open("raw/LEVEL6.BLK","rb").read(),"u1").reshape(4,-1,8,8);s=int(L[0][0].ravel()[30]&0x1fff)-1
    p=L[0][0];an=((p&0xfff)>s)&((p&0xfff)<=s+45);best=max(((an[y:y+50,x:x+80].sum(),y,x) for y in range(0,p.shape[0]-49,4) for x in range(0,p.shape[1]-79,4)));_,y,x=best;out=[]
    for k in range(4): q=t.copy();q[s:s+45]=b[k];out.append(Image.fromarray(pal[draw(pal,q,p[y:y+50,x:x+80,None],2)]))
    out[0].save(O+"levels/06_hakuna_matata/moving_water.gif",save_all=True,append_images=out[1:],duration=100,loop=0);print("L6",s,best,an.sum())
    f="raw/LEVEL10.MAP";pal,t,L=planes(f);b=np.frombuffer(open("raw/LEVEL10.BLK","rb").read(),"u1").reshape(4,-1,8,8);p=L[1][0];w=p.ravel();R=[(0xc02,2)]+[(z,8) for z in(0xc80,0xd00,0xd80,0xe00,0xe80,0xf00)];out=[]
    for k in range(4):
        q=t.copy();i=0
        for z,n in R: s=int(w[z//2]&0x1fff)-1;q[s:s+n]=b[k][i:i+n];i+=n
        out.append(Image.fromarray(pal[draw(pal,q,p[:,:,None],2)]))
    out[0].save(O+"levels/10_pride_rock/background_burning.gif",save_all=True,append_images=out[1:],duration=100,loop=0);out[1].save("v.png")
def rest():
    where=collections.defaultdict(set);cnt=collections.Counter()
    for r,_,fs in os.walk(O+"levels"):
        for f in fs:
            if f.startswith("objects"):
                for q in csv.DictReader(open(r+"/"+f)): where[int(q["object_id"])].add(os.path.basename(r)[:2]);cnt[int(q["object_id"])]+=1
    rows=[]
    for i in range(198):
        h,d,r=objdef(i)
        if h==0x16277: continue
        c=comp(r) if r else None;rows.append([i,full(c[2]) if c else "",c[2] if c else "",c[3] if c else "",cnt[i]," ".join(sorted(where[i])),hex(h),hex(d)])
    csv.writer(open(O+"levels/object_types.csv","w")).writerows([["object_id","first_picture","sprite_file","picture","times_placed","levels","spawn_routine","definition"]]+rows);print("object types",len(rows),"placed",sum(cnt.values()))
    os.makedirs(O+"text",exist_ok=True)
    T=[(B+m.start(),m.group().decode()) for m in re.finditer(rb"[ -~]{4,}",D) if not SKIP[0]<=B+m.start()<SKIP[1] and B+m.start()<0x68000]
    T=[(a,s) for a,s in T if re.search("[A-Za-z]{3}",s)]
    csv.writer(open(O+"text/program_text.csv","w")).writerows([["address","text"]]+[[hex(a),s.strip()] for a,s in T]);print("text",len(T))
    for a,b in (("PEOPLE_S_1","credits_text"),): shutil.copy(f"{O}graphics/pictures/{a}.png",f"{O}text/{b}.png")
    shutil.copy(O+"graphics/sheets/LEVELS.png",O+"text/level_names.png")
def code():
    R={x[0]:x for x in pickle.load(open("dec.pkl","rb"))};bl=open("code.asm").read().split("\n\n");d=O+"code/";os.makedirs(d+"c",exist_ok=True)
    omit=set();out=[];rows=[];C=collections.defaultdict(list);opn=0
    for b in bl:
        b=b.strip("\n");m=re.match(r"sub_([0-9a-f]+):",b)
        if not m: out.append(b);continue
        a=int(m[1],16)
        if any(SKIP[0]<=int(x,16)<SKIP[1] for x in re.findall(r"0x(5[0-9a-f]{4})\b",b)): omit.add(a);continue
        out.append(b);n=b.count("\n");s=R.get(a);u_=len(s[2]) if s and s[2] and not isinstance(s[2],str) else 0
        rows.append([hex(a),n,s[1] if s else "",u_]);
        if s and s[3]: C[a>>12].append(f"/* {hex(a)}, {n} instructions"+(f", {u_} not modelled" if u_ else "")+" */\n"+s[3].rstrip())
    open(d+"lionking_x86.asm","w").write("; LIONKING.EXE, 32-bit code loaded at 0x10000, data at 0x50000\n\n"+"\n\n".join(out)+"\n")
    csv.writer(open(d+"functions.csv","w")).writerows([["address","instructions","c_status","instructions_not_in_c"]]+rows)
    for k,v in C.items(): open(f"{d}c/{k:x}000.c","w").write("\n\n".join(v)+"\n")
    t="\n".join(open(d+"c/"+f).read() for f in os.listdir(d+"c"))+open(d+"lionking_x86.asm").read()
    print("functions",len(rows),"left out",len(omit),"complete C",sum(r[2]=="complete" for r in rows),"refs to left-out data",len([x for x in re.findall(r"(?:0x|g_)(5[0-9a-f]{4})\b",t) if SKIP[0]<=int(x,16)<SKIP[1]]))
def data():
    d=O+"data/unpacked_files/";shutil.copytree("raw",d,dirs_exist_ok=True);rows=[]
    for f in sorted(os.listdir("raw")):
        x=f.rsplit(".",1)[-1] if "." in f else "";n=f.rsplit(".",1)[0]
        k,w=dict(MCH=("sprites: "+full(n),f"graphics/sprites/{n}/"),MAP=("level or picture","levels/ or graphics/pictures/"),AMF=("music module (DSMI AMF 1.4)","sound/music/"),BLK=("moving scenery tiles, 4 pictures","levels/06*/moving_water.gif, levels/10*/background_burning.gif"),CON=("ground slope heights, 256 x 16","levels/*/ground_contours*.csv")).get(x,("sound sample, 8-bit unsigned, 12604 Hz","sound/effects/"+f+".wav"));rows.append([f,os.path.getsize("raw/"+f),k,w])
    csv.writer(open(O+"data_map.csv","w")).writerows([["file","bytes","what_it_is","where_it_went"]]+rows);print("data",len(rows))
if __name__=="__main__": globals()[sys.argv[1]]()
