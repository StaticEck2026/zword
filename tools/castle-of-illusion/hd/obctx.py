import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/..");os.chdir(H+"/..")
from otypes import *
from PIL import ImageDraw
C=Image.new("RGB",(1500,1500),(90,90,110));D=ImageDraw.Draw(C);x=y=2
for k in sorted(OB):
    t,p,f,c=k
    if t not in(1,3,4,0x19,0x1f,0x35,2,0x20,0x2f,0x1a,0x25,0x10,0x11):continue
    seen=set()
    for h,i in OB[k]["img"].items():
        tl=np.zeros((256,8,8),"u1")
        for q,b in i[2].items():tl[q]=untile(b)
        a=w(B7(p)+4*f+2*c);im,b=draw(tl,smap(a)[1],rgbpal(i[3]),None,True)
        kk=(str(i[4]),im.tobytes())
        if kk in seen or i[1]+i[0]<3:continue
        seen.add(kk);s=2;W=max(im.shape[1]*s,70)+6
        if x+W>1500:x=2;y+=100
        ii=Image.fromarray(im).resize((im.shape[1]*s,im.shape[0]*s),0);D.text((x,y),"%02x %04x"%(t,a),fill="white");D.text((x,y+10),str(i[4])[:14],fill=(255,255,0));C.paste(ii,(x,y+22),ii);x+=W
C.crop((0,0,1500,y+100)).save(sys.argv[1])
