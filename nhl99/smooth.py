# how evenly do the men move on the screen? pictures as they are shown, one a beat; jerk = change of speed from beat to beat (dots at 1280x720)
import sys,collections,numpy as np
for f,sixty in (("w/tr1.txt",1),("w/tr2.txt",0)):
    P=collections.defaultdict(dict)
    for l in open(f):
        b,t,i,x,y,w=l.split(); b=int(b)
        if not 2440<b<3730 and not 4270<b: continue
        # in between first, the whole one a beat later; thirty: twice the same
        k=[b] if t=='1' else ([b+1] if sixty else [b,b+1])
        for q in k: P[i][q]=(float(x),float(y))
    J=[];S=[];same=0;n=0
    for i,d in P.items():
        for b in d:
            if all(b+k in d for k in range(1,3)):
                v=np.array([d[b+k] for k in range(3)]); a=v[1:]-v[:-1]
                if np.abs(a).max()>40: continue
                J.append(np.hypot(*(a[1]-a[0]))); S.append(np.hypot(*a[0])); n+=1; same+=(np.abs(a[0]).max()<1e-6)
    J=np.array(J);S=np.array(S); print(f,"moves",n,"standing still",round(same/n,3),"speed %.2f"%S.mean(),"jerk mean %.2f"%J.mean(),"95%% %.2f"%np.percentile(J,95))
