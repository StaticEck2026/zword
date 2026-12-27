import sys,numpy as np,subprocess;from PIL import Image
L=sys.argv[1:];o=Image.new("RGB",(2*772,-(-len(L)//2)*436))
for i,n in enumerate(L):o.paste(Image.fromarray(np.fromfile("v/st_%s.raw"%n,"u1").reshape(432,768,3)),(i%2*772,i//2*436))
o.save("v/a.png")
