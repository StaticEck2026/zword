# fonts (FNTN) -> png sheet + where every letter is
import glob,os,csv,numpy as np; from PIL import Image
O='open/fonts/'; os.makedirs(O,exist_ok=True); g=lambda o,n:int.from_bytes(d[o:o+n],'big'); s8=lambda v:v-256 if v>127 else v
for f in sorted(glob.glob('un/files/zzshared.viv/*.NFN')):
    d=open(f,'rb').read(); n=os.path.basename(f)[:-4]; k=g(0xa,2); o=g(0x1c,4); w,h=g(o+4,2),g(o+6,2); raw=np.frombuffer(d[o+16:],'u1'); a=np.stack([raw>>4,raw&15],1).ravel(); row=(w+15)//16*16; a=a[:row*h].reshape(h,row)[:,:w]
    im=np.zeros((h,w,4),'u1')+255; im[...,3]=a*17; Image.fromarray(im).save(O+n+'.png'); bad=0
    with open(O+n+'.csv','w',newline='',encoding='utf-8-sig') as q:
        c=csv.writer(q); c.writerow(['code','letter','x','y','width','height','advance','left','top'])
        for i in range(k):
            b=d[0x20+11*i:0x2b+11*i]; u=b[0]<<8|b[1]; x,y=b[4]<<8|b[5],b[6]<<8|b[7]; bad+=x+b[2]>w or y+b[3]>h; c.writerow([u,bytes([u]).decode('cp1252','replace') if 32<u<256 else '',x,y,b[2],b[3],b[8],s8(b[9]),s8(b[10])])
    print(n,k,'letters',(w,h),'outside',bad)
