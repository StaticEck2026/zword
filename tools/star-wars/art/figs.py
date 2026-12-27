"""all figures of the game as colour numbers 0..3 (and their own colours)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nesl import *
w=lambda b,a:w16(b,a);bk=lambda a:10 if a<0xc000 else 5
def frame(p):
    b=bk(p);xo,yo,cb,W,H=pr(b,p,5)
    if not(0<W<=12 and 0<H<=12) or cb>127:return
    im=np.zeros((H*16,W*8),"u1");d=pr(b,p+5,2*W*H);pal=np.zeros((H*16,W*8),"u1")
    for i in range(W*H):
        t,at=d[2*i],d[2*i+1]
        if not t:continue
        k=cb*64+(t&0x3e);q=np.concatenate([T[k],T[k+1]])
        if at&0x40:q=q[:,::-1]
        if at&0x80:q=q[::-1]
        y,x=divmod(i,W);im[y*16:y*16+16,x*8:x*8+8]=q;pal[y*16:y*16+16,x*8:x*8+8]=at&3
    return im,xo,yo,pal
def types():
    o={}
    for ty in range(1,64):
        a,c=w(10,0xa761+2*ty),w(10,0xa7e1+2*ty)
        if a==0xffff:continue
        pl=pr(15,0xfdba+4*ty,4);o[ty]=(pl,[(w(bk(a),a+2*i),frame(w(bk(a),a+2*i)) if 0xa000<=w(bk(a),a+2*i)<0xe000 else None) for i in range((c-a)//2)])
    return o
if __name__=="__main__":
    from PIL import ImageDraw
    TY=types();rows=[]
    for ty,(pl,fr) in TY.items():
        pal=PALN[[0x2d]+[x&63 for x in pl[1:]]]
        seen=set();q=[]
        for p,f in fr:
            if f and p not in seen and f[0].any():seen.add(p);q.append(f[0])
        print(ty,len(q),[hex(x) for x in pl],[x.shape for x in q[:3]])
        if q:rows.append((ty,[pal[x] for x in q]))
    for name,sel in(("hero",[10,11,12]),("rest",[t for t,_ in rows if t not in(10,11,12)])):
        z=3 if name=="hero" else 2;im=Image.new("RGB",(1800,2600),(70,70,80));d=ImageDraw.Draw(im);x=y=0;hh=0
        for ty,q in rows:
            if ty not in sel:continue
            if name=="hero" :x=0;y+=hh+8;hh=0
            d.text((x,y),"%d"%ty,fill="yellow");x+=16
            for a in q:
                h,ww=a.shape[0]*z,a.shape[1]*z
                if x+ww>1800:x=16;y+=hh+4;hh=0
                im.paste(Image.fromarray(a).resize((ww,h),0),(x,y));x+=ww+4;hh=max(hh,h)
            if name!="hero" and x>1500:x=0;y+=hh+4;hh=0
        im.crop((0,0,1800,y+hh+4)).save("../v/f_%s.png"%name)
