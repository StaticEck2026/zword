from anim import *
from PIL import ImageDraw
def cell(n,kit,face,W=26,H=30,ax=10,ay=22):
    c=np.zeros((H,W),np.uint8)
    a=raw(n,kit,face);q=SP[n]
    if a is not None:
        x,y=ax-q["ox"],ay-q["oy"]
        for j in range(a.shape[0]):
            for i in range(a.shape[1]):
                if a[j,i] and 0<=y+j<H and 0<=x+i<W:c[y+j,x+i]=a[j,i]
    return c
if __name__=="__main__":
    rows=[]
    for t in TAB:
        L=anim(t);u=[]
        for i,x in enumerate(L):
            if x and x[0] and not(8<=i<16 or i>=24 and any(L[16:24])):u.append((i,x))
        rows.append((t,u))
    # one picture: per table, up to 8 directions, distinct frames
    im=Image.new("RGB",(1900,34*len(rows)),(50,50,50));dr=ImageDraw.Draw(im)
    for r,(t,u) in enumerate(rows):
        dr.text((2,r*34+8),"%x"%t,fill="white");x=50
        for i,(q,e) in u[:9]:
            dr.text((x,r*34+8),str(i),fill="yellow");x+=14;last=None
            for n,_ in q[:6]:
                if n==last:continue
                last=n;im.paste(img(cell(n,(1,4,1,1,4),0),pal(PAL["match"])).convert("RGB"),(x,r*34));x+=27
    im.save("w/an.png")
