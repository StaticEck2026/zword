"""all figures the game showed, each with the tiles it was shown with"""
import glob;from fsheet import *
def load():
    n=2+8+8192+32+4+2048;O={}
    for f in sorted(glob.glob("cov/inv*.bin")):
        for r in np.fromfile(f,"u1").reshape(-1,n):
            k=(int(r[0]),int(r[1]),r[2:10].tobytes().hex());O.setdefault(k,(r[10:8202],r[8202:8234],r[8234:8238],r[8238:]))
    return O
if __name__=="__main__":
    from PIL import ImageDraw
    O=load();print(len(O));seen={};K=[]
    for k in sorted(O):
        c,p,q,ram=O[k];A=dots(c,frame(k[0],k[1]));key=(k[0],A.tobytes())
        if key in seen or not A.any():continue
        seen[key]=k;K.append((k,A,p,q,ram))
    print(len(K));pickle.dump([(k,A,p,q,ram) for k,A,p,q,ram in K],open("figs.pkl","wb"))
    for kind in(0,1):
        L=[x for x in K if x[0][0]==kind];cw=64;W=16;h=66;S=Image.new("RGB",(W*cw*2,-(-len(L)//W)*h*2),(120,130,150));d=ImageDraw.Draw(S)
        for i,(k,A,p,q,ram) in enumerate(L):
            c=PAL[p&63][16+A].astype("u1");c[A==0]=(120,130,150);x,y=i%W*cw*2,i//W*h*2
            S.paste(Image.fromarray(c[80-40:80+26,80-32:80+32]).resize((cw*2,h*2),0),(x,y));d.text((x+2,y),"%x %x/%x"%(k[1],int(ram[0x18])*256+int(ram[0x30]),q[3]),fill=(255,255,0))
        S.save("v_g%d.png"%kind);print(kind,len(L),S.size)
