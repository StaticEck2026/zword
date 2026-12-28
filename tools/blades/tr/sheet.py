"""contact sheet of bench pictures: OUT COLUMNS KEYS numbers,by,comma [zoom x0 y0 x1 y1]"""
import subprocess,os,sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+"/../";o,c,k,n=sys.argv[1:5];c=int(c);n=list(map(int,n.split(",")));T=D+"v/"+os.path.basename(o)[:-4]+"_"
for i in n:
    if os.path.exists(T+"%d.ppm"%i):os.remove(T+"%d.ppm"%i)
subprocess.run([D+"rs/target/release/blades_bench",os.environ.get("SIZE","427x240"),T,k,",".join(map(str,n))],stdout=subprocess.DEVNULL)
z,*b=map(int,sys.argv[5:]) if len(sys.argv)>5 else (1,);I=[Image.open(T+"%d.ppm"%i) if os.path.exists(T+"%d.ppm"%i) else None for i in n]
I=[a and (a.crop(b) if b else a) for a in I];w,h=next(a for a in I if a).size;S=Image.new("RGB",(c*w*z,(len(n)+c-1)//c*h*z))
for q,a in enumerate(I):
    if a:S.paste(a.resize((w*z,h*z),0),(q%c*w*z,q//c*h*z))
    else:print("none",n[q])
S.save(o)
