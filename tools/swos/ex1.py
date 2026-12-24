# graphics export
from sh import *
import os,csv,json,teams
O="O/pkg/"
def mk(x):os.makedirs(O+x,exist_ok=True);return O+x.rstrip("/")+"/"
def pal24(a):b=s.p[a-B:a-B+48];return [tuple(b[3*i:3*i+3]) for i in range(16)]
P24=dict(sensible_logo=pal24(0x1016d2),title=pal24(0x101702),credits=pal24(0x101732))
MENU,MATCH=pal(PAL["menu"]),pal(PAL["match"])
def rgba(a,P):
    p=np.array(P,np.uint8);o=np.zeros(a.shape+(4,),np.uint8);o[...,:3]=p[a];o[...,3]=(a>0)*255;return Image.fromarray(o)
NAMES={0x11c298:"standing",0x11c216:"running",0x11bf8c:"header_standing_jump",0x11c00e:"header_standing_contact",0x11c090:"header_standing_contact_2",0x11c194:"header_running_contact",0x11c112:"header_diving",0x11c31a:"sliding_tackle",0x11c39c:"sliding_tackle_spare",0x11c3ee:"knocked_down",0x11cbde:"injured",0x11c4c2:"throw_in_ready",0x11c544:"throw_in_short",0x11c5c6:"throw_in_long",0x11cce2:"goal_celebration",0x11cc60:"conceded_a_goal",0x11ca58:"shown_card_1",0x11cada:"shown_card_2",0x11cb5c:"shown_card_3",0x11c480:"keeper_jump_and_land",0x11c648:"keeper_dive_1_spare",0x11c6ca:"keeper_dive_high_1",0x11c74c:"keeper_dive_2_spare",0x11c7ce:"keeper_dive_high_2",0x11c850:"keeper_dive_low_1",0x11c8d2:"keeper_dive_low_2",0x11c954:"keeper_catch_spare",0x11c9d6:"keeper_catch",0x11cd64:"referee_running",0x11cd86:"referee_standing",0x11cdb8:"referee_yellow_card",0x11cdda:"referee_red_card",0x11cdfc:"referee_second_yellow"}
DIR="up up_right right down_right down down_left left up_left".split()
def lists(t):
    """[(who, first index)] of the 8-direction groups that have something in them, first team only"""
    L=anim(t);r=[]
    if t>=0x11cd64:r=[("referee",L[:8])]
    else:
        if t!=0x11c480 and any(L[:8]):r.append(("player",L[:8]))
        if t==0x11c480:r.append(("keeper",L[:8]))
        elif len(L)>16 and any(L[16:24]):r.append(("keeper",L[16:24]))
    return r
def expand(e):
    """tick list for one pass and where it goes afterwards"""
    q,end=e;return q
AR=(1,4,1,1,4);BLUE=(0,5,5,1,5);STR=(2,1,2,2,1);HOOP=(3,8,1,1,8)
def gif(fn,q,P,kit,face,k=4,W=40,H=40,ax=18,ay=30):
    f=[];d=[]
    for n,t in q:
        a=cell(n,kit,face,W,H,ax,ay);im=img(a,P).convert("RGB").resize((W*k,H*k),0)
        if f and list(f[-1].getdata())==list(im.getdata()):d[-1]+=t*20;continue
        f.append(im);d.append(t*20)
    d=[min(x,1200) for x in d];f[0].save(fn,save_all=True,append_images=f[1:],duration=d,loop=0,disposal=1)
