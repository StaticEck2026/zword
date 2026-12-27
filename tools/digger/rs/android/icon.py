# the app's icon: Digger's face with his spade before the glow of a cave, in large dots
import os,sys
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+"/../..");os.chdir(R+"/art");sys.path[:0]=[R+"/art",R]
import numpy as np,title;from PIL import Image
b=title.big();k=np.nonzero(b[...,3]);b=b[k[0].min():k[0].max()+1,k[1].min():k[1].max()+1][::2,::2];print(b.shape)
os.chdir(R+"/rs/android");n=108;y,x=np.mgrid[:n,:n];d=np.hypot(x-54,y-54);B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16;v=np.clip((56-d)/9+B4[y%4,x%4]-.5,0,4).astype(int)
o=np.zeros((n,n,4),"u1");o[...,:3]=np.array([(0,0,85),(0,85,85),(0,85,170),(0,170,170),(85,170,170)],"u1")[v];o[...,3]=255
h,w=b.shape[:2];H=b[:min(h,92)];y0=16;x0=54-w//2+4;m=H[...,3]>0;hh=min(H.shape[0],n-y0);o[y0:y0+hh,x0:x0+w][m[:hh]]=H[:hh][m[:hh]]
i=Image.fromarray(o)
for q,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):
    os.makedirs("res/mipmap-"+q,exist_ok=True);i.resize((432,432),0).resize((s*108//48,)*2,Image.BOX).save("res/mipmap-%s/digger.png"%q)
    c=i.crop((14,14,94,94)).resize((960,960),0).resize((s,s),Image.LANCZOS);c.save("res/mipmap-%s/icon.png"%q)
i.resize((648,648),0).save(R+"/v/a.png")
