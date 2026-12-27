"does a sign cover Mickey anywhere? the first and last dots of the signs against his place in the memory"
import plan,seen,numpy as np
B=plan.best;L=[("n0.3/0",0,362,plan.B),("n5.1/0",0,112,plan.SL),("n5.4/3",13,112,plan.W),("n3.0/0",8,112,plan.TV),("b0/1",5,80,plan.BO),("b2/0",5,80,plan.BO+160)]
for c,d,n,t0 in L:
    q=B(c);a=q["i"]+d;b=seen.tr(q,a+n)[a:a+n]
    for s in plan.SIGNS:
        bad=[];near=99
        for t in range(max(s.at,t0),min(s.till,t0+n)):
            m=b[t-t0];X=m[29]+32;Y=m[27];h,w=s.p.shape[:2]
            if t<s.at+11 or t>=s.till-8:continue
            gy=max(s.y-(Y+20),(Y-15)-(s.y+h));gx=max(s.x-w/2-(X+13),(X-13)-(s.x+w/2));g=max(gx,gy);near=min(near,g)
            if g<0:bad.append((t,int(X),int(Y)))
        if near<99:print(c,"sign at",s.at,"nearest",near,"covers",len(bad),bad[:3],bad[-1:])
