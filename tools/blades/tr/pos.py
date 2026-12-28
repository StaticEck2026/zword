import subprocess,os,collections,numpy as np
e=dict(os.environ,TRACE="1",BOT="1");p=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z","0:S 700:","9000"],env=e,stdout=subprocess.PIPE).stdout;i=0
C=collections.defaultdict(collections.Counter)
while i+2053<=len(p):
    m=p[i+2052];r=np.frombuffer(p,"u1",2048,i+4).astype(int)
    if r[0x18]==5 and r[0x30]==7:
        cam=r[0x40]+256*r[0x41]
        for j in range(m):
            k,s,d,l,x,y=np.frombuffer(p,"u1",4,i+2053+8*j).tolist()+np.frombuffer(p,"<i2",2,i+2057+8*j).tolist()
            if 1<=s<=13:C["man%d"%k if s<11 else "s%d k%d"%(s,k)][x+cam-r[0x3a8+s-1]-256*r[0x3b5+s-1],y+r[0x42]-r[0x3cf+s-1]]+=1
            if s==0:C["puck%d"%k][x+cam-r[0x96]-256*r[0x97],y+r[0x42]-r[0x99],"held" if r[0xac]<12 else "free"]+=1
            if s>13:C["s%d k%d id%x"%(s,k,d)]["x"]+=1
    i+=2053+8*m
for k in C:print(k,C[k].most_common(6))
