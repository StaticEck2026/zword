"""Puts the drawn objects into objects.dat: which picture stands for which picture list of the game."""
import struct,zlib;from hazards import *
BOX={}
for (kd,_,_,_),v in REF.items():BOX.setdefault((kd,v["list"]),v["im"].shape[:2]);BOX.setdefault(kd,v["im"].shape[:2])
SM,ENT,USED=[],[],{}
def store(fr):
    k=id(fr)
    if k not in USED:
        w=max(f.shape[1] for f in fr);h=max(f.shape[0] for f in fr)
        USED[k]=(len(SM),len(fr),w,h);SM.extend(fr);KEEP.append(fr)
    return USED[k]
KEEP=[]
def on(kinds,lists,fr,how="b",W=(0,),front=None,ticks=6,dx=0,dy=0,only=False):
    fr=O[fr] if isinstance(fr,str) else fr;front=O[front] if isinstance(front,str) else front
    for kd in ([kinds] if isinstance(kinds,int) else kinds):
        for li in ([lists] if isinstance(lists,int) else lists):
            b=BOX.get((kd,li)) or (BOX.get(kd) if li==0 else None) or next((v for q,v in BOX.items() if isinstance(q,tuple) and q[1]==li),None)
            if b is None:print("no such picture %x %x"%(kd,li));continue
            n,c,w,h=store(fr);x=(b[1]-w)//2;y=dict(b=b[0]-h,t=0,m=(b[0]-h)//2)[how];f=store(front)[0] if front is not None else 0xffff;fc=len(front) if front is not None else 1
            for z in W:ENT.append(struct.pack("<BHHHBBbbHB",z,kd,li,n,c,ticks,x+dx,y+dy,f,fc))
for (kd,li),fr in X_.items():on(kd,li,fr,"b" if kd not in(7,0x5f,0x60,0x7e) else "t")
POTS=(1,4,5,8,0x8c,0x94,0x95,0xad,0xae);on(POTS,(0x3f67,0xafcf),"pot");on(0x10,0x9ada,"pegdown");on(0x10,0x9ad2,"peg")
on(2,0,"sign_key");on(3,0,"sign_red");on(0x1d,0,"sign_drop");on(0x1e,0,"sign_green");on(0x1f,0,"sign_fire")
for kd in(4,5,8,0xc,0x89,0x8e,0x8f,0x97):
    if (kd,0x97cd) not in BOX:print("? %x"%kd);continue
    if kd==0x8e:on(kd,0x97cd,"grating");continue
    on(kd,0x97cd,"turf","t",(1,),"turf_front",7,dy=-4);on(kd,0x97cd,"stone32","b",(2,5));on(kd,0x97cd,"moss32","b",(4,));on(kd,0x97cd,"pyr32","b",(7,8));on(kd,0x97cd,"gold32")
