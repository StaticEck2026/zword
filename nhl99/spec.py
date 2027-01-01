import numpy as np,sys
from PIL import Image
a=np.fromfile(sys.argv[1],'<i2').reshape(-1,2)[:,0].astype(float); r=int(sys.argv[2]); rows=[]
k=r*12
for j in range(len(a)//k+1):
    s=a[j*k:(j+1)*k]; s=np.pad(s,(0,k-len(s))); h=k//1200
    f=np.array([np.abs(np.fft.rfft(s[i*h:i*h+1024]*np.hanning(1024)))[:512] for i in range(1190) if i*h+1024<=k])
    im=np.clip(np.log10(f.T[::-1]+1)*45-40,0,255).astype('u1'); im=np.pad(im,((0,6),(0,1190-im.shape[1])),constant_values=0)[::2]; rows.append(im)
Image.fromarray(np.vstack(rows)).save(sys.argv[3])
