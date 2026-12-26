import sys,os,csv,pickle,numpy as np
from z2c import *
P=sys.argv[1];os.makedirs(P+"/code/c",exist_ok=True)
A=np.zeros(0x40000,"u4")
for j in range(4):
    x=np.load("rdp%d.npy"%j);A=np.where(A==0,x,A)
FULL=np.load("covall.npy")
# reader -> what the bytes are
W={"unpack_tiles":"tiles, packed","unpack_map":"map or screen layout, packed","copy_to_screen":"tiles or screen layout","copy_block_to_screen":"screen layout","send_bytes":"tiles","play_channel":"music data","read_next_note":"music data","set_channel_volume":"sound: volume curves","volume_envelope":"sound: volume curves","channel_pitch":"sound: pitch curves","jump_through_table":"list of routine addresses","read_table_word":"list of addresses","read_word":"list of addresses","draw_object":"object frames (sprite lists)","move_mickey_and_draw_all":"object frames (sprite lists)","load_enemy_list":"enemy positions","load_objects":"object positions","load_exits":"exits of the rooms","show_dialogue":"dialogue text","draw_room":"room layout","load_start_point":"start points","load_block_reactions":"what each kind of block does","set_animation":"animation lists","set_animation_a_b":"animation lists","find_slope":"slopes"}
KN=[(0x32bd,0x32bd+67*8,"Mickey's 66 moves: speed, frames, frame list"),(0x50df,0x50df+258,"list of the 129 object routines"),(0x34dd,0x34dd+134,"list of Mickey's move routines"),(0x138,0x138+56,"list of the 28 game states"),(0x16ad,0x16c1,"list of levels"),(0x8679,0x8679+66,"list of the sound commands"),(0xc000,0x10000,"Mickey's pictures (24 bits per row, sent to the screen as needed)"),(0x10000,0x14000,"Mickey's pictures, second half"),(0x18002,0x18400,"copyright text and story text"),(0x1b529,0x1ba97,"credits text"),(0x1ba97,0x1bd00,"dialogue text"),(0x2f625,0x2f79f,"status bar"),(0x2f79f,0x2f83d,"PRACTICE and NORMAL"),(0x2f83d,0x2f900,"GAME OVER, CONTINUE, NEW GAME"),(0x1c000+0x2254,0x1c000+0x2954,"exits of the rooms"),(0x1c000+0x2954-2,0x1c000+0x2a42,"repeating enemies"),(0x1c000+0x2a42,0x1c000+0x2ff0,"enemy positions"),(0x1c000+0x260d,0x1c000+0x2952,"object positions")]
def kn(p):
    for a_,b_,t in KN:
        if a_<=p<b_:return t
code=np.zeros(0x40000,bool)
for p,v in I.items():code[p:p+v[0]]=True
def rd(p):
    x=int(A[p])
    if not x or x>>24==0 and x>=0x40000:return None
    q=x&0xffffff
    return OWN.get(q)
lab=[]
RR=np.frombuffer(open("coi.sms","rb").read(),"u1")
for p in range(0x40000):
    if code[p]:lab.append(("code",));continue
    k=kn(p);r=rd(p)
    if 0x7ff0<=p<0x8000:lab.append(("data","cartridge header (TMR SEGA)"));continue
    if k:lab.append(("data",k));continue
    if r is not None:n=nm(r);lab.append(("data",W.get(n,"read by "+n)));continue
    if FULL[p]&6:lab.append(("data","used, reader not logged"));continue
    lab.append(("ff",) if RR[p]==255 else ("0",) if RR[p]==0 else ("no",))
rows=[];p=0
while p<0x40000:
    q=p
    while q<0x40000 and lab[q]==lab[p] and q>>14==p>>14:q+=1
    rows.append([p,q,lab[p]]);p=q
# small gaps between bytes of the same table belong to it
ch=True
def merge(rows):
    o=[]
    for r in rows:
        if o and o[-1][2]==r[2] and o[-1][0]>>14==r[0]>>14:o[-1][1]=r[1]
        else:o.append(list(r))
    return o
def gap(x):return x[0] in("ff","0","no")
for k in range(3):
    for i in range(1,len(rows)-1):
        a_,b_,c_=rows[i-1],rows[i],rows[i+1]
        if gap(b_[2]) and b_[1]-b_[0]<=(96 if a_[2]==c_[2] else 6) and a_[2][0]=="data" and a_[0]>>14==b_[0]>>14:b_[2]=a_[2]
    rows=merge(rows)
# neighbouring small tables in one line
o=[]
for r in rows:
    if o and r[2][0]=="data" and o[-1][2][0]=="data" and r[1]-r[0]<48 and(o[-1][1]-o[-1][0]<48 or o[-1][2][1].startswith("small tables")) and o[-1][0]>>14==r[0]>>14:
        t=o[-1][2][1];n=t[14:-1].split(", ") if t.startswith("small tables") else [t];u=r[2][1]
        if u not in n and len(n)<4:n.append(u)
        o[-1][2]=("data","small tables (%s)"%", ".join(n));o[-1][1]=r[1]
    else:o.append(list(r))
