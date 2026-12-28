import sys,os,subprocess,numpy as np
from st import s16
def run(env,keys="0:S 700:",n=9000):
    e=dict(os.environ,TRACE="1",**env);p=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z",keys,str(n)],env=e,stdout=subprocess.PIPE).stdout;i=0;R={}
    while i+2053<=len(p):m=p[i+2052];R[int.from_bytes(p[i:i+4],"little")]=np.frombuffer(p,"u1",2048,i+4).astype(int);i+=2053+8*m
    return R
if __name__=="__main__":
    R=run({"BOT":"1"});F=sorted(R);pl=[f for f in F if R[f][0x18]==5 and R[f][0x30]==7];print(len(pl))
    for g in(10,11):
        X=np.array([(R[f][0x3a8+g]+256*R[f][0x3b5+g],R[f][0x3cf+g],R[f][0x42a+g],R[f][0x49f+g],R[f][0x301+g],R[f][0x38e+g]) for f in pl]);print(g,"x",np.unique(X[:,0]),"y",X[:,1].min(),X[:,1].max(),"keys",np.unique(X[:,2]),"act",np.unique(X[:,3]),"pic",[hex(v) for v in np.unique(X[:,4])],"dir",np.unique(X[:,5]))
    # shots: around every shot the puck and the goalie
    n=0
    for a,b in zip(pl,pl[1:]):
        for i in range(10):
            if R[b][0x49f+i]&127==2 and R[a][0x49f+i]&127!=2 and n<5:
                n+=1;print("shot by",i,"at",b)
                for f in range(b+20,b+100,4):
                    r=R.get(f)
                    if r is None:break
                    q=11-(i&1);print("  %d ph%x puck %d,%d holds %d arrow? goalie %d,%d k%x a%x p%x vy%d | 90-a0 %s"%(f,r[0x30],r[0x96]+256*r[0x97],r[0x99],r[0xac],r[0x3a8+q]+256*r[0x3b5+q],r[0x3cf+q],r[0x42a+q],r[0x49f+q],r[0x301+q],s16(r[0x410+q]*256+r[0x403+q])," ".join("%02x"%v for v in r[0x90:0xb0])))
