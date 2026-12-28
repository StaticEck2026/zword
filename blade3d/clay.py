"""Modelling with distances: a form is a function that tells how far a point is from the surface. Forms melt together, are cut,
get folds; at the end the surface is walked off and becomes a mesh. 1 unit = 1 metre, a skater looks towards -y, his left is +x."""
import numpy as np
from math import *
V=lambda *a:np.array(a,float)
def unit(a):a=np.asarray(a,float);return a/max(1e-9,np.linalg.norm(a))
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def melt(a,b,k):
    if k<=0:return np.minimum(a,b)
    h=np.maximum(k-abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def cut(a,b,k=0.):return -melt(-a,b,k)              # a without b
def both(a,b,k=0.):return -melt(-a,-b,k)
def cone(P,a,b,ra,rb,flat=None):
    "round rod from a to b, thick ra and rb; flat=(direction, factor) squeezes it"
    a,b=np.asarray(a,float),np.asarray(b,float);Q=P-a;ab=b-a;t=np.clip(Q@ab/(ab@ab),0,1);R=Q-t[:,None]*ab
    if flat is not None:n=unit(flat[0]);h=R@n;R=R+np.outer(h*(1/flat[1]-1),n)
    return (np.sqrt((R*R).sum(1))-(ra+t*(rb-ra)))*(1 if flat is None else min(1,flat[1]))
def frame(P,c,F):return (P-np.asarray(c,float))@np.asarray(F,float).T if F is not None else P-np.asarray(c,float)
def egg(P,c,r,F=None):
    Q=frame(P,c,F);r=np.asarray(r,float);k0=np.sqrt(((Q/r)**2).sum(1));k1=np.sqrt(((Q/r**2)**2).sum(1))+1e-9;return k0*(k0-1)/k1
def box(P,c,h,r=.0,F=None):
    Q=abs(frame(P,c,F))-(np.asarray(h,float)-r);return np.sqrt((np.maximum(Q,0)**2).sum(1))+np.minimum(Q.max(1),0)-r
def tower(P,rows,power=2.4):
    "standing form: rows of (z, half width, half depth, middle y)"
    R=np.array(rows,float);R=R[np.argsort(R[:,0])];z=np.clip(P[:,2],R[0,0],R[-1,0])
    from scipy.interpolate import PchipInterpolator as I
    w,d,m=(I(R[:,0],R[:,i])(z) for i in(1,2,3));n=((abs(P[:,0])/w)**power+(abs(P[:,1]-m)/d)**power)**(1/power)
    s=(n-1)*np.minimum(w,d);e=abs(P[:,2]-(R[0,0]+R[-1,0])/2)-(R[-1,0]-R[0,0])/2;return np.maximum(s,e)
def turn(ax,a):
    x,y,z=unit(ax);c,s=cos(a),sin(a);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def skin(f,lo,hi,h=.007):
    "the surface of a form as corners and triangles"
    from skimage.measure import marching_cubes
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/h).astype(int)+1;g=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    P=np.stack(np.meshgrid(*g,indexing="ij"),-1).reshape(-1,3);D=np.concatenate([f(q) for q in np.array_split(P,max(1,len(P)//400000))]).reshape(n)
    v,t,_,_=marching_cubes(np.pad(D,1,constant_values=.05),0);return v*h+lo-h,t
def slope(f,P,e=.0025):
    N=np.stack([f(P+e*d)-f(P-e*d) for d in np.eye(3)],1);return N/np.maximum(1e-9,np.linalg.norm(N,axis=1))[:,None]
