from ex1 import *
import io,base64
def uri(im):b=io.BytesIO();im.save(b,"PNG",optimize=True);return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
LAB={"standing":("Standing",0),"running":("Running",0),"sliding_tackle":("Sliding tackle",0),"header_standing_jump":("Standing header, jump",0),"header_standing_contact":("Standing header, ball met",0),"header_standing_contact_2":("Standing header, turning",0),"header_running_contact":("Diving header, ball met",0),"header_diving":("Diving header",0),"throw_in_ready":("Throw-in, waiting",0),"throw_in_short":("Throw-in, short",0),"throw_in_long":("Throw-in, long",0),
"keeper_catch":("Catching",1),"keeper_dive_high_1":("High dive, facing up or down",1),"keeper_dive_high_2":("High dive 2",1),"keeper_dive_low_1":("Low dive",1),"keeper_dive_low_2":("Low dive 2",1),"keeper_dive_1_spare":("Dive (not used)",1),"keeper_dive_2_spare":("Dive 2 (not used)",1),"keeper_catch_spare":("Catching (not used)",1),"keeper_jump_and_land":("Jump and land (not used)",1),
"goal_celebration":("Goal celebration",2),"conceded_a_goal":("Conceded a goal",2),"knocked_down":("Knocked down",2),"injured":("Injured",2),"shown_card_1":("Shown a card 1",2),"shown_card_2":("Shown a card 2",2),"shown_card_3":("Shown a card 3",2),
"referee_running":("Running",3),"referee_standing":("Standing",3),"referee_yellow_card":("Yellow card",3),"referee_red_card":("Red card",3),"referee_second_yellow":("Second yellow, then red",3)}
def loopstart(t,i):
    """index of the picture an animation goes back to when it ends with a short jump back"""
    a=s.L(t+2+4*i);k=0;n=0;pos=[]
    while 1:
        v=s.SW(a+2*k)
        if v>=0:pos.append(k)
        elif v<=-100:break
        k+=1
    if v in(-999,-101):return 0
    return next(j for j,q in enumerate(pos) if q>=k-(-100-v))
an=[]
for t in NAMES:
    if NAMES[t]=="sliding_tackle_spare":continue
    for who,L in lists(t):
        n,g=LAB[NAMES[t]]
        if who=="keeper" and g==0:g=1
        off=16 if who=="keeper" and t!=0x11c480 else 0
        dirs=[[list(x) for x in e[0]] if e and e[0] else [] for e in L];e=[x[1] for x in L if x and x[0]][0]
        an.append(dict(n=n,g=g,l=int(e!="hold"),b=[loopstart(t,off+i) if d else 0 for i,d in enumerate(dirs)],h=int(e=="hold"),d=dirs))
an.sort(key=lambda a:(a["g"],list(LAB.values()).index((a["n"],a["g"])) if (a["n"],a["g"]) in LAB.values() else -1))
fr=[]
for n,q in sorted(SP.items()):
    if n>=113 and q["file"] and not(328<=n<833) and not 891<=n<1065 and not 1095<=n<=1158:
        if 227<=n<=327:
            for j,k in enumerate((0,1,3)):fr.append((n+10000*j,raw(n) if 0 else sheet(FILE[k])[q["y"]:q["y"]+q["h"],(q["x"]&~15):(q["x"]&~15)+q["w"]],q))
        else:fr.append((n,raw(n),q))
Wd=512;X=Y=H=0;pl=[]
for n,a,q in sorted(fr,key=lambda f:(-f[1].shape[0],f[0])):
    h,w=a.shape
    if X+w>Wd:X=0;Y+=H;H=0
    pl.append([n,X,Y,w,h,q["ox"],q["oy"],a]);X+=w;H=max(H,h)
at=np.zeros((Y+H,Wd),np.uint8)
for q in pl:at[q[2]:q[2]+q[4],q[1]:q[1]+q[3]]=q[7]*16
pc=[uri(img(pitch(n)[0],grass(0)).quantize(32)) for n in(1,)]
FL=[teams.NAT.get(k,"") for k in teams.TEAMS]
j=[]
for k,T in teams.TEAMS.items():
    j.append([teams.NAT[k].title().replace("U.S.A.","U.S.A."),[[t["name"],t["k1"],t["k2"],[[q["number"],q["name"],q["position"],teams.HAIR.index(q["look"])] for q in t["players"]]] for t in T]])
D=dict(atlas=uri(Image.fromarray(at)),pitch=pc[0],pal=[list(c) for c in MATCH],grass=[[list(grass(i)[k]) for k in(0,7,9)] for i in range(7)],kc=KC,faces=[[f.get(i,-1) for i in range(16)] for f in FACES],fr=[q[:7] for q in sorted(pl,key=lambda q:q[0])],c=j,an=an)
h=open("viewer.tpl.html").read().replace("__D__",json.dumps(D,separators=(",",":"),ensure_ascii=False))
open("O/swos-2425-animation-viewer.html","w").write(h);print(at.shape,len(an),len(h),[ (a["n"],a["b"]) for a in an if any(a["b"])],len(pc[0]))