if __name__=="__main__":
    import sys;part=sys.argv[1]
    if part=="pics":
        g=mk("graphics/pictures")
        for f in sorted(os.listdir("un/grafs")):
            if not f.endswith("RAW"):continue
            b=open("un/grafs/"+f,"rb").read();w,h=(320,256) if len(b)==40960 else (352,272);a=planes(b,w,h);n=f[:-4].lower()
            P=MATCH if n.startswith("cjc") else MENU
            if n in("loader00","loader01"):P=P24["sensible_logo"]
            elif n=="loader1":P=P24["title"]
            elif n.startswith("loader"):P=P24["credits"]
            i=img(a,P);i.save(g+n+".png")
        json.dump({k:["#%02x%02x%02x"%c for c in v] for k,v in dict(match=MATCH,menu=MENU,**P24).items()},open(O+"graphics/palettes.json","w"),indent=1)
        g=mk("pitches");cond="frozen muddy wet soft normal dry hard".split();t=mk("pitches/tiles")
        for n in range(1,7):
            o,tl,m,_=pitch(n);img(o,grass(0)).save(g+"pitch_%d.png"%n)
            sh=np.zeros(((len(tl)+15)//16*16,256),np.uint8)
            for i,x in enumerate(tl):sh[i//16*16:i//16*16+16,i%16*16:i%16*16+16]=x
            img(sh,grass(0)).save(t+"pitch_%d_tiles.png"%n)
            csv.writer(open(t+"pitch_%d_map.csv"%n,"w")).writerows([[v//128 for v in m[r*42:r*42+42]] for r in range(55)])
        g=mk("pitches/all_conditions")
        for cn,c in zip(cond,(5,6,2,3,0,1,4)):
            for n in range(1,7):img(pitch(n)[0],grass(c)).save(g+"pitch_%d_%s.png"%(n,cn))
        # all sprites, one file each
        g=mk("graphics/sprites");w=csv.writer(open(O+"graphics/sprites.csv","w"));w.writerow("sprite file x y width height anchor_x anchor_y transparent".split())
        fold=lambda q:"font" if q["n"]<113 else "scoreboard_and_adverts" if q["n"]<227 else "players_team_1" if q["n"]<530 else "players_team_2" if q["n"]<833 else "goalkeepers" if q["n"]<1065 else "ball_goal_flags" if q["n"]<1095 else "spinning_letters" if q["n"]<1159 else "referee_bench"
        for q in T1+T2:
            w.writerow([q["n"],{"@101b24":"shirt sheet of team 1","@101b28":"shirt sheet of team 2",None:"(drawn while playing)"}.get(q["file"],q["file"]),q["x"],q["y"],q["w"],q["h"],q["ox"],q["oy"],"no" if q["m"]==0xfffe else "yes"])
            if q["file"] is None:continue
            rgba(raw(q["n"]),MENU if q["file"].endswith(("soccer_s.raw","charset.raw")) else MATCH).save(mk("graphics/sprites/"+fold(q))+"%04d.png"%q["n"])
    if part=="anim":
        g=mk("players/animations");G5=grass(0)
        w=csv.writer(open(O+"players/animations.csv","w"));w.writerow("animation who direction address frames_sprite:fiftieths afterwards".split())
        for t in sorted(NAMES):
            for who,L in lists(t):
                for d,e in enumerate(L):
                    if not e or not e[0]:continue
                    w.writerow([NAMES[t],who,DIR[d],"%06X"%t," ".join("%d:%d"%x for x in e[0]),{"loop":"starts again","hold":"stays on the last frame","back4":"repeats"}.get(e[1],e[1])])
                    gif(mk("players/animations/%s_%s"%(who,NAMES[t]) if who!="referee" else "players/animations/"+NAMES[t])+"%d_%s.gif"%(d,DIR[d]),e[0],G5,AR if who!="referee" else None,0)
    if part in("sheet0","sheet1","sheet2"):
        # every frame of a player for each shirt style and look, labelled; first team's frames 227-327 and keeper 833-890
        g=mk("players/frame_sheets");k=int(part[-1]);face="light_dark_hair light_fair_hair dark".split()[k]
        for nm,kit in(("plain",BLUE),("sleeves",AR),("stripes",STR),("hoops",HOOP)):
            N=[q["n"] for q in T2 if 227<=q["n"]<=327]+[q["n"] for q in T2 if 833<=q["n"]<=890];C=16
            im=Image.new("RGB",(C*62,(len(N)+C-1)//C*76),tuple(MATCH[0]));dr=ImageDraw.Draw(im)
            for i,n in enumerate(N):
                im.paste(img(cell(n,kit,k,30,32,13,24),MATCH).convert("RGB").resize((60,64),0),(i%C*62,i//C*76));dr.text((i%C*62+2,i//C*76+64),str(n),fill="white")
            im.save(g+"player_%s_%s.png"%(nm,face))
    if part=="kits":
        # each club's two kits: running down, sideways, up and keeper, from the team files
        lab=[];
        for f,T in teams.TEAMS.items():
            C=4;im=Image.new("RGB",(C*230,(len(T)+C-1)//C*62),tuple(MATCH[0]));dr=ImageDraw.Draw(im)
            for i,t in enumerate(T):
                x,y=i%C*230,i//C*62;dr.text((x+6,y+48),t["name"],fill="white")
                for j,k in enumerate((t["k1"],t["k2"])):
                    for u,n in enumerate((230,233,227)):
                        im.paste(img(cell(n,tuple(k),0,18,24,8,18),MATCH).convert("RGB").resize((36,48),0),(x+4+j*112+u*36,y))
            nm=teams.NAT.get(f,"").lower().replace(" ","_").replace(".","")
            im.save(mk("teams/kits")+"%03d_%s.png"%(f,nm))