on((0x21,0x22,0x23,0x2c,0x8a,0x8b,0x8d),0x989a,"gold16");on((0x1b,0x1c,0x80),0x4662,"stone32");on(0x81,0x9e7a,"stone16")
on(0x98,0xa7dd,"moss48","b",(4,));on(0x98,0xa7dd,"pyr48","b",(7,));on(0x98,0xa7dd,"column48")
on(9,(0x8f64,0x8f6c),"redflask");on(9,0x8f74,"bang","m");on(9,0x8f82,"bom","m")
for k,l in enumerate((0x939f,0x93a8,0x93b1,0x93ba)):on(0xa,l,"fruit%d"%k)
on(0xb,0x8faa,"rock0");on(0xb,0x8fb8,"rock1");on(0xb,0x8fc6,"wham","m")
for l,k in((0x97ef,0),(0x981c,1),(0x980e,2),(0x97fd,3)):on((0xd,0x11),l,"plank%d"%k,"m")
for kd,l,n in((0x13,0x4a9a,"blueflask"),(0x14,0x4aa6,"meat"),(0x15,0x4ab2,"helmet"),(0x16,0x4abe,"bone"),(0x17,0x4aca,"bones"),(0x18,0x4ada,"coin"),(0x18,0x4ae2,"coinside"),(0x19,0x4aeb,"bag")):on(kd,l,n)
on(0x20,0x8fee,"brownflask");on(0x20,0x8ff6,"splash_b","m");on(0x20,0x9004,"splat","m");on(0x24,0x9b2e,"cart");on(0x28,0x9ae6,"bigpot")
on(0x2a,0x8fee,"fireflask");on(0x2d,0x9b44,"bridge0","t");on(0x2d,0x9b52,"bridge1","t")
for k,l in enumerate((0xb9bc,0xb9d0,0xb9e4)):on(0x3a,l,"melt%d"%k)
for k,l in enumerate((0x9d08,0x9d1c,0x9d30)):on(0x2b,l,"arrow%d"%k)
on(0x56,0xa0bd,"weight");on(0x7f,(0x5436,0x5420,0x545a,0x544c),"spring0");on(0x7f,(0x5444,0x542e),"spring1")
for k,l in enumerate((0x9e9a,0x9ea8,0x9eb6,0x9ec4,0x9ed2,0x9ee0)):on(0x82,l,"keg%d"%k)
for k,l in enumerate((0x98b2,0x98dc,0x98ce,0x98c0)):on(0x83,l,"capital%d"%k,"t")
on(0x90,0xa0c9,"anchor")
for k,l in enumerate((0xa0f7,0xa0ff,0xa10d)):on(0x91,l,"goldchain%d"%(k+1))
on(0x92,0xa1d7,"ionic");on(0x93,0xa177,"chain2");on(0x93,0xa185,"chain3");on(0xb1,0x967d,"ball0");on(0xb1,0x9685,"ball1");on((0xb4,0xb5),0xbc60,"post0");on((0xb4,0xb5),0xbc52,"post1")
on(0x9a,0xaf93,"pow_y","m");on(0xac,0xb44c,"pow_r","m")
def alt(kd,ls,names,how="m"):
    for k,l in enumerate(ls):on(kd,l,names[k%len(names)],how)
on(0x30,0x546c,"spike2");on(0x31,0x5478,"spike_tall");alt((0x3e,0x3f),(0x9695,0x969d),("mace0","mace1"));alt((0x7a,0x7b),(0x5049,0x5051),("mace0","mace1"))
on(0x43,(0x53d6,0x53e3),"fireball","m",ticks=3);on(0x43,(0x53de,0x53eb),"fireball_s","m",ticks=3)
on(0x4a,0x9c3c,"snowball","m");on(0x4a,0x9c50,"snow_b","m");on(0x4a,0x9c64,"snow_c","m");on(0x54,0x9c73,"urchin","m",ticks=9);on(0x5a,0x9e55,"seed","m")
alt((0x9c,0x9d,0x9e,0x9f,0xa0,0xa1,0xa2,0xa3,0xa4,0xa5,0xa6),(0xafb3,0xafbb,0xafc3),("star0","star1","star2"));on(0xa7,(0xaeb2,0xaed5),"whirl","b",ticks=3)
on(0x26,(0x9cc0,0x9cd4,0x9ce8),"falls","b",ticks=3)
for k in range(4):on((0x85,0x86),(0xa723,0xa72b,0xa733,0xa741)[k],"ice%d"%k)
on(1,0x9ada,"pegdown");on(0x62,(0xa277,0xa27c,0xa281),"walkfire");on(0x68,0xaea5,"club");on(0x6a,0xa523,"pebble");on(0x6b,0xa530,"ball0");on(0x6b,0xa538,"ball1")
on((0x75,0x77),(0x53fc,0x5404,0x540c),"rockfire","b",ticks=4);on(0x101,0x99cb,"puff","m");on(0x103,0x99e9,"airbubble","m");on(0x109,0x99d4,"ember","b",ticks=4)
on(0x25,0x9b0a,"sandfall0","t");on(0x25,0x9b1f,"sandfall1","t");on(0x29,0xa7bd,"cloudstep0","t",front="cloudstep0f",dy=-3);on(0x29,0xa7cb,"cloudstep1","t",front="cloudstep1f",dy=-3)
def write():
    o=bytearray(struct.pack("<HH",len(ENT),len(SM)));o+=b"".join(ENT)
    for s in SM:o+=struct.pack("<BB",s.shape[1],s.shape[0])+ix(s).tobytes()
    z=zlib.compress(bytes(o),9);open("../hdgame/rs/game/data/objects.dat","wb").write(z);print(len(ENT),"entries",len(SM),"pictures",len(o),"->",len(z))
if __name__=="__main__":write()
