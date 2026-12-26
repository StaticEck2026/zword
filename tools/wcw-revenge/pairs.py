from inv import *
def lst(a,n):return [u16(a+2*i) for i in range(n)]
PAIR=collections.defaultdict(list)   # model -> [(palette file, texture file, where)]
def add(ma,ta,n,w):
    for m,t in zip(lst(ma,n),lst(ta,n)):
        if K.get(m)=="model":PAIR[m].append((t,t+1,w) if t else (0,0,w))
AR=["Monday Nitro","Souled Out","SuperBrawl","Bash at the Beach","Halloween Havoc","Starrcade"]
for k in range(6):
    n=s8(0x80036cac+k)
    for t in(0x80036ccc,0x80036ce4):add(u32(0x80036cb4+4*k),u32(t+4*k),n,"stage and surroundings, "+AR[k])
    if u32(0x80036c74+4*k):add(0x80036c68,u32(0x80036c74+4*k),6,"ring, "+AR[k])
    add(0x80036c8c,u32(0x80036c94+4*k),3,"ringside, "+AR[k])
add(0x80036cfc,0x80036d04,3,"ring");add(0x80036768,0x80036790,19,"arena");add(0x80036768,0x800367b8,19,"arena");add(0x80036750,0x80036758,3,"arena");add(0x80036750,0x80036760,3,"arena")
for a,b,n in((0x40,0x44,2),(0x40,0x48,2),(0x4c,0x54,3),(0x5c,0x64,3),(0x6c,0x74,3),(0x7c,0x84,3),(0x94,0x9c,3),(0x8c,0x90,2),(0xa4,0xb4,7),(0xc4,0xcc,3),(0xc4,0xd4,3),(0xdc,0xe0,1)):add(0x80036d00+a,0x80036d00+b,n,"props and weapons")
if __name__=="__main__":
    print(len(PAIR),{m:[(K.get(a),K.get(b)) for a,b,_ in v][:1] for m,v in list(PAIR.items())[:6]})
    un=[749,752,755,*range(757,765),767,*range(770,775),*range(785,789),*range(791,805),*range(823,848),*range(864,873),*range(891,899),*range(913,922),*range(944,952),*range(968,976),1025,1028,1031,1034,1037,1046,*range(1063,1066),*range(1072,1075),1079,1080,*range(1087,1090),*range(1096,1103),*range(1111,1115),1197,1234,1235,1236,1237,3028,3031,3034]
    rest=[m for m in un if m not in PAIR];print(len(un),"rest",rest,[(m,K.get(m-2),K.get(m-1),K.get(m+1),K.get(m+2)) for m in rest][:40])
    # look for u16 references to the rest anywhere in ROM data tables
    for m in rest:
        hits=[]
        for s,(lo,hi,ba) in {"m":(0x1000,0x3c770,0x80000400),"a":(0x3c770,0x834a0,0x80090000),"b":(0x834a0,0xdac50,0x80090000)}.items():
            k=lo-1
            while (k:=D.find(struct.pack(">H",m),k+1,hi))>=0:
                if k%2==0:hits.append((s,hex(ba+k-lo)))
        print(m,hits[:6],end=" ")
