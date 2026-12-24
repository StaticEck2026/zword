# code, text, team data, data files, sound
import sys,csv,re,pickle,os,shutil,json,struct,subprocess,bisect,collections
from d import s,B
O="O/pkg/"
def mk(x):os.makedirs(O+x,exist_ok=True);return O+x.rstrip("/")+"/"
part=sys.argv[1];p=s.p;end=s.end
KNOWN={0x102464:"stop_with_error_number",0x10594c:"load_file",0x103464:"build_sprites_from_table",0x103716:"build_one_sprite",0x108cac:"step_all_player_animations",0x108cc8:"step_one_animation",0x108f10:"set_animation",0x108eba:"set_animation_2",0x10504c:"recolour_sprite",0x10f3fa:"random_number",0x101f08:"set_screen_address",0x1032a4:"fade_palette",0x107448:"music_player_every_frame",0x10744c:"music_player_load",0x107450:"music_player_effect",0x107454:"music_player_song",0x10745c:"music_player_volume",0x107460:"music_player_stop",0x103ed8:"palette_24bit_to_12bit",0x128e42:"set_kit_colours",0x128eae:"kit_colour_to_palette",0x10a31c:"make_shirt_name_pictures",0x115788:"player_control_and_states",0x11345e:"keeper_dive",0x113404:"keeper_catch",0x11353a:"sliding_tackle",0x113694:"diving_header",0x109b9e:"referee_show_card"}
KNOWN={a:n for a,n in KNOWN.items() if a in s.subs or a in s.own}
nm=lambda a:KNOWN.get(a,"sub_%06x"%a)
if part=="code":
    ins,subs=s.ins,sorted(x for x in s.subs if x in s.ins);dec=sorted(pickle.load(open("w/dec.pkl","rb")))
    fof=lambda a:subs[max(0,bisect.bisect(subs,a)-1)];ends={}
    for a in sorted(ins):ends[fof(a)]=a+ins[a][0]
    strs={}
    for a,d in ins.items():
        for r in range(a,a+d[0]):
            if r in s.rel:
                t=s.L(r)
                if t not in s.own and t<end:
                    m=re.match(rb"[ -~\x9c]{4,}(?=\0)",p[t-B:t-B+80])
                    if m:strs.setdefault(fof(a),[]).append(m[0].decode("latin1"))
    cs=collections.defaultdict(set)
    for t,ss in s.calls.items():
        for a in ss:cs[fof(a)].add(t)
    d=mk("code/c");fw=csv.writer(open(O+"code/functions.csv","w"));fw.writerow("address end name status called_from calls file text".split());G={}
    for x in dec:G.setdefault(x[0]>>12<<12,[]).append(x)
    ren=lambda c:re.sub(r"\bsub_([0-9a-f]{6})\b",lambda m:nm(int(m[1],16)),c)
    for g,xs in sorted(G.items()):
        fn="program_%06x.c"%g;o=["/* Sensible World of Soccer (Amiga), 68000 code %06x-%06x, C-like output from Zword. For reading; does not compile. */\n"%(g,g+0xfff)]
        for a,st,why,un,code in xs:
            c=sorted(s.calls.get(a,()));e=ends.get(a,a);tx=strs.get(a,[])
            h=["/* %06x-%06x  %s  %s"%(a,e,nm(a),st)," * called from %d place(s): "%len(c)+" ".join("%06x"%q for q in c[:12])+(" ..." if len(c)>12 else "")]+[' * text: "%s"'%t.replace("*/","* /") for t in tx]
            o.append("\n".join(h)+" */\n"+ren(code)+"\n");fw.writerow(["%06X"%a,"%06X"%e,nm(a),st,len(c),len(cs.get(a,())),"c/"+fn," | ".join(tx)])
        open(d+fn,"w").write("\n".join(o))
    for n in("SWOS2","SWOS"):
        q=pickle.load(open(n+".pkl","rb")) if n!="SWOS2" else s;P=q.p
        with open(O+"code/%s_68000.asm"%n.lower(),"w") as f:
            f.write("; Sensible World of Soccer, program file %s, at the address where ssboot puts it. Address, bytes, instruction.\n; Data between the code is shown as bytes and text; words marked * are addresses (from the .REL file).\n"%n);a=B
            while a<q.end:
                if a in q.ins:
                    z,m,o=q.ins[a]
                    if a in q.subs:
                        c=q.calls.get(a,());f.write("\n%s:%s\n"%(nm(a) if n=="SWOS2" else "sub_%06x"%a,"    ; called from %d place(s)"%len(c) if c else ""))
                    elif a in q.refs:f.write("loc_%06x:\n"%a)
                    f.write("%06x  %-20s %-9s %s\n"%(a,P[a-B:a-B+z].hex(),m,o));a+=z
                elif a in q.rel:f.write("%06x  .addr  *%06x\n"%(a,q.L(a)));a+=4
                else:
                    e=a+1
                    while e<q.end and e not in q.own and e not in q.rel and e-a<16:e+=1
                    y=P[a-B:e-B];f.write("%06x  .data  %-34s ; %s\n"%(a,y.hex(),"".join(chr(c) if 32<=c<127 else "." for c in y)));a=e
    b=open("un/ssboot","rb").read();import capstone
    # both programs compared, routine by routine, with addresses blanked
    old=pickle.load(open("SWOS.pkl","rb"))
    def body(q):
        r={};S=sorted(x for x in q.subs if x in q.ins);I=sorted(q.ins)
        for x,y in zip(S,S[1:]+[q.end]):
            i=bisect.bisect_left(I,x);o=[]
            while i<len(I) and I[i]<y:o.append(q.ins[I[i]][1]+" "+re.sub(r"\$[0-9a-f]{4,}","$",q.ins[I[i]][2]));i+=1
            r[x]="\n".join(o)
        return r
    A,C=body(old),body(s);ca=collections.Counter(A.values());ch=[x for x,v in C.items() if not ca[v]]
    cc=collections.Counter(C.values());print("routines",len(C),"not in the 6/11/96 program",len(ch),"only in it",len([1 for v in A.values() if not cc[v]]))
    open(O+"code/differences.txt","w").write("Routines of SWOS2 (used on this disk when the Amiga has a 68020 or better) that have no equal in SWOS, comparing instructions and leaving addresses out.\n%d of %d routines differ:\n\n"%(len(ch),len(C))+"\n".join("%06X  %s"%(x,nm(x)) for x in ch)+"\n")
