import sys,os,numpy,inspect,PIL.Image;os.chdir("../nestool");sys.path[1:1]=["../nestool"]
import nesexport as x,nesl,collections,re,csv,os
from nesl import *
I=x.I;d=x.d;C=S+"export/star-wars-nes-code/";own={}
lab={}
def mark(b,a,n,t):
    a&=0x1fff
    for i in range(n):own.setdefault((b,a+i),t)
    lab.setdefault((b,a),t)
for (b,a),i in I.items():
    if b<16:mark(b,a,i[3],"code")
T4=[(0xd9a5,2,"level: block table pointers"),(0xd9f5,1,"level: bank of tiles"),(0xda1d,1,"level: bank of map"),(0xda45,1,"level: bank of objects"),(0xdabd,1,"level: background tile bank"),(0xda6d,1,"level: bank of collision"),(0xda95,1,"level: bank of attributes"),(0xde05,1,"level: wraps sideways"),(0xde2d,1,"level: wraps up and down"),(0xde55,1,"level: hero start state"),(0xde7d,1,"level: hero mode"),(0xdea5,1,"level: extra object type"),(0xdecd,1,"level: extra object value"),(0xdf25,2,"level: start x"),(0xdf75,2,"level: start y"),(0xdae5,2,"level: palette pointers"),(0xdb35,2,"level: size pointers"),(0xdb85,2,"level: map pointers"),(0xdbd5,2,"level: map sizes"),(0xdc25,2,"level: object list pointers"),(0xdc75,2,"level: object list sizes"),(0xdcc5,2,"level: collision pointers"),(0xdd15,2,"level: collision sizes"),(0xdd65,2,"level: attribute pointers"),(0xddb5,2,"level: attribute sizes"),(0xdef5,1,"level: music")]
for a,k,t in T4:mark(13,a,40*k,t)
for l in range(1,40):
    if l in(7,20):continue
    L=level(l);n=len(L["attr"]);bk=L["bank"]
    mark(bk,lw(0xd9a5,l),16*n,"level %d blocks"%l);mark(bk,lw(0xdae5,l),16,"level %d palette"%l);mark(bk,lw(0xdb35,l),4,"level %d size"%l)
    mark(lv(0xda1d,l),lw(0xdb85,l),L["packed"][0],"level %d map (packed)"%l);mark(lv(0xda45,l),lw(0xdc25,l),L["packed"][1],"level %d objects (packed)"%l)
    mark(bcol(l),lw(0xdcc5,l),unpack(bcol(l),lw(0xdcc5,l),n)[1],"level %d collision (packed)"%l);mark(lv(0xda95,l),lw(0xdd65,l),unpack(lv(0xda95,l),lw(0xdd65,l),n)[1],"level %d attributes (packed)"%l)
g=lambda a,i:pr(0,a+i,1)[0]
mark(0,0xb69a,54,"full-screen picture tables")
for i in range(9):
    b,src,sz=g(0xb69a,i),g(0xb6ac,i)|g(0xb6b5,i)<<8,g(0xb6be,i)|g(0xb6c7,i)<<8;mark(b,src,unpack(b,src,sz)[1],"picture screen_%d (packed)"%i)
mark(7,0xd39e,unpack(7,0xd39e,0x400)[1],"picture status_screen (packed)");mark(2,0xb0b6,unpack(2,0xb0b6,0x15a4)[1],"RAM program (packed; see c/ram_program.c)")
mark(0,0xa07b,42,"cutscene command lengths and handlers");mark(0,0xa9eb,60,"cutscene script table")
z=open(S+"pkg/star-wars-nes/text/cutscene_scripts.txt").read();LEN=pr(0,0xa07b,14);OPS="newline palette cursor timer wait tile_bank show_picture hide show clear print end call return".split()
for m in re.finditer(r"(?m)^([0-9A-F]{4}) (\w+)(.*)$",z):
    if m[2] in OPS:mark(0,int(m[1],16),LEN[OPS.index(m[2])] or 1,"cutscene script")
    t=re.search(r"text=([0-9A-F]{4})",m[3])
    if t:
        a=int(t[1],16);n=0
        while not g(a,n)&128:n+=1
        mark(0,a,n+1,"cutscene text")
    t=re.search(r"bank=(\d+) .*data=([0-9A-F]{4}) size=(\d+) palette=([0-9A-F]{4})",m[3])
    if t:b=int(t[1]);a=int(t[2],16);mark(b,a,unpack(b,a,int(t[3]))[1],"cutscene picture (packed)");mark(0,int(t[4],16),16,"cutscene palette")
mark(0,0xbcbf,0xc8,"picture palettes")
mark(10,0xa761,128,"sprite frame table pointers");mark(10,0xa7e1,128,"sprite animation pointers")
for r in csv.DictReader(open(S+"pkg/star-wars-nes/graphics/sprites/frames.csv")):
    a=int(r["address"],16)
    if r["tiles_wide"]:mark(int(r["bank"]),a,5+2*int(r["tiles_wide"])*int(r["tiles_high_8x16"]),"sprite type %s frame %s"%(r["type"],r["frame"]))
