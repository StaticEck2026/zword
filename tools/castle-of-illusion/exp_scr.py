import sys,hashlib,os
from t11 import *
from boss2 import goboss
OUT=sys.argv[1]+"/graphics/screens";os.makedirs(OUT,exist_ok=True);job=int(sys.argv[2])
def still(s,n,pre,pad=lambda f:0,ok=lambda s:True,hold=30,stop=lambda s:False,minb=60):
    """save every picture that stands still (background and colours unchanged) for `hold` frames"""
    seen=set();last=None;c=0;k=0
    for f in range(n):
        s.run(1,pad(f))
        h=hashlib.md5(bytes(s.vram[0x3800:0x3f00])+bytes(s.cram)+bytes(s.vr[8:10])).digest()
        c=c+1 if h==last else 0;last=h
        if c==hold and h not in seen and max(s.cram)>=minb//2:
            seen.add(h);s.run(1,pad(f),True);im=s.img()
            if im.getcolors(1)is None and ok(s):k+=1;im.save("%s/%s_%02d.png"%(OUT,pre,k))
        if stop(s):break
    print("Z",pre,k,f)
def at(s,times,pre,pad=lambda f:0,keep=True):
    f=0
    for i,t in enumerate(times):
        while f<t:
            s.run(1,pad(f));f+=1
            if keep:s.ram[0x222]&=0x9f;s.ram[0xc8]=3
        s.run(1,0,True);f+=1;s.img().save("%s/%s_%02d.png"%(OUT,pre,i+1))
if job==0:
    s=SMS();still(s,5200,"01_intro_and_title",hold=40)
elif job==1:
    s=boot();b=s.save()
    for n,k,c4,q,N in((1,0,0,0,1500),(9,0,0,1,1500),(2,1,0,0,500),(3,2,0x18,0,500),(5,4,0,0,500),(6,5,0,1,1500),(8,6,0,0,500)):
        s.load(b);s.ram[0xc5]=q;sc(s,k,c4,0x80 if k==2 else 0,0)
        nm={1:"castle_gate_old_man",9:"castle_gate_old_man_practice",2:"hall_doors_1_to_3",3:"hall_doors_4_to_6",5:"tower_gate",6:"ending_practice",8:"castle_wall"}[n]
        still(s,N,"%02d_%s"%(20+n,nm),pad=(lambda f:(B1 if f%240<4 else 0)|(RIGHT if k==0 else 0)) if k in(0,5) else (lambda f:0),hold=25,ok=lambda s:s.ram[0x60]==15 and s.ram[0xb9]==k and s.ram[0xa9+0x11]>=0,stop=lambda s:s.ram[0x60] in(0,1,8,9) or s.ram[0x60]==15 and s.ram[0xb9]!=k)
    s.load(b);s.ram[0xc5]=0;sc(s,3)
    def p(f):
        if s.ram[0xba]==0:s.ram[0x177]=0
        return 0
    at(s,(300,420,560,700),"24_rainbow_bridge",p,False)
elif job==2:
    s=boot();b=s.save()
    for L,nm in enumerate(("forest_evil_tree","toyland_jack_in_the_box","dessert_factory","library","clock_tower","castle_dragon")):
        s.load(b)
        if L==5:dragon(s)
        else:goboss(s,L)
        at(s,(60,300,600),"3%d_boss_%s"%(L+1,nm))
    s.load(b);witch(s);at(s,(60,300,600),"37_boss_mizrabel")
elif job==3:
    s=boot();b=s.save()
    for st,nm,n in((24,"40_continue_screen",900),):
        s.load(b);restore(s);s.ram[0x60]=st;still(s,n,nm,hold=25,pad=lambda f:0,stop=lambda s:s.ram[0x60] in(0,1,8))
    for L,A,x in((0,0,150),(1,0,150),(2,1,150),(3,0,150),(4,1,150),(5,1,150)):
        s.load(b);enter(s,L,A,x);at(s,(120,),"1%d_level_%d_play"%(L+1,L+1))
    s.load(b);restore(s);s.ram[0x60]=18;s.run(100)
    at(s,[150]+list(range(700,4300,190)),"41_end_picture_and_credits",keep=False)
    s=SMS()
    for f in range(3200):
        s.run(1,B1 if f%60<3 else 0)
        if s.ram[0x60]==8:break
    s.run(200)
    s.run(3,B1);at(s,(100,),"02_menu",keep=False)
