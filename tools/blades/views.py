from see import *;import glob
from PIL import ImageDraw
def load():
    V={};n=4+61440+8192+2048+32+2048
    for f in sorted(glob.glob("cov/view*.bin")):
        b=np.fromfile(f,"u1").reshape(-1,n)
        for r in b:
            k=(int(r[3]),int(r[2]),int(r[1]),int(r[0]));V.setdefault(k,r[4:])
    return V
if __name__=="__main__":
    V=load();L={}
    for k,r in sorted(V.items()):L.setdefault(k[:3],[]).append((k,r))
    out=[]
    for k,q in L.items():
        best=max(q,key=lambda a:len(np.unique(a[1][:61440]))*1000+(a[1][:61440]!=a[1][0]).mean()*100);out.append(best)
    print(len(V),len(out));cols=8;W,H=256,254
    for p in range(0,len(out),40):
        S=Image.new("RGB",(cols*W,5*H));d=ImageDraw.Draw(S)
        for i,(k,r) in enumerate(out[p:p+40]):
            x,y=i%cols*W,i//cols*H;S.paste(Image.fromarray(PAL[r[:61440].reshape(240,256)&63].astype("u1")),(x,y+12));d.text((x+2,y),"%x %x %x %x"%k,fill=(255,255,0))
        S.save("v_v%d.png"%(p//40))
