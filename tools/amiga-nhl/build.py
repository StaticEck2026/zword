import sys,os,struct,re,subprocess
H=os.path.dirname(os.path.abspath(__file__))+"/";OUT=os.environ.get("NHLOUT",H+"../out/");os.makedirs(OUT+"game",exist_ok=True);os.makedirs(H+"../out",exist_ok=True);sys.path.insert(0,H)
DEF=[x for a in sys.argv[1:] for x in a.split()]
import reloc
from reloc import rom,ins,pw,pl,LOWD
orig=bytes(rom);reloc.relocate()
low=bytes(rom[0x37e:0x76b2]);rom[0x1ad90:0x4b5c0]=bytes(0x4b5c0-0x1ad90);rom[0x1b37e:0x1b37e+len(low)]=low
pcache=H+"../out/assets.bin"
if not os.path.exists(pcache) or os.path.getmtime(pcache)<os.path.getmtime(H+"assets.py"):
    import pickle,assets
    d,_=assets.build();pickle.dump(d,open(pcache,"wb"))
import pickle;D=pickle.load(open(pcache,"rb"))
rom[0x5de84:0x5de84+len(D["sk"])]=D["sk"]
open(OUT+"tabs.bin","wb").write(D["bands"]+D["logos"]+D["boxes"])
open(OUT+"tabs.S","w").write(f'\t.section .rodata\n\t.balign 4\n\t.globl band_tab,logo_tab,box_tab\nband_tab: .incbin "{OUT}tabs.bin",0,{len(D["bands"])}\nlogo_tab: .incbin "{OUT}tabs.bin",{len(D["bands"])},{len(D["logos"])}\nbox_tab: .incbin "{OUT}tabs.bin",{len(D["bands"])+len(D["logos"])}\n')
def sound_parts():
    q=[open(H+"../out/"+f,"rb").read() for f in("snd_h.bin","snd_d.bin","snd_i.bin")];q=[x+bytes(-len(x)%4) for x in q];return b"".join(q),[len(x) for x in q]
P="m68k-linux-gnu-";fl=["-m68020","-O2","-ffreestanding","-fno-pic","-fno-builtin","-fomit-frame-pointer","-fno-tree-loop-distribute-patterns","-nostdlib","-w","-fno-strict-aliasing"]+DEF
run=subprocess.check_call
if not os.path.exists(H+"../out/snd_h.bin") or os.path.getmtime(H+"../out/snd_h.bin")<os.path.getmtime(H+"mksnd.py"):
    import mksnd;mksnd.make(H+"../out")
SB,SN=sound_parts();fl+=["-DSNDH=SNDBASE","-DSNDD=(SNDBASE+%d)"%SN[0],"-DSNDI=(SNDBASE+%d)"%(SN[0]+SN[1]),"-DSNDLEN=%d"%len(SB)]
for f in("host.c","low.S"):run([P+"gcc",*fl,"-c",H+f,"-o",OUT+f+".o"])
q=subprocess.check_output([P+"gcc",*fl,"-S",H+"host.c","-o","-"],text=True);q=re.findall(r"\t(?:mul|div)[us]\.l .*,%d\d:%d\d.*",q);assert DEF or not q,("not on a 68060",q)
run([P+"gcc",*fl,"-c",OUT+"tabs.S","-o",OUT+"tabs.o"])
open(OUT+"h.ld","w").write("rom0 = 0; tiles0 = 0x155000; lmap0 = 0x165000; SECTIONS{.low2 0x1ad90 : {*(.low2)} .low 0x226c0 : {*(.low)} . = 0x2e000; .all : {*low.S.o(.text) *(.text*) *(.rodata*) *(.data*)} . = 0x1ec000; .bss (NOLOAD) : {bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); bss_end = .;} /DISCARD/ : {*(.comment) *(.note*) *(.eh_frame*)}}")
run([P+"ld","--build-id=none","--emit-relocs","-T",OUT+"h.ld",OUT+"low.S.o",OUT+"host.c.o",OUT+"tabs.o","-o",OUT+"host.elf"])
run([P+"objcopy","-O","binary","-j",".all","--set-section-flags",".all=alloc,load,contents",OUT+"host.elf",OUT+"host.bin"])
run([P+"objcopy","-O","binary","-j",".low","--set-section-flags",".low=alloc,load,contents",OUT+"host.elf",OUT+"low.bin"])
if os.environ.get("NHLG"):                              # the same code with line numbers, only for reading profiles
    for f in("host.c","low.S"):run([P+"gcc",*fl,"-g","-c",H+f,"-o",OUT+f+".g.o"])
    open(OUT+"hg.ld","w").write(open(OUT+"h.ld").read().replace("low.S.o","low.S.g.o"));run([P+"ld","--build-id=none","-T",OUT+"hg.ld",OUT+"low.S.g.o",OUT+"host.c.g.o",OUT+"tabs.o","-o",OUT+"hostg.elf"])
