"""The two sticks: a player's and the goalkeeper's with its broad paddle. Along -z from the upper hand."""
from math import *
from clay import *
def loft(rows,mats,v,f,c,caps=True):
    o=len(v);n=len(rows[0]);R=np.array(rows,float);a=R[0]-R[0].mean(0);d=R[-1].mean(0)-R[0].mean(0)
    if np.cross(a,np.roll(a,-1,0)).sum(0)@d<0:rows=[r[::-1] for r in rows];mats=[m[::-1] if isinstance(m,tuple) else m for m in mats]         # the skin looks outwards
    for r in rows:v.extend([V(*p) for p in r])
    for i in range(len(rows)-1):
        for j in range(n):f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j));m=mats[i];c.append(m[j%len(m)] if isinstance(m,tuple) else m)
    if caps:
        for k,s,m in((0,-1,mats[0]),(len(rows)-1,1,mats[-1])):f.append(tuple(o+k*n+j for j in range(n))[::s]);c.append(m[0] if isinstance(m,tuple) else m)
OCT=((1,-.55),(1,.55),(.55,1),(-.55,1),(-1,.55),(-1,-.55),(-.55,-1),(.55,-1))
def ring(z,a,b,m=0.,slant=0.):return[(x*a,y*b+m,z+slant*(x*a+y*b)) for x,y in OCT]
def blade(v,f,c,l,lie,long,rows_,mat,n=16,rocker=.010,curve=.032,loft_=.22,thick=(.0066,.0036)):
    "heel to toe: height by rows_, a round toe, the lower edge a little bowed, bent to the forehand"
    d=V(0,-cos(lie),-sin(lie));up=V(0,-sin(lie),cos(lie));R=[];M=[]
    for i in range(n):
        q=1-(1-i/(n-1))**1.25;le=long*q;h=float(np.interp(q,rows_[0],rows_[1]));e=max(0,(q-.84)/.16);top=h*(1-.62*e*e);low=rocker*q*q+h*.40*e**2.4;th=thick[0]+(thick[1]-thick[0])*q;c0=V(0,0,-l)+d*le+V(-curve*q**1.8,0,0)-up*.020
        tw=V(1,0,0)+d*loft_*q*.6;lean=V(1,0,0)*loft_*q*.10
        R.append([c0+up*(low+(top-low)*k)-lean*k*.3+tw*th*s*w for k,s,w in((.0,1,.7),(.10,1,1.),(.88,1,.9),(1.,1,.45),(1.,-1,.45),(.88,-1,.9),(.10,-1,1.),(.0,-1,.7))]);M.append(mat(q))
    loft(R,M,v,f,c)
def player(near=True):
    "along -z from the knob; the blade points to -y and is bent to -x (for a left-handed player). corners, faces, colours"
    l=1.415;v=[];f=[];c=[];R=[ring(.006,.0125,.0165),ring(.001,.0160,.0200),ring(-.024,.0160,.0200),ring(-.029,.0122,.0162)];M=["tape","tape","tape"]
    for i in range(12 if near else 0):R.append(ring(-.036-.0205*i,.0112 if i%2 else .0121,.0152 if i%2 else .0162,0,.55));M.append("tape")          # the grip, wound round and round
    R+=[ring(-.268,.0100,.0146)];M+=["tape"]
    for z,a,b,m in((-.46,.0100,.0146,"shaft"),(-.475,.0100,.0146,"shaft2"),(-.80,.0100,.0146,("shaft","shaft2","shaft","shaft2")),(-.815,.0100,.0146,"shaft2"),(-1.06,.0100,.0146,"shaft"),(-1.20,.0094,.0142,"shaft2"),(-1.29,.0082,.0134,"shaft"),(-1.36,.0072,.0142,"shaft"),(-1.395,.0066,.0176,"shaft"),(-l+.002,.0064,.0210,"shaft")):R.append(ring(z,a,b));M.append(m)
    loft(R,M,v,f,c);blade(v,f,c,l,radians(46),.318,((0,.25,.6,.9,1),(.052,.064,.073,.076,.074)),lambda q:"tape2" if .20<q<.90 else "shaft",18 if near else 7)
    return np.array(v),f,c
def keeper(near=True):
    "along -z from the hand; above it the rest of the shaft, below the broad paddle, then the blade"
    l=.81;v=[];f=[];c=[];R=[ring(.572,.0130,.0170),ring(.567,.0165,.0205),ring(.540,.0165,.0205),ring(.535,.0125,.0165)];M=["tape"]*3
    for i in range(7 if near else 0):R.append(ring(.528-.020*i,.0114 if i%2 else .0122,.0154 if i%2 else .0162,0,.55));M.append("tape")
    R.append(ring(.395,.0102,.0150));M.append("tape")
    for z,a,b,m,k in((.18,.0102,.0150,0,"shaft"),(-.10,.0102,.0150,0,"shaft2"),(-.135,.0108,.0200,.003,"shaft"),(-.165,.0116,.0330,.010,"pad"),(-.185,.0118,.0400,.013,"pad"),(-.200,.0118,.0425,.014,"pad"),(-.330,.0118,.0430,.014,"pad"),(-.350,.0118,.0430,.014,"red"),(-.560,.0118,.0430,.014,"pad2"),(-.580,.0118,.0430,.014,"red"),(-l+.075,.0116,.0430,.014,"pad"),(-l+.035,.0108,.0400,.010,"pad"),(-l+.002,.0100,.0340,.004,"pad")):R.append(ring(z,a,b,m));M.append(k)
    loft(R,M,v,f,c);blade(v,f,c,l-.020,radians(48),.335,((0,.12,.5,.9,1),(.104,.096,.092,.092,.088)),lambda q:"tape" if .16<q<.88 else "pad",16 if near else 7,.008,.022,.16,(.0100,.0056))
    return np.array(v),f,c
