from nes import *;from PIL import Image
def sheet(ims,cols,out,k=1):
    h,w=ims[0].shape[:2];r=-(-len(ims)//cols);o=Image.new("RGB",(w*k*cols,h*k*r))
    for i,a in enumerate(ims):o.paste(Image.fromarray(a).resize((w*k,h*k),0),(i%cols*w*k,i//cols*h*k))
    o.save(out)
if __name__=="__main__":
    n=Nes();ims=[]
    for f in range(3000):
        n.real(8 if f in range(1300,1310) or f in range(1500,1510) or f in range(1700,1710) else 0)
        if n.jam:print("jam",hex(n.jam),f);break
        if f%125==124:ims.append(n.image().copy())
    sheet(ims,6,"v/a.png");print(len(ims),n.frame,hex(n.pc),n.bank[0],len(n.text(3)))