blob=open(OUT+"host.bin","rb").read();print("host",len(blob),"of",0x4b5c0-0x2e000);assert len(blob)<=0x4b5c0-0x2e000
rom[0x2e000:0x2e000+len(blob)]=blob
run([P+"objcopy","-O","binary","-j",".low2","--set-section-flags",".low2=alloc,load,contents",OUT+"host.elf",OUT+"low2.bin"])
lb=open(OUT+"low2.bin","rb").read() if os.path.exists(OUT+"low2.bin") else b"";assert len(lb)<=0x1b37e-0x1ad90 and not any(rom[0x1ad90:0x1b37e]);rom[0x1ad90:0x1ad90+len(lb)]=lb
lb=open(OUT+"low.bin","rb").read();print("between the tables and the variables",len(lb),"of",0x23000-0x226c0);assert len(lb)<=0x23000-0x226c0 and not any(rom[0x226c0:0x23000]);rom[0x226c0:0x226c0+len(lb)]=lb
sym={q[2]:int(q[0],16) for q in(l.split() for l in subprocess.check_output([P+"nm",OUT+"host.elf"],text=True).splitlines()) if len(q)==3}
print('variables end %x'%sym['bss_end']);assert sym['bss_end']<=0x200000
# ---- the places where the game would touch its old hardware
HREF=[];HOOKED=set()
def pls(a,v):pl(a,v);HREF.append(a)
def J(a,s):HOOKED.add(a);pw(a,0x4ef9);pls(a+2,sym[s])
def chk(a,h):assert orig[a:a+len(h)//2].hex()==h,(hex(a),orig[a:a+12].hex())
for a,s in{0x113e4:"h_dma",0x1140e:"h_dma",0x10ee0:"h_remap",0x114b8:"h_vcopy",0x11544:"h_fill",0x115aa:"h_clear",0x1197e:"h_rect",0x119b8:"h_box",0x11952:"h_setpos",0x11680:"h_setadr",
 0x10fb6:"h_fade",0x11044:"h_palnow",0x15ea4:"h_scroll",0x1a264:"h_sndstop",0x1a294:"h_sndplay",0x1a304:"h_tunestop",0x1a50a:"h_sndtick",0x169ac:"h_crowd",0x169d0:"h_quiet",0x1a1e4:"h_sramw",0x1a244:"h_sramr",**({} if any(x=="-DOLDLOGIC" for x in DEF) else {0x138ac:"h_move",0xaa72:"h_players",0xab86:"h_play86",0xae7c:"h_play7c",0xa918:"h_record",0x10bc2:"h_skate",0x10750:"h_turn"})}.items():J(a,s)
for a in(0x11582,0x1acc2,0x1a4ee,0xf6d5e,0xffac0):HOOKED.add(a);pw(a,0x4e75)
chk(0x15ec0,"48e7fffe");pw(0x15ec0,0x4ef8);pw(0x15ec2,0x100);J(0x100,"h_frame");pw(0x15e6e,0x4ef8);pw(0x15e70,0x108);J(0x108,"h_flip");J(0x110,"h_stack")
for a in(0x76bc,0x17302,0x787a):chk(a,"3e7cfffe");pw(a,0x4eb8);pw(a+2,0x110)
chk(0x76d0,"303900c00004");pw(0x76d0,0x7000);pw(0x76d2,0x4e71);pw(0x76d4,0x4e71)
chk(0x11ad6,"3080");pw(0x11ad6,0x4e41);chk(0x11c54,"3080");pw(0x11c54,0x4e41);chk(0x11efc,"3083");pw(0x11efc,0x4e42);chk(0x8098,"3099");pw(0x8098,0x4e43)
chk(0x116ac,"3c01");pw(0x116ac,0x4eb9);pls(0x116ae,sym["h_drawmap"]);pw(0x116b2,0x6000);pw(0x116b4,0x11710-0x116b4)
# ---- what is left of the console: nothing on the Amiga ever gets here
def blank(a,b):rom[a:b]=bytes(b-a)
blank(0x116,0x120);blank(0x12a,0x30a)                  # cartridge header and the console's start-up check (the table of teams follows)
for a,t in((0x5790,b"Licensed by"),(0x579e,b"Sega Enterprises Ltd.")):assert orig[a:a+len(t)]==t;rom[a:a+len(t)]=rom[a+LOWD:a+LOWD+len(t)]=b" "*len(t)      # (also where the table was before it was moved)
for a in(0xb2a2,0xb82e,0xff9a8):chk(a,"08380006c2f66600");pw(a,0x6008)              # a developer's switch that nothing sets
chk(0xb89e,"08380006c2f66700");pw(0xb89e,0x600a)
DEAD=0
if not any(x=="-DOLDLOGIC" for x in DEF):
    for a,b in((0x113e4,0x11594),(0x115aa,0x1169a),(0x11952,0x11a36),(0x1a294,0x1a4de),(0x1a4ee,0x1a5be),(0x1a5c0,0x1a61a),(0x1acc2,0x1ad90)):     # drivers of the old picture and sound chips
        body=[x for x in ins if a<=x<b];keep={x+i for x in HOOKED for i in range(6)}
        inside={t for t,f in reloc.refs.items() if a<=t<b and any(not a<=x<b for x in f)}
        if inside-HOOKED:print("still used",hex(a),[hex(x) for x in sorted(inside-HOOKED)]);continue
        for x in body:
            for i in range(ins[x][0]):
                if x+i not in keep:rom[x+i]=0;DEAD+=1
print("old hardware code removed:",DEAD)
n=0
for a in ins:
    op,arg=ins[a][1:]
    if arg in("#$2500, sr","#$2300, sr"):pw(a+2,0x2000);n+=1
    elif arg.endswith(" sr") and arg!="#$2700, sr" and not arg.startswith(("(a7)+",)):print("sr?",hex(a),op,arg)
print("interrupt levels",n)
for a in ins:
    if "$c00008.l" in ins[a][2]:
        k=orig.index(bytes.fromhex("00c00008"),a);assert k<a+10;pl(k,0x5066 if any(x.startswith("-DDET") for x in DEF) else 0xdff006)
def A0(a,s,o=0):
    k=orig.index(bytes.fromhex("00c000"),a);assert k<a+3;pls(a+2,sym[s]+o)
for a in(0x7d90,0x7dce,0x13664,0x18ca4,0xff0a0):A0(a,"winbox")
A0(0x1742c,"winbox",4)
for a in(0xff0b2,):
    for i in range(3):pw(a+2*i,0x4e71)
for a in range(0x76b2,0xffb20,2):                    # line-scroll registers: the second layer's vertical position
    if orig[a:a+14]==bytes.fromhex("207c00c00000217c400200100004"):pls(a+2,sym["vscrB"])
A0(0xff368,"vscrA")
img=bytes(rom);assert len(img)==0x100000
import fast;img+=SB;img+=fast.lists(img,OUT+"host.elf",HREF,ins,reloc.subs);img+=bytes(-len(img)%4096);PAGES=len(img)//4096;assert 0x1acc00+len(SB)<=0x1ec000;fl+=["-DPAGES=%d"%PAGES]
os.makedirs(OUT+"game",exist_ok=True)
if"-DFLOPPY"in DEF:                                   # packed, for one floppy disk; the loader unpacks it while reading
    import lz4.block,numpy as np
    s=0
    for v in np.frombuffer(img,">u4").tolist():s=((s<<1|s>>31)&0xffffffff)^v
    z=lz4.block.compress(img,mode="high_compression",compression=12,store_size=False);assert lz4.block.decompress(z,uncompressed_size=len(img))==img
    open(OUT+"game/NHL94.dat","wb").write(struct.pack(">4I",0x4e484c32,PAGES,s,0)+z)
else:open(OUT+"game/NHL94.dat","wb").write(struct.pack(">4I",0x4e484c31,PAGES,0,0)+img)
run([P+"gcc",*fl,"-c",H+"loader.c","-o",OUT+"loader.o"]);run([P+"gcc",*fl,"-c",H+"loader.S","-o",OUT+"loaders.o"])
open(OUT+"l.ld","w").write("SECTIONS{. = 0; .all : {*loaders.o(.text) *(.text*) *(.rodata*) *(.data*) *(.bss*) *(COMMON)} /DISCARD/ : {*(.comment) *(.note*) *(.eh_frame*)}}")
run([P+"ld","--build-id=none","--emit-relocs","-T",OUT+"l.ld",OUT+"loaders.o",OUT+"loader.o","-o",OUT+"a.elf"])
run([P+"objcopy","-O","binary","-j",".all","--set-section-flags",".all=alloc,load,contents",OUT+"a.elf",OUT+"a.bin"])
rel=[]
for l in subprocess.check_output([P+"readelf","-rW",OUT+"a.elf"],text=True).splitlines():
    q=l.split()
    if len(q)>2 and q[2].startswith("R_68K"):
        if q[2]=="R_68K_32":rel.append(int(q[0],16))
        else:assert q[2] in("R_68K_PC32","R_68K_PC16","R_68K_PC8"),l
code=open(OUT+"a.bin","rb").read();code+=b"\0"*(-len(code)%4);ini=max(len(code.rstrip(b"\0"))+4&~3,max(rel)+7&~3)
hunk=struct.pack(">6I",0x3f3,0,1,0,0,len(code)//4)+struct.pack(">2I",0x3e9,ini//4)+code[:ini]+struct.pack(">3I",0x3ec,len(rel),0)+b"".join(struct.pack(">I",r) for r in rel)+struct.pack(">2I",0,0x3f2)
open(OUT+"game/NHL94","wb").write(hunk);print("loader",len(hunk))
