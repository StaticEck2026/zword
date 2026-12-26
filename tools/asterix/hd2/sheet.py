import sys,numpy as np;from PIL import Image
P=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1")
out,z,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=[]
for q in sys.argv[4:]:
    f,*ns=q.split(":")
    if not __import__("os").path.getsize(f):R+=[np.zeros((180,320,3),"u1") for _ in ns];continue
    a=np.memmap(f,"u1",mode="r").reshape(-1,180,320)
    for n in ns:R.append(P[a[min(int(n),len(a)-1)]])
while len(R)%cols:R.append(np.zeros((180,320,3),"u1"))
im=np.concatenate([np.concatenate(R[k:k+cols],1) for k in range(0,len(R),cols)]);Image.fromarray(im).resize((im.shape[1]*z,im.shape[0]*z),0).save(out);print(im.shape)
