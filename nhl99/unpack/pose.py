# a frame of a move -> where every bone is (angles: 1024 steps per turn, Z*Y*X)
import numpy as np,struct
PAR=[-1,-1,0,0,0,2,5,5,5,6,7,10,11,8,13,14,3,16,4,18]
BONES='pelvis stick ltorso luleg ruleg utorso neck lclav rclav head luarm llarm lhand ruarm rlarm rhand llleg lfoot rlleg rfoot'.split()
_d=open('un/files/zzgame.viv/base_pos.4db','rb').read()
PT=np.array(struct.unpack('>75i',_d[0x34:0x34+300]),float).reshape(25,3)
START=[struct.unpack('>i',_d[0x160+24*i:0x164+24*i])[0]//12 for i in range(20)]; END=[struct.unpack('>i',_d[0x164+24*i:0x168+24*i])[0]//12 for i in range(20)]
REST=PT[START]
def rot(a,b,c):
    k=2*np.pi/1024; sa,ca,sb,cb,sc,cc=np.sin(a*k),np.cos(a*k),np.sin(b*k),np.cos(b*k),np.sin(c*k),np.cos(c*k)
    return np.array([[cc*cb,sa*sb*cc-sc*ca,sb*ca*cc+sc*sa],[sc*cb,cc*ca+sa*sb*sc,sb*ca*sc-sa*cc],[-sb,cb*sa,ca*cb]])
def pose(f,hand=0):
    v=np.array(f[4:73],float).reshape(23,3); R=[None]*20; P=[None]*20
    for i in range(20):
        if i==1: continue
        r=rot(*v[3+i])
        if i==0: R[0],P[0]=r,v[0]
        else: p=PAR[i]; R[i]=R[p]@r; P[i]=P[p]+R[p]@(np.zeros(3) if i==2 else REST[i]-REST[p])
    J={e:P[i]+R[i]@(PT[e]-REST[i]) for i,e in enumerate(END) if i!=1}
    a,b=((16,17) if hand==0 else (19,20)); m=(J[a]+J[b])/2; h=v[1]; d=np.hypot(h[0]-m[0],h[2]-m[2])
    w=np.arctan2(h[1]-m[1],d); y=np.arctan2(m[2]-h[2],h[0]-m[0]); cy,sy=np.cos(y),np.sin(y)
    R[1]=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@rot(v[4][0]+512,0,w*512/np.pi); P[1]=h
    return R,P,v[2],J,np.linalg.norm(h-m)
