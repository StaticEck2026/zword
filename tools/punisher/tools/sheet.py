# sheet.py OUT COLS WIDTH FILES…
import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; I=[Image.open(f).convert('RGB') for f in F]; h=int(w*I[0].height/I[0].width); S=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for k,i in enumerate(I): S.paste(i.resize((w,h),Image.LANCZOS),(k%c*w,k//c*h))
S.save(o)