for t in range(1,64):
    a,c=w16(10,0xa761+2*t),w16(10,0xa7e1+2*t)
    if a!=0xffff:mark(10 if a<0xc000 else 5,a,c-a,"sprite type %d frame pointers"%t)
for r in csv.DictReader(open(S+"pkg/star-wars-nes/graphics/sprites/animations.csv")):
    a=int(r["address"],16);t,s=int(r["type"]),int(r["state"]);c=w16(10,0xa7e1+2*t);mark(10 if c<0xc000 else 5,c+2*s,2,"sprite type %d animation pointers"%t);mark(10 if a<0xc000 else 5,a,len(r["frames"].split()),"sprite type %d animation %d"%(t,s))
mark(15,0xfdba,256,"sprite palettes")
mark(7,0xd5ab,74,"music: pattern tables");mark(7,0xd5f5,74,"music: pattern data");mark(7,0xd63f,64*8-0x40,"music: instruments");mark(7,0xd91d,0x123+0x10,"music: channel tables, note lengths, pitches")
mark(11,0xa000,0x31,"music: tempo of each track");mark(11,0xa031,0x632,"music: play orders");mark(11,0xa663,0x240,"music: pattern offsets");mark(11,0xa8a3,0x2000-0x8a3,"music: patterns")
mark(1,0xbe68,256,"object behaviour script pointers (low, high)");mark(1,0xa000,0x1e68,"object behaviour scripts")
mark(13,0xc000,0x15e4,"object hit boxes (x, y, width, height) and pointers");mark(12,0xc000,0x1932,"space flight: tables, ships and waves used by bank 2");mark(12,0xd96a,0x2000-0x196a,"space flight: tables, ships and waves used by bank 2")
mark(14,0x9975,0x6e,"level: object types by slot");mark(14,0x99e3,0x4e,"level: object behaviours by slot");mark(14,0x9a31,64,"object health");mark(14,0x9a71,64,"object priority");mark(14,0x9ab1,0xfd,"object remains: type, state, speed")

for k,t in d["tabs"].items():
    for e in t:
        pass
mark(15,0xfff9,7,"vectors")
B=lambda b,a:a|{14:0x8000,15:0xe000}.get(b,0xc000 if b in(4,5,6,7,8,9,12,13) else 0xa000)
hi={}
for (b,a) in I:hi.setdefault((b,a&0x1fff),a)
names={(f[0],f[1]&0x1fff):f for f in d["fn"] if f[0]<16}
out=open(S+"pkg/star-wars-nes/full_listing.asm","w");rows=[]
out.write("; Star Wars (NES, USA): every byte of the program ROM. Code is shown as instructions, data as .byte.\n; Data without a name was not identified.\n")
tot=collections.Counter()
import collections
for b in range(16):
    out.write("\n\n; ======== bank %d ========\n"%b);a=0
    code=[k for (q,k) in hi if q==b]
    base=collections.Counter(hi[(b,k)]&0xe000 for k in code).most_common(1);base=base[0][0] if base else B(b,0)&0xe000
    if b==11:base=0xa000
    while a<0x2000:
        if (b,a) in hi:
            i=I[(b,hi[(b,a)])];A=hi[(b,a)]
            if (b,a) in names:out.write("\n%s:\n"%x.name(*names[(b,a)]))
            v=i[2];s="$%04X"%v if i[1]=="rel" else x.F[i[1]]%v if i[3]>1 else ""
            out.write("%04X  %-9s %s %s\n"%(A,i[4].hex(" ").upper(),i[0],s));a+=i[3];tot["code"]+=i[3];continue
        t=own.get((b,a));e=a
        while e<0x2000 and (b,e) not in hi and own.get((b,e))==t and (e==a or (b,e) not in lab):e+=1
        q=P[b*8192+a:b*8192+e]
        if t is None and len(set(q))==1 and len(q)>8:t="unused (all $%02X)"%q[0]
        out.write("\n; %s\n"%(t or "data, not identified"))
        if t and t.startswith("unused"):out.write("%04X  .fill %d, $%02X\n"%(base+a,len(q),q[0]))
        else:
            for k in range(0,len(q),16):
                l=q[k:k+16];out.write("%04X  .byte %-64s ; %s\n"%(base+a+k,",".join("$%02X"%c for c in l),"".join(chr(c) if 32<=c<127 else "." for c in l)))
        rows.append((b,"%04X"%(base+a),e-a,t or "not identified"));tot["unknown" if t is None else "unused" if t.startswith("unused") else "named data"]+=e-a;a=e
csv.writer(open(S+"pkg/star-wars-nes/data_map.csv","w",newline="")).writerows([("bank","cpu_address","bytes","what")]+rows)
print(tot,sum(tot.values()),[sorted([r for r in rows if r[3]=="not identified"],key=lambda r:-r[2])[:25]])