rows=o
def words(x):return {"code":"code","ff":"empty (FF)","0":"zeros","no":"not used in any test run"}.get(x[0]) or x[1]
o=[]
for a_,b_,x in rows:
    t=words(x)
    if x[0]=="code":t="code: "+", ".join([nm(e) for e in E_ if a_<=e<b_][:4])
    o.append(["%d"%(a_>>14),"0x%05X"%a_,"0x%04X"%lg(a_),b_-a_,t])
csv.writer(open(P+"/data_map.csv","w",newline="")).writerows([["bank","rom_position","cpu_address","bytes","what"]]+o)
S_=collections.Counter()
for a_,b_,x in rows:S_[{"code":"code","data":"data","ff":"empty","0":"zeros","no":"unknown"}[x[0]]]+=b_-a_
print(len(o),dict(S_))
# --- listings
nxt={}
def ins_text(p):
    n,t,k,v=I[p]
    if v is None:return t
    q=tgt(p) if k in("jr","jp","jrc","jpc","call","callc","rst") else None
    if q is not None and q in ent and(k in("call","callc","rst") or OWN.get(p)!=q):
        if k=="rst":return t+"  ; "+nm(q)
        return t.replace("{t}",nm(q))
    if q is not None:return t.replace("{t}","L_%05X"%q)
    if k=="rst":return t
    return t.replace("{t}","$%04x"%v if v>255 or "bc" in t or "de" in t or "hl" in t or "ix" in t or "iy" in t or k in("jp","call") else "$%02x"%v)
LB=set()
for p in I:
    if I[p][2] in("jr","jp","jrc","jpc"):
        q=tgt(p)
        if q is not None:LB.add(q)
VAR_={0xc060:"game_state",0xc06d:"level",0xc090:"room",0xc200:"mickey_move",0xc0c8:"tries",0xc085:"screen_job",0xc062:"pause_pressed",0xc0c5:"practice_mode",0xc0b9:"castle_scene",0xdd04:"sound_to_play",0xc061:"waiting_for_picture",0xc20b:"mickey_y",0xc20d:"mickey_x"}
def listing(full):
    o=["; Castle of Illusion Starring Mickey Mouse, Sega Master System, 256 KB","; position in the file, bytes, instruction",""];p=0
    dl={a_:words(x) for a_,b_,x in rows if x[0]!="code"}
    while p<0x40000:
        if p%0x4000==0:o+=["","; ===== bank %d, seen at $%04x ====="%(p>>14,0 if p<0x4000 else 0x4000 if p<0x8000 else 0x8000)]
        if p in I and not(p==0x5cd2):
            if p in ent:o+=["",nm(p)+":"]
            elif p in LB:o.append("L_%05X:"%p)
            n=I[p][0];t=ins_text(p);v=I[p][3]
            c_=VAR_.get(v) if I[p][2] in("mem","imm",None) else None
            o.append("%05X  %-12s    %s"%(p,RR[p:p+n].tobytes().hex(),t)+("  ; "+c_ if c_ else ""));p+=n
        else:
            q=p
            while q<0x40000 and q not in I and q-p<16 and(q==p or q not in dl) and q>>14==p>>14:q+=1
            if p in dl:o+=["","; --- "+dl[p]]
            if full:o.append("%05X  db "%p+RR[p:q].tobytes().hex(" "))
            p=q
    return o
open(P+"/full_listing.asm","w").write("\n".join(listing(True))+"\n")
open(P+"/code/disassembly.asm","w").write("\n".join(listing(False))+"\n")
import glob
TC=sum(pickle.load(open(f,'rb'))[1] for f in glob.glob('cmpr[0-3].pkl'))
fr,_=pickle.load(open("funcs.pkl","rb"))
csv.writer(open(P+"/code/functions.csv","w",newline="")).writerows([["name","rom_position","bank:address","instructions","bytes","called_from","ran_in_the_original","comparisons_c_against_original","file"]]+[r[:7]+[int(TC[i])]+r[7:] for i,r in enumerate(fr)])
print("functions",len(fr),"named",sum(not r[0].startswith("sub_") for r in fr),"ran",sum(r[6]=="yes" for r in fr))

b=bytearray()
for l in open(P+"/full_listing.asm"):
    m=re.match(r"([0-9A-F]{5})  db ([0-9a-f ]+)$",l) or re.match(r"([0-9A-F]{5})  ([0-9a-f]+) ",l)
    if m:
        assert int(m[1],16)==len(b);b+=bytes.fromhex(m[2])
print("listing gives the cartridge back:",bytes(b)==open("coi.sms","rb").read())
