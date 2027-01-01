# draws an obj to a picture (to check it)
import sys,numpy as np,os
from PIL import Image
def view(p,W=300,H=300,ang=.5,tilt=.15):
    V=[];T=[];F=[];M={};cur=None;k=None;dn=os.path.dirname(p)
    for l in open(p[:-4]+'.mtl'):
        a=l.split()
        if a[0]=='newmtl': k=M[a[1]]=[None,None]
        if a[0]=='Kd': k[0]=np.array([float(x)*255 for x in a[1:]]+[255])
        if a[0]=='map_Kd': k[1]=np.array(Image.open(dn+'/'+a[1]).convert('RGBA')).astype(float)
    for l in open(p):
        a=l.split()
        if a[0]=='v': V.append([float(x) for x in a[1:]])
        elif a[0]=='vt': T.append([float(x) for x in a[1:]])
        elif a[0]=='usemtl': cur=a[1]
        elif a[0]=='f': F.append((cur,[[int(y)-1 for y in x.split('/')] for x in a[1:]]))
    V=np.array(V); V-= (V.max(0)+V.min(0))/2; c,s=np.cos(ang),np.sin(ang); V=V@np.array([[c,0,-s],[0,1,0],[s,0,c]]).T; c,s=np.cos(tilt),np.sin(tilt); V=V@np.array([[1,0,0],[0,c,-s],[0,s,c]]).T
    z=min(W,H)*.47/max(abs(V[:,:2]).max(),1); X=V[:,0]*z+W/2; Y=H/2-V[:,1]*z; Z=V[:,2]; im=np.full((H,W,4),(90,120,150,255.)); zb=np.full((H,W),-1e9)
    for m,f in F:
        x=[X[v] for v,_ in f]; y=[Y[v] for v,_ in f]; d=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(d)<1e-6: continue
        x0,x1,y0,y1=max(0,int(min(x))),min(W-1,int(max(x))+1),max(0,int(min(y))),min(H-1,int(max(y))+1)
        if x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); b=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/d; c=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/d; a=1-b-c
        zz=a*Z[f[0][0]]+b*Z[f[1][0]]+c*Z[f[2][0]]; ok=(a>=0)&(b>=0)&(c>=0)&(zz>zb[y0:y1+1,x0:x1+1])
        kd,t=M[m]
        if t is not None:
            u=sum(w*T[i][0] for w,(_,i) in zip((a,b,c),f)); v=1-sum(w*T[i][1] for w,(_,i) in zip((a,b,c),f)); col=t[np.clip((v*t.shape[0]).astype(int),0,t.shape[0]-1),np.clip((u*t.shape[1]).astype(int),0,t.shape[1]-1)]; ok&=col[...,3]>0
        else: col=np.broadcast_to(kd,a.shape+(4,))
        im[y0:y1+1,x0:x1+1][ok]=col[ok]; zb[y0:y1+1,x0:x1+1][ok]=zz[ok]
    return Image.fromarray(im[...,:3].astype(np.uint8))
if __name__=="__main__":
    o=sys.argv[1]; P=sys.argv[2:]; n=min(7,len(P)); S=Image.new('RGB',(300*n,300*((len(P)+n-1)//n)))
    for i,p in enumerate(P): S.paste(view(p),(i%n*300,i//n*300))
    S.save(o)
