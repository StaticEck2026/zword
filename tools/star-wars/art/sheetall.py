from pnt import *
HERE=os.path.dirname(os.path.abspath(__file__))
import people
f=people.build();T={}
for (ty,p),v in sorted(f.items()):T.setdefault(ty,[]).append(v[0])
im=Image.new("RGB",(1900,1500),(70,90,70));d=ImageDraw.Draw(im);x=y=0;H=0
for ty,l in T.items():
    if x>1500:x=0;y+=H+12;H=0
    d.text((x,y),str(ty)+":%d"%len(l),fill=(255,255,0));x0=x
    for a in l[:7]:
        if x+a.shape[1]>1890:x=0;y+=H+12;H=0
        q=Image.fromarray(a);im.paste(q,(x,y+11),q);x+=a.shape[1]+3;H=max(H,a.shape[0]+11)
    x+=10;x=max(x,x0+36)
im.crop((0,0,1900,min(1500,y+H+10))).save(HERE+"/../v/all.png");print(len(T),y+H)
