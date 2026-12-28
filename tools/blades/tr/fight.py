"""contact sheet of a fight: OUT FIRST STEP COUNT [bench env words...]; X0,Y0 260 x 150 cut"""
import subprocess,os,sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+"/../";o,a,s,n=sys.argv[1],*map(int,sys.argv[2:5]);T=os.path.basename(o)[:-4]+"_";R=[a+s*k for k in range(n)];E=dict(os.environ);E.setdefault("BOT","2");E.setdefault("SHIFT","1")
subprocess.run([D+"rs/target/release/blades_bench","427x240",D+"v/fi_"+T,E.get("KEYS","0:S 700:"),",".join(map(str,R))],env=E,stdout=subprocess.DEVNULL)
S=Image.new("RGB",(6*260,(n+5)//6*150))
for k,i in enumerate(R):S.paste(Image.open(D+"v/fi_%s%d.ppm"%(T,i)).crop((84,56,344,206)),(k%6*260,k//6*150))
S.save(o)
