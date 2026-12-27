"""contact sheet of object pictures: type, list address, picture. obsheet.py OUT TYPE..."""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/..");os.chdir(H+"/..")
from otypes import *
from names import N
from PIL import ImageDraw
T=anims();ts=[int(x,16) for x in sys.argv[2:]] or sorted(T);rows=[]
for t in ts:
    row=[];seen={}
    for p in sorted(T[t]):
        for f in sorted(T[t][p]):
            for c in(0,1):
                if (t,p,f,c) not in OB and c:continue
                r=frame(t,p,f,c)
                if not r:continue
                im,b=draw(r[0],r[1],r[2],None,True);a=w(B7(p)+4*f+2*c)
                if (a,im.tobytes()) in seen:continue
                seen[a,im.tobytes()]=1;row.append((a,p,f,c,im,b))
    rows.append((t,row))
C=Image.new("RGB",(1500,3200),(90,90,110));D=ImageDraw.Draw(C);y=0
for t,row in rows:
    D.text((2,y),"%02X %s"%(t,N.get(t,("",""))[1]),fill=(255,255,0));y+=11;x=2;h=0
    for a,p,f,c,im,b in row:
        s=2;ww=max(im.shape[1]*s,46)+6
        if x+ww>1500:x=2;y+=h+4;h=0
        i=Image.fromarray(im).resize((im.shape[1]*s,im.shape[0]*s),0);D.text((x,y),"%04x"%a,fill=(255,255,255));D.text((x,y+9),"%d,%d %d %d"%(p,f,b[0],b[1]),fill=(170,255,170));C.paste(i,(x,y+20),i);x+=ww;h=max(h,im.shape[0]*s+20)
    y+=h+4
C.crop((0,0,1500,y)).save(sys.argv[1]);print(y)
