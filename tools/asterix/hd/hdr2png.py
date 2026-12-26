# raw pictures of the game -> sheet: hdr2png.py RAW OUT ZOOM COLS n n n
import sys,numpy as np;from PIL import Image
a=np.memmap(sys.argv[1],"u1",mode="r").reshape(-1,180,320);z=int(sys.argv[3]);c=int(sys.argv[4]);P=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1")
N=[int(q) for q in sys.argv[5:]];R=[P[a[min(n,len(a)-1)]] for n in N]
while len(R)%c:R.append(R[0]*0)
im=np.concatenate([np.concatenate(R[k:k+c],1) for k in range(0,len(R),c)]);Image.fromarray(im).resize((im.shape[1]*z,im.shape[0]*z),0).save(sys.argv[2]);print(len(a))
