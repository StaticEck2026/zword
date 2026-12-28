import sys;from nes import *;from PIL import Image
def sheet(P,f,cols=4,z=1):
    S=Image.new("RGB",(cols*256*z,-(-len(P)//cols)*240*z))
    for i,p in enumerate(P):S.paste(Image.fromarray(p.astype("u1")).resize((256*z,240*z),0),(i%cols*256*z,i//cols*240*z))
    S.save(f)
