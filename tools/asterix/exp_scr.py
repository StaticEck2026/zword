from shots import *
import os
OUT="pkg/graphics/screens";os.makedirs(OUT,exist_ok=True);job=int(sys.argv[1])
def put(L,nm):
    for i,(a,f,im) in enumerate(L):im.save("%s/%s_%02d.png"%(OUT,nm,i+1))
    print(nm,len(L),[f for a,f,i in L])
if job==0:
    s=SMS();put(still(s,5300,"",hold=30),"01_notices_and_story_english")
elif job==1:
    s=SMS();s.fast(20);s.ram[0xb8]=1
    def st(s):s.ram[0xb8]=1;return s.frame>5300
    put(still(s,5300,"",hold=30,stop=st)[2:],"02_story_french")
elif job==2:
    s=SMS();k=0
    for f in range(7000):
        if f in(5380,5450,5520,5590,5660,5730,5800,5870,5940,6010,6080,6200):k+=1;s.run(1,0,True);s.img().save("%s/03_title_%02d.png"%(OUT,k))
        else:s.fast(1)
    s=SMS()
    for f in range(1000):s.fast(1,B1 if f%130==129 and s.ram[0x710]<7 and f<900 else 0)
    s.run(1,0,True);s.img().save(OUT+"/04_title_menu.png");print("title",k)
else:
    s=boot();b=s.save();R=s.ram
    if job==3:
        for W in range(8):
            for L in(0,1):
                s.load(b);R[0xb8]=L;R[0x90]=W;R[0x91]=0;R[0x60]=4;s.fast(200);s.run(1,0,True);s.img().save("%s/06_before_round_%d_%s.png"%(OUT,W+1,["english","french"][L]))
    if job==4:
        seen=set()
        for W in range(8):
            for P in(0,1):
                s.load(b);R[0x90]=W;R[0x91]=0;R[0x87]=P;R[0x60]=8;R[0x8f]=3;s.fast(330);s.run(1,0,True);im=s.img();print(W,P,int(R[0x60]),im.tobytes() in seen)
                if im.tobytes() not in seen:im.save("%s/05_world_map_round_%d_%s.png"%(OUT,W+1,["asterix","obelix"][P]))
                seen.add(im.tobytes())
    if job==5:
        s.load(b);R[0x8f]=1;R[0x60]=10;put(still(s,400,""),"08_game_over")
        s.load(b);R[0x8f]=3;R[0x60]=16;put(still(s,900,"")[:3],"07_points_after_a_round")
    if job==6:
        s.load(b);R[0x90]=7;R[0x91]=2;R[0x60]=12;seen=set();k=0;import txt2 as tx
        for f in range(8600):
            if f%90==89 and f<7400:
                s.run(1,0,True);im=s.img();h=im.tobytes()
                if im.getcolors(1) is None and h not in seen:k+=1;im.save("%s/09_ending_%02d.png"%(OUT,k))
                seen.add(h)
                if f>2200:print(f,"|".join(x.strip() for x in tx.txt(s).split("\n") if x.strip() and "{" not in x))
            else:s.fast(1)
            if R[0x60] in(0,1):break
        print(f,int(R[0x60]))
