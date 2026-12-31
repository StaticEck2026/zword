# book.txt: what the app needs to draw every play; measured in the program's own films
import sys,re,collections,numpy as np
sys.path.insert(0,'w');from book import P,IDS,load
R=load();ids=IDS;out=[];rep=[]
norm=lambda s:re.sub('[^a-z0-9&]','',s.lower())
by=collections.defaultdict(list)
for r in R:
    if r['p'] and r['snap']:
        for s in (0,1): by[norm(r['p'][s])].append(r)
def tracks(S,k,step=100,n=42):
    A=np.zeros((11,len(S),n,2))
    for a,r in enumerate(S):
        t0,l=r['snap'];F=r['f'];T=[f[0] for f in F];j=0
        for h in range(n):
            t=t0-10+h*step
            while j+1<len(F) and T[j+1]<=t: j+=1
            q=F[j][1][k:k+11]; A[:,a,h,0]=r['s']*(q[:,0]-156)/6; A[:,a,h,1]=r['s']*(l-q[:,1]+l-F[j][2])/8
    return A
def thin(p,e=.45):   # Douglas-Peucker
    if len(p)<3: return p
    a,b=p[0],p[-1];v=b-a;L=np.hypot(*v)
    d=np.hypot(*(p-a).T) if L<1e-6 else np.abs(v[0]*(p[:,1]-a[1])-v[1]*(p[:,0]-a[0]))/L
    i=int(d.argmax())
    return np.vstack([thin(p[:i+1],e)[:-1],thin(p[i:],e)]) if d[i]>e else np.array([a,b])
f=lambda v:('%.1f'%v).replace('-0.0','0.0')
seen=set()
for (name,kind),v in P.items():
    if v['side']==1 and kind==1: continue
    S=by[norm(name)]
    if v['side']==1 and kind==2:   # its films against passes, by either spelling
        S=[r for n in {n for (n,k),w in P.items() if w['id']==v['id']} for r in by[norm(n)] if P.get((r['p'][0],2))]
    A=tracks(S,11*v['side']) if S else None
    M=np.median(A,1);dev=np.abs(A-M[:,None]).mean((1,3))
    line=[];tg=collections.Counter()
    if v['side']==0:
        for r in S:   # who ends up with the ball
            q=r['f'][-1][1];d=np.hypot(*(q[:11]-q[22]).T.astype(float))
            if d.min()<6: tg[int(d.argmin())]+=1
        if kind==2: tg.pop(10,None)
        top=[a for a,_ in tg.most_common(3)] if kind==2 else [tg.most_common(1)[0][0]]
        for m in range(11):
            a,b,c,t=v['men'][m];n=40 if t in(5,8) else 34
            bad=np.nonzero(dev[m]>1.0)[0];n=min(n,bad[0] if len(bad) else 99);n=max(n,12)
            if m in top and kind==1: st='c'
            elif m==10: st='q'
            elif t in(5,8) or kind==2 and m>4 and np.ptp(M[m,:n],0).max()>5: st='r'
            else: st='b'
            if st=='b': n=min(n,12 if kind==2 else 16)
            if st=='q': n=min(n,22)
            q=list(thin(M[m,:n],.3 if st=='b' else .45))
            while st in 'rc' and len(q)>2 and np.hypot(*(q[-1]-q[-2]))<1.8: q.pop()
            line.append(st+' '+' '.join(f(x)+','+f(y) for x,y in q))
        rep.append((name,len(S),dict(tg)))
        out.append('P %s|0|%d|%s'%(name,kind,','.join(map(str,top))))
    else:
        for m in range(11):
            a,b,c,t=v['men'][m]
            if t in(3,4) and a>=0: st='R'
            elif b>=0: st='M%d'%b
            else: st='Z'
            p=M[m]
            if st=='R': line.append(st+' '+f(p[0,0])+','+f(p[0,1]))
            else: line.append(st+' '+f(p[0,0])+','+f(p[0,1])+' '+f(p[20,0])+','+f(p[20,1]))
        rep.append((name,len(S)));out.append('P %s|1|2|'%(name))
    out+=line
# which plays stand behind each colour and each front
tx=open('g84/PLS.NFL').read().replace('\r','').split('\n')
G={'10':'White','11':'Blue','12':'Purple','13':'Red','14':'Yellow','20':'Short','21':'3-4','22':'4-3','23':'Long'};i=0
while i<len(tx):
    w=tx[i].split()
    if len(w)==4 and w[0] in G and i+1<len(tx) and tx[i+1].startswith('   '):
        q=list(map(int,tx[i+1].split()))[::2];out.append('G %s|%s'%(G[w[0]],'|'.join(ids[x] for x in q)))
    i+=1
open('book.txt','w').write('\n'.join(out)+'\n');print(len(out));print(rep);print('\n'.join(out[:24]));print('\n'.join(x for x in out if x[0]=='G'))
