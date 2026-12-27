import sys,importlib;from draw import *
def sheet(q,out,z=4,W=330,bg="AAAAFF"):
    x=y=2;h=0;P=[]
    for a in q:
        if x+a.shape[1]+2>W:x=2;y+=h+3;h=0
        P.append((x,y,a));x+=a.shape[1]+3;h=max(h,a.shape[0])
    C=np.zeros((y+h+2,W,3),"u1");C[:]=H(bg)
    for x,y,a in P:k=a[...,3]>0;C[y:y+a.shape[0],x:x+a.shape[1]][k]=a[k][:,:3]
    Image.fromarray(C).resize((W*z,C.shape[0]*z),0).save(out)
