import sys,glob,re
from PIL import Image
out,cols=sys.argv[1],int(sys.argv[2]);ns=sys.argv[3:];F=[]
for n in ns:F+=sorted(glob.glob(n+"_*.png"),key=lambda f:float(re.search(r"_([\d.]+)\.png",f)[1]))
W=Image.new("RGB",(cols*240,-(-len(F)//cols)*188))
for i,f in enumerate(F):W.paste(Image.open(f).convert("RGB").crop((200,60,920,620)).resize((238,186)),(i%cols*240,i//cols*188))
W.save(out)
