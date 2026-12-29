"""The two sticks: a player's and the goalkeeper's with its broad paddle. Along -z from the upper hand."""
from math import *
from clay import *
def player():
    "along -z from the knob; the blade points to -y and is bent to -x (for a left-handed player). corners, faces, colours"
    k=1.;l=1.42;v=[];f=[];c=[]
    def tube(rows,mats,caps=True):
        o=len(v);n=len(rows[0])
        for r in rows:v.extend([V(*p) for p in r])
        for i in range(len(rows)-1):
            for j in range(n):f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j));c.append(mats[i])
        if caps:f.append(tuple(o+j for j in range(n))[::-1]);c.append(mats[0]);f.append(tuple(o+(len(rows)-1)*n+j for j in range(n)));c.append(mats[-1])
    def ring(z,a,b,q=.35):a*=k;b*=k;return[(x*a,y*b,z) for x,y in((1,-q),(1,q),(q,1),(-q,1),(-1,q),(-1,-q),(-q,-1),(q,-1))]
    tube([ring(.004,.013,.017),ring(0,.015,.019),ring(-.028,.015,.019),ring(-.030,.0112,.0158),ring(-.17,.0112,.0158),ring(-.172,.0095,.0145),ring(-.62,.0095,.0145),ring(-.98,.0095,.0145),ring(-1.10,.0095,.0145),ring(-l+.06,.0085,.0150),ring(-l+.01,.0070,.0190)],["tape"]*5+["shaft","shaft2","jersey2","shaft","shaft"])
    # blade: rows from heel to toe; lie: the shaft leans, so the lower edge lies flat when the shaft stands at 45 degrees or so - see rig.LIE
    lie=radians(46);d=V(0,-cos(lie-0),-sin(lie-0));up=V(0,-sin(lie),cos(lie));p=V(0,0,-l+.012);R=[];M=[];N=11
    for i in range(N):
        q=i/(N-1);le=.300*k*q;hgt=(.050+.028*step(0,.45,q))*k*(1 if q<.93 else .72);th=(.0068-.0028*q)*k;cu=-.030*k*q**1.9;c0=p+d*(le-.012)+V(cu,0,0)+up*(.010*k*(q**4));lo=c0-up*.020*k;hi=lo+up*hgt
        tw=V(1,0,0)+d*.20*q;R.append([lo+tw*th,hi+tw*th*.8,hi-tw*th*.8,lo-tw*th]);M.append("tape2" if .22<q<.90 else "shaft")
    tube(R,M);return np.array(v),f,c
def keeper():
    "along -z from the hand; above it the rest of the shaft, below the broad paddle, then the blade"
    k=1.;l=.81;v=[];f=[];c=[]
    def tube(rows,mats):
        o=len(v);n=len(rows[0])
        for r in rows:v.extend([V(*p) for p in r])
        for i in range(len(rows)-1):
            for j in range(n):f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j));c.append(mats[i])
        f.append(tuple(o+j for j in range(n))[::-1]);c.append(mats[0]);f.append(tuple(o+(len(rows)-1)*n+j for j in range(n)));c.append(mats[-1])
    def ring(z,a,b,q=.35,m=0.):a*=k;b*=k;return[(x*a,y*b+m,z) for x,y in((1,-q),(1,q),(q,1),(-q,1),(-1,q),(-1,-q),(-q,-1),(q,-1))]
    tube([ring(.565,.016,.020),ring(.530,.016,.020),ring(.528,.0100,.0150),ring(.20,.0100,.0150),ring(-.13,.0100,.0150),ring(-.20,.0100,.036,.6,.012),ring(-.44,.0100,.037,.6,.012),ring(-.56,.0100,.037,.6,.012),ring(-l+.05,.0100,.037,.6,.012),ring(-l+.0,.0085,.030,.6,.004)],["tape","tape","shaft","shaft","pad","pad","pad2","pad","pad"])
    lie=radians(48);d=V(0,-cos(lie),-sin(lie));up=V(0,-sin(lie),cos(lie));p=V(0,0,-l+.03);R=[];M=[];N=9
    for i in range(N):
        q=i/(N-1);le=.300*k*q;hgt=(.088+.004*step(0,.45,q))*k*(1 if q<.93 else .75);th=(.0085-.0032*q)*k;c0=p+d*(le-.02)+V(-.024*k*q**1.9,0,0)+up*(.008*k*q**4);lo=c0-up*.030*k;hi=lo+up*hgt;tw=V(1,0,0)+d*.16*q;R.append([lo+tw*th,hi+tw*th*.8,hi-tw*th*.8,lo-tw*th]);M.append("tape" if .15<q<.90 else "pad")
    tube(R,M);return np.array(v),f,c
