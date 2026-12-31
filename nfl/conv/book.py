import sys,re,glob,collections,numpy as np
sys.path.insert(0,'w');from tap import runs
d=open('g84/PLYB.NFL','rb').read();P={};IDS={};i=1
while i+60<len(d):
    n=d[i+5];name=d[i+6:i+6+n].decode('cp437');b=d[i+6+n:]
    s=[(x if x<128 else x-256) for x in b[9:53]];IDS[d[i]]=name;P[(name,d[i+1])]=dict(id=d[i],kind=d[i+1],group=d[i+3],at=d[i+4],side=d[i+2],form=b[7],men=[tuple(s[4*k:4*k+4]) for k in range(11)],hole=b[0]);i+=59+n
def load():
    R=[r for f in glob.glob('w/rr*.tap') for r in runs(f)]
    for r in R:
        t=[x for x in r['text'] if ' vs ' in x];r['p']=None
        if t: r['p']=tuple(re.sub(r'(║|│).*','',x).strip() for x in t[-1].strip(' │║').split(' vs ',1))
        # snap: the ball leaves its place on the line, or the quarterback under the centre gets it
        r['snap']=None
        for t,q,l in r['f']:
            if t-r['f'][0][0]>500 and tuple(q[22])!=(156,l): r['snap']=(t,l);r['s']=1 if q[10][1]>l else -1;break
    return R
if __name__=='__main__':
    print(i,len(d),len(P));[print(k,v['form'],v['hole'],v['men']) for k,v in list(P.items())[::9]]
    R=load();print(len(R));C=collections.Counter(r['p'][0] for r in R if r['p']);print({n:C[n] for (n,k) in P if P[(n,k)]['side']==0 and C[n]<14})
    for nm in ('SS Flood','HB Counter Weak','10 Five Under'):
        S=[r for r in R if r['p'] and nm in r['p'] and r['snap']];print(nm,len(S),collections.Counter(r['s'] for r in S),P.get((nm,2)) or P.get((nm,1)))
        for m in range(11):
            A=[]
            for r in S:
                t0,l=r['snap'];k=11 if nm[0]=='1' else 0;row=[]
                for dt in (-10,500,1000,1500,2000,2500,3000,3500,4000):
                    q=[q for t,q,_ in r['f'] if t<=t0+dt][-1];row.append((r['s']*(q[m+k][0]-156)/6,r['s']*(l-q[m+k][1])/8))
                A.append(row)
            A=np.array(A);print(m,' '.join('%5.1f,%5.1f(%.1f)'%(*np.median(A[:,j],0),np.abs(A[:,j]-np.median(A[:,j],0)).mean()) for j in range(9)))
