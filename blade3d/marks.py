"""tex/number.png, tex/crest.png"""
from PIL import Image,ImageDraw
import sys
J=(0x1c,0x4f,0xb8);Wh=(0xf2,0xf5,0xfa);Rd=(0xd4,0x21,0x3a);Nv=(0x14,0x21,0x4a)
# numerals as on a varsity jumper: thick strokes with cut corners
D={"0":[[(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0),(0,1)]],"1":[[(1,1.2),(2,.1),(2,6)],[(.8,6),(3.2,6)]],"2":[[(0,1.4),(0,1),(1,0),(3,0),(4,1),(4,2.2),(0,5),(0,6),(4,6),(4,5.4)]],"7":[[(0,.9),(0,0),(4,0),(4,1),(1.8,6)]],"8":[[(1,3),(0,2),(0,1),(1,0),(3,0),(4,1),(4,2),(3,3),(1,3),(0,4),(0,5),(1,6),(3,6),(4,5),(4,4),(3,3)]],"9":[[(4,3),(1,3),(0,2),(0,1),(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5)]]}
def number(t,w=1024,h=768):
    im=Image.new("RGB",(w,h),J)
    for col,r in((Rd,104),(Wh,66)):
        L=Image.new("L",(w,h),0);d=ImageDraw.Draw(L);s=82;gw=4*s;gap=165;tw=len(t)*gw+(len(t)-1)*gap;x0=(w-tw)/2;y0=(h-6*s)/2
        for i,c in enumerate(t):
            for q in D[c]:
                P=[(x0+i*(gw+gap)+x*s,y0+y*s) for x,y in q];d.line(P,255,r*2-r//1,joint="curve")
                for x,y in P:k=r/2;e=k*.42;d.polygon([(x-k,y-e),(x-e,y-k),(x+e,y-k),(x+k,y-e),(x+k,y+e),(x+e,y+k),(x-e,y+k),(x-k,y+e)],255)
        im.paste(col,(0,0),L)
    return im
number(sys.argv[1] if len(sys.argv)>1 else "17").save("tex/number.png")
k=4;n=1024*k;im=Image.new("RGB",(n,n),J);d=ImageDraw.Draw(im);c=n/2
for r,q in((.47,Wh),(.435,Rd),(.40,Wh)):d.ellipse((c-r*n,c-r*n,c+r*n,c+r*n),fill=q)
for s_ in(-1,1):     # two crossed sticks
    P=[(c-s_*.235*n,c-.235*n),(c+s_*.13*n,c+.175*n),(c+s_*.265*n,c+.175*n)];d.line(P,Nv,int(.062*n),joint="curve")
    for x,y in(P[0],P[2]):r=.031*n;d.ellipse((x-r,y-r,x+r,y+r),fill=Nv)
d.ellipse((c-.085*n,c+.215*n,c+.085*n,c+.285*n),fill=Rd);d.rectangle((c-.085*n,c+.25*n,c+.085*n,c+.285*n),fill=Rd);d.ellipse((c-.085*n,c+.25*n,c+.085*n,c+.32*n),fill=Rd)
im.resize((1024,1024),1).save("tex/crest.png")
