"pictures in which Mickey's red is missing although it is there before and after: blink.py"
import plan,seen,numpy as np
def look(name,q,a,n):
    from make import run
    b=seen.tr(q,a+n)[a:a+n];v=run(q,a,n);r=[]
    for i in range(n):
        X=b[i,29]+32;Y=b[i,27];w=np.asarray(v[i][max(0,Y-22):Y+24,max(0,X-16):X+16]).astype(int);r.append(int(((w[...,0]==255)&(w[...,1]==0)&(w[...,2]==0)).sum()))
    r=np.array(r);miss=[i for i in range(1,n-1) if r[i]<4 and max(r[i-1],r[i+1])>7];print("%-8s missing %d  power %d..%d"%(name,len(miss),b[0,3],b[-1,3]),miss[:6])
if __name__=="__main__":
    for r in("b0/0","b0/1","b0/2","b0/3","b1/0","b1/1","b1/2","b1/3","b2/0","b2/1","b2/2","b2/3","b3/0","b3/1","b4/0","b4/1"):q=plan.best(r);look(r,q,q["i"]+5,80)
    q=plan.best("b5/0")
    for a in(1186,q["i"]+3):look("b5 %d"%a,q,a,80)
    d=plan.best("d/0");look("dragon",d,d["i"],80)
