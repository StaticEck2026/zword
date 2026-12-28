import sys,os,subprocess,collections,numpy as np
# goalkeeping in numbers: shots on goal, saves, goals, which saves
N="ready butterfly kick glove blocker stick stretch stack smother poke hold pass".split()
def run(env,n=20000,keys="0:S 700:"):
    e=dict(os.environ,KEEP="1",**env);o=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z",keys,str(n)],env=e,stdout=subprocess.PIPE,text=True).stdout
    R=[]
    for l in o.splitlines():
        if l[:2]=="k ":R.append(l[2:].replace("|","").split())
    return R
def sum_(R,name,show=0):
    F=lambda r,i:float(r[i]);sv=[0,0];gl=[0,0];C=[collections.Counter(),collections.Counter()];used=collections.Counter();catch=0;last=None
    for a,b in zip(R,R[1:]):
        for n in(0,1):
            o=12+1+6*n-1+0
            o=13+6*n
            if int(b[o+5])==10 and int(a[o+5])!=10:
                v=np.hypot(F(a,7),F(a,8))
                if v>2:sv[n]+=1;C[n][N[int(b[o])]]+=1;catch+=int(b[2])<128
            if int(b[o])!=int(a[o]) and int(b[o]):used[N[int(b[o])]]+=1
        if int(b[1])==8 and int(a[1])==7:
            side=0 if F(b,5)<400 else 1;gl[side]+=1;o=13+6*side
            if show:print("goal at",b[0],"puck",b[5:9],"keeper",N[int(b[o])],b[o+1:o+6])
    print(name,"saves",sv,"goals let in",gl,"held",catch,"score",R[-1][11:13],"period",R[-1][10],dict(used));print("   ",dict(C[0]),dict(C[1]));return sv,gl
if __name__=="__main__":
    if sys.argv[1]=="all":
        from concurrent.futures import ThreadPoolExecutor as T
        import io,contextlib
        qs="c1 c2 c3 7 11 23 31 107".split();f=lambda q:run({"BOT":"2","SHIFT":q[1:]} if q[0]=="c" else {"BOT":"1"} if q=="b" else {"K":q,**({"TWO":"1"} if len(q)>2 else {})})
        A=np.zeros((2,2),int)
        with T(4) as t:
            for q,R in zip(qs,t.map(f,qs)):a=np.array(sum_(R,q));A+=a if len(q)<3 else 0
        print("left goal %d of %d stopped, right goal %d of %d, together %.1f%%"%(A[0,0],A[:,0].sum(),A[0,1],A[:,1].sum(),100*A[0].sum()/A.sum()));sys.exit()
    for q in sys.argv[1:]:
        env={"BOT":"2","SHIFT":q[1:]} if q[0]=="c" else {"BOT":"1"} if q=="b" else {"K":q,**({"TWO":"1"} if len(q)>2 else {})};sum_(run(env),q,1)
