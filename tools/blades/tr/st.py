import sys,os,subprocess,numpy as np
# how a match goes: speeds, turns, who has the puck, goals
def run(old,k,n=20000):
    e=dict(os.environ,TRACE="1");e.update(OLD="1") if old else 0
    if k==99:e["BOT"]="1"
    elif k:e["K"]=str(k)
    p=subprocess.run(["rs/target/release/blades_bench","426x240","${BLADES:-.}/tr/z%d%d"%(old,k),"0:S 700:",str(n)],env=e,stdout=subprocess.PIPE).stdout
    i=0;R=[]
    while i+2053<=len(p):
        m=p[i+2052]
        R.append(np.frombuffer(p,"u1",2048,i+4));i+=2053+8*m
    return np.array(R).astype(int)
def s16(a):return (a+32768)%65536-32768
if __name__=="__main__":
    for old in(int(sys.argv.pop(1)),):
        for k in map(int,sys.argv[1:]):
            R=run(old,k);P=(R[:,0x18]==5)&(R[:,0x30]==7);Q=R[P];vx=s16(Q[:,0x3f6:0x400]*256+Q[:,0x3e9:0x3f3])/256;vy=s16(Q[:,0x410:0x41a]*256+Q[:,0x403:0x40d])/256
            v=np.hypot(vx,vy);h=Q[:,0xac];d=Q[:,0x38e:0x398];t=(np.diff(d,axis=0)!=0).mean()*60
            own=[(((h&1)==j)&(h<12)).mean() for j in(0,1)]
            print("old" if old else "new",k,"play %d"%P.sum(),"score",R[-1,0x7e5],R[-1,0x7e9],"period",R[:,0x34].max(),"speed",v.mean().round(2),v.max().round(2),"turns a second %.2f"%t,"puck",np.round(own,2),"loose %.2f"%(h>=12).mean(),"hits",(np.diff((Q[:,0x49f:0x4a9]&15),axis=0)==3).sum(),"shots",(np.diff((Q[:,0x49f:0x4a9]&15)==2,axis=0)>0).sum() if 0 else ((Q[1:,0x49f:0x4a9]&15)==2)[(Q[:-1,0x49f:0x4a9]&15)!=2].sum(),"changes",(np.diff(h)!=0).sum())
