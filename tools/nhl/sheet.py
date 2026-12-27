import sys,glob
from PIL import Image
f=sys.argv[2:];n=int(__import__("os").environ.get("COLS","4"))
W=Image.new("RGB",(324*n,228*((len(f)+n-1)//n)),(90,0,90))
for i,p in enumerate(f):W.paste(Image.open(p).convert("RGB"),(324*(i%n),228*(i//n)))
W.save(sys.argv[1])
