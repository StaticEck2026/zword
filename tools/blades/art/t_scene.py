from stands import *;import men
g=finish();L=seats(g);PP=np.array(PAL,"u1");im=PP[g["o"]].copy()
A,B=(0x16,0x12),(0x1a,0x28);crowd(im,g,L,"c72e00","20a030",1,0)
def man(n,x,y,t,flip=0):
    o,x0,y0=men.draw(n);p=men.palette(*t)
    if flip:o=o[:,::-1];x0=-x0-o.shape[1]
    h,w=o.shape
    for i in range(h):   # mirrored in the ice
        for j in range(w):
            if o[i,j] and i>h-15:
                Y=y+y0+h+(h-1-i);X=x+x0+j
                if 64<=Y<253 and (X+Y)%2==0 and g["ice"][Y,X]:im[Y,X]=(p[o[i,j]]*.35+PP[g["o"][Y,X]]*.65)
    for i in range(h):
        for j in range(w):
            if o[i,j]:im[y+y0+i,x+x0+j]=p[o[i,j]]
for a in((0x37,250,110,A),(0xc,215,150,A,1),(0x3a,103,166,B),(9,170,122,B),(3,190,200,A),(0x32,300,170,A,1),(0xe,330,205,B,1),(0x5a,282,96,A),(0xb,395,150,B,1),(0x6c,140,215,B)):man(*a)
im[168:170,262:266]=(20,20,30);k=g["over"]>0;im[k]=PP[g["over"]][k]
Image.fromarray(im).crop((0,24,427,264)).resize((1708,960),0).save("../v_s.png")