if part=="data":
    import teams as T
    g=mk("teams")
    tw=csv.writer(open(g+"teams.csv","w"));tw.writerow("file country team tactics division coach kit1_style kit1_shirt kit1_second kit1_shorts kit1_socks kit2_style kit2_shirt kit2_second kit2_shorts kit2_socks line_up_order".split())
    pw=csv.writer(open(g+"players.csv","w"));H="number name nationality position look passing shooting heading tackling ball_control speed finishing marked_skills price_code price".split();pw.writerow(["file","country","team"]+H);np=0
    def row(f,c,t):
        global np
        tw.writerow([f,c,t["name"],t["tactics"],t["division"],t["coach"],*t["kit1"].values(),*t["kit2"].values()," ".join(str(t["players"][i]["number"]) if i<16 else "?" for i in t["order"])])
        for q in t["players"]:pw.writerow([f,c,t["name"]]+[q[h] for h in H]);np+=1
    j={}
    for k,v in T.TEAMS.items():
        for t in v:row("TEAM.%03d"%k,T.NAT.get(k,""),t)
        j["TEAM.%03d"%k]=dict(country=T.NAT.get(k,""),teams=[{a:t[a] for a in("name","tactics","division","coach","kit1","kit2","players")} for t in v])
    print("teams",sum(map(len,T.TEAMS.values())),"players",np)
    json.dump(j,open(g+"teams.json","w"),indent=1,ensure_ascii=False)
    w=csv.writer(open(g+"european_cups.csv","w"));w.writerow(["cup","team","country","coach","tactics"]+["player_%d"%i for i in range(1,17)])
    for k,v in T.CUP.items():
        for t in v:w.writerow([{"EUROCUP":"Champions League","EUROCWC":"Cup-Winners Cup","UEFACUP":"UEFA Cup"}[k],t["name"],T.NAT.get(t["nation"],""),t["coach"],t["tactics"]]+[q["name"] for q in t["players"]])
    b=open("un/data/POOLPLYR.DAT","rb").read();w=csv.writer(open(g+"transfer_pool.csv","w"));w.writerow(["country","club"]+H);n=0
    for i in range(len(b)//58):
        r=b[58*i:58*i+58];q=T.player(r[20:]);
        if q["name"]:w.writerow([T.NAT.get(r[0],r[0]),T.cs(r[3:20])]+[q[h] for h in H]);n+=1
    print("pool",n)
    t=mk("text");seen=set()
    with open(t+"program_text.txt","w") as f:
        k=0
        for m in re.finditer(rb"[ -~\x9c]{3,}(?=[\0\xff])",p):
            a=m.start()+B
            if a in s.own or len(re.findall(rb"[A-Za-z]",m[0]))<2:continue
            f.write("%06X  %s\n"%(a,m[0].decode("latin1").replace("\x9c","£")));k+=1
        print("strings",k)
    w=csv.writer(open(t+"countries.csv","w"));w.writerow(["number","country","file"]);[w.writerow([k,v,"TEAM.%03d"%k if k in T.TEAMS else ""]) for k,v in T.NAT.items()]
    w=csv.writer(open(t+"nationality_codes.csv","w"));w.writerow(["number","code"]);[w.writerow(x) for x in enumerate(T.CODE)]
    w=csv.writer(open(t+"prices.csv","w"));w.writerow(["price_code","pounds"]);[w.writerow([i,T.money(i)]) for i in range(50)]
    # raw files as unpacked from the disk
    g=mk("data/unpacked_files");shutil.copytree("un",g,dirs_exist_ok=True)
    w=csv.writer(open(O+"data_map.csv","w"));w.writerow(["file","bytes_on_disk","bytes_unpacked","what"])
    def what(f):
        n=os.path.basename(f)
        if n.startswith("TEAM."):return "teams of "+T.NAT.get(int(n[5:]),"")+": count, then 684 bytes a team"
        x={"EUROCUP.TMD":"16 Champions League teams","EUROCWC.TMD":"32 Cup-Winners Cup teams","UEFACUP.TMD":"32 UEFA Cup teams","POOLPLYR.DAT":"900 places for players on the transfer market, 58 bytes each","SWOS":"game program of 6/11/96","SWOS2":"game program for 68020 and better","SWOS.REL":"where SWOS holds addresses","SWOS2.REL":"where SWOS2 holds addresses","ssboot":"starter: loads the program, corrects its addresses, patches its disk routines"}
        if n in x:return x[n]
        if n.endswith(".MAP"):return "pitch: 42 x 55 tile map, then 16x16 tiles, 4 bitplanes"
        if n.endswith(".RAW"):return "picture, 4 bitplanes, line by line, no palette inside"
        if n.endswith(".SNG"):return "music and effect data (Richard Joseph player)"
        if ".IN" in n:return "sound samples, 8 bit"
        return ""
    for r,_,fs in sorted(os.walk("un")):
        for f in sorted(fs):
            a=os.path.join(r,f);k=a[3:];d=os.path.join("disk/SWOS2425",k);w.writerow([k,os.path.getsize(d) if os.path.exists(d) else "?",os.path.getsize(a),what(k)])
