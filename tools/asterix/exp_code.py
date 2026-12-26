import sys,os,csv,pickle,numpy as np
from z2c import *
P=sys.argv[1];os.makedirs(P+"/code/c",exist_ok=True)
A=np.zeros(0x80000,"u4")
import glob
FULL=np.zeros(0x80000,"u1")
for f in sorted(glob.glob("rdp/[0-9]*.npy")):x=np.load(f);A=np.where(A==0,x,A)
for f in glob.glob("dcov/*.npy")+glob.glob("rdp/c*.npy"):FULL|=np.load(f)
# reader -> what the bytes are
W={"unpack_tiles":"tiles, packed","unpack_map":"room map, packed","copy_to_screen":"tiles or screen layout","copy_block_to_screen":"screen layout","copy_rectangle":"screen layout","copy_rows":"map screen layout","send_many_bytes":"tiles","draw_room_column":"room blocks (4 tiles each)","draw_next_room_column":"room blocks (4 tiles each)","load_figure_tiles":"figure tiles","draw_object":"figure frames (sprite lists)","choose_player_picture":"player frame lists","play_channel":"music data","read_note":"music data","read_next_note":"music data","channel_volume":"sound: volume curves","volume_envelope":"sound: volume curves","channel_pitch":"sound: pitch curves","sound_command":"music data","start_sound_channel":"music data","read_sound_table":"sound tables","read_sound_byte":"sound tables","jump_through_table":"list of routine addresses","jump_to_object_routine":"list of routine addresses","read_table_word":"list of addresses","read_table_two_words":"list of addresses","read_word":"list of addresses","load_exits":"exits of the rooms","load_figures":"figure positions","place_figure":"figure positions","load_pots_and_blocks":"pot and block positions","find_collectable_list":"collectable positions","is_near_the_camera":"collectable positions","make_collectable":"collectable positions","load_room_sprite_tiles":"sprite tiles of each room","load_room_style":"room styles (colours, tiles, blocks)","load_room_map":"list of room maps","load_room_size":"room sizes","set_player_move":"player moves: speed, frames, frame list","choose_start_point":"restart points","find_slope":"slopes","player_on_slope":"slopes","find_exit_at_player":"exit sizes","write_number_digits":"digits"}
KN=[(0x100,0x600,"code: long rows of single byte transfers"),(0x601,0x625,"list of the 18 game states"),(0x2526,0x2538,"music of each world"),(0x27d0,0x288a,"room styles (colours, tiles, blocks)"),(0x2c579,0x2c579+832,"104 restart points"),(0x5d491,0x5fc00,"notices and story text, English and French")]
def kn(p):
    for a_,b_,t in KN:
        if a_<=p<b_:return t
code=np.zeros(0x80000,bool)
for p,v in I.items():code[p:p+v[0]]=True
def rd(p):
    x=int(A[p])
    if not x or x>>24==0 and x>=0x80000:return None
    q=x&0xffffff
    if 0x100<=q<0x600:return -1
    return OWN.get(q)
lab=[]
RR=np.frombuffer(open("ast.sms","rb").read(),"u1")
for p in range(0x80000):
    if code[p]:lab.append(("code",));continue
    k=kn(p);r=rd(p)
    if 0x7ff0<=p<0x8000:lab.append(("data","cartridge header (TMR SEGA)"));continue
    if k:lab.append(("data",k));continue
    if r==-1:lab.append(("data","figure tiles, sent as they are needed"));continue
    if r is not None:n=nm(r);lab.append(("data",W.get(n,"read by "+n)));continue
    if FULL[p]&6:lab.append(("data","used, reader not logged"));continue
    lab.append(("ff",) if RR[p]==255 else ("0",) if RR[p]==0 else ("no",))
rows=[];p=0
while p<0x80000:
    q=p
    while q<0x80000 and lab[q]==lab[p] and q>>14==p>>14:q+=1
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
OVL={p for p in I if any(q in I and q+I[q][0]>p for q in range(p-3,p))}   # instructions that begin inside another one
print('inside others',[hex(p) for p in OVL])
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
VAR_={0xc060:"game_state",0xc061:"waiting_for_picture",0xc090:"world",0xc091:"round",0xc092:"room",0xc200:"player_move",0xc08c:"keys",0xc08f:"lives",0xc09a:"energy",0xc09b:"most_energy",0xc09e:"items",0xc08b:"potions",0xc087:"asterix_or_obelix",0xc0a3:"time",0xc0b6:"two_players",0xc0b8:"language",0xdc04:"sound_to_play",0xc20b:"player_y",0xc20d:"player_x",0xc071:"camera"}
def listing(full):
    o=["; Asterix, Sega Master System (Europe, revision A), 512 KB","; position in the file, bytes, instruction",""];p=0
    dl={a_:words(x) for a_,b_,x in rows if x[0]!="code"}
    while p<0x80000:
        if p%0x4000==0:o+=["","; ===== bank %d, seen at $%04x ====="%(p>>14,0 if p<0x4000 else 0x4000 if p<0x8000 else 0x8000)]
        if p in I and p not in OVL:
            if p in ent:o+=["",nm(p)+":"]
            elif p in LB:o.append("L_%05X:"%p)
            n=I[p][0];t=ins_text(p);v=I[p][3]
            c_=VAR_.get(v) if I[p][2] in("mem","imm",None) else None
            o.append("%05X  %-12s    %s"%(p,RR[p:p+n].tobytes().hex(),t)+("  ; "+c_ if c_ else ""));p+=n
        else:
            q=p
            while q<0x80000 and q not in I and q-p<16 and(q==p or q not in dl) and q>>14==p>>14:q+=1
            if p in dl:o+=["","; --- "+dl[p]]
            if full:o.append("%05X  db "%p+RR[p:q].tobytes().hex(" "))
            p=q
    return o
open(P+"/full_listing.asm","w").write("\n".join(listing(True))+"\n")
open(P+"/code/disassembly.asm","w").write("\n".join(listing(False))+"\n")
TC=sum(pickle.load(open(f,'rb'))[1] for f in glob.glob('cres/cmpr*.pkl'))
fr,_=pickle.load(open("funcs.pkl","rb"))
csv.writer(open(P+"/code/functions.csv","w",newline="")).writerows([["name","rom_position","bank:address","instructions","bytes","called_from","ran_in_the_original","comparisons_c_against_original","file"]]+[r[:7]+[int(TC[i])]+r[7:] for i,r in enumerate(fr)])
print("functions",len(fr),"named",sum(not r[0].startswith("sub_") for r in fr),"ran",sum(r[6]=="yes" for r in fr))

b=bytearray()
for l in open(P+"/full_listing.asm"):
    m=re.match(r"([0-9A-F]{5})  db ([0-9a-f ]+)$",l) or re.match(r"([0-9A-F]{5})  ([0-9a-f]+) ",l)
    if m:
        assert int(m[1],16)==len(b);b+=bytes.fromhex(m[2])
print("listing gives the cartridge back:",bytes(b)==open("ast.sms","rb").read())
