"""The trailer. make.py OUT.mp4 [draft]: cuts, signs, wipes, television look and sound; everything on the beat. 60 pictures a second."""
import json,os,subprocess,sys,numpy as np
from sign import sign,lay
P=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1")
MORE=["wait:1","poke:0:c8:3","poke:0:c1:5","poke:1:bd:5"]   # three tries and full power on the bar
def soft(a):
    "the pictures with their distance -> colours with the soft distance"
    t="s_%d"%os.getpid();np.asarray(a).tofile(t);subprocess.run(["./soft",t,t+"o"],stdout=subprocess.DEVNULL);o=np.fromfile(t+"o","u1").reshape(-1,180,320,4)[...,:3];os.remove(t);os.remove(t+"o");return o
def run(q,a,n,classic=False):
    "n pictures of one run from picture a on: the new look, or the old one laid so that both fit on each other"
    key="c_%s_%x_%d_%d_%d.npy"%(q["r"].replace(":",""),hash_(str(q.get("x"))+q["s"]),a,n,classic)
    if not os.path.exists(key):
        w=q["r"] if q.get("x") is None else "%s@%s@%s"%(q["r"],q["x"],q["y"]);f=key+"r";s=q["s"];m=MORE
        if q["r"]=="boss:5" and not q.get("real"):s="0x640,"+s;m=MORE+["log","poke:200:23f:80"]
        subprocess.run(["./ht",w,str(a+n),f,s,*m,*(["plain","full"] if classic else ["deep"])],stdout=subprocess.DEVNULL)
        if classic:
            c=np.memmap(f,"u1",mode="r").reshape(-1,192,256)[a:a+n];o=np.zeros((n,180,320),"u1");o[:,20:,32:288]=c[:,:160];o=P[o]
        else:o=soft(np.memmap(f,"u1",mode="r").reshape(-1,180,320)[a:a+n])
        os.remove(f);assert len(o)==n,(key,len(o));np.save(key,o)
    return np.load(key,mmap_mode="r")
def hash_(s):
    import zlib;return zlib.crc32(s.encode())
def film_(f,a,n):
    key="c_%s_%d_%d.npy"%(f,a,n)
    if not os.path.exists(key):np.save(key,soft(np.memmap(f+".raw","u1",mode="r").reshape(-1,180,320)[a:a+n]))
    return np.load(key,mmap_mode="r")
def ease(t):
    t=min(1,max(0,t));return 1+2.2*(t-1)**3+1.2*(t-1)**2
class Sign:
    "comes up from below, stays, and goes again; or falls from above"
    def __init__(s,lines,at,till,z=2,y=None,x=160,top=False,seed=3):s.p=sign(lines,z,seed);s.at,s.till,s.x,s.top=at,till,x,top;s.y=y if y is not None else 171-s.p.shape[0]
    def draw(s,p,t):
        if not s.at<=t<s.till:return
        h,w=s.p.shape[:2];far=(-h-2) if s.top else 182;k=ease((t-s.at+1)/11.);k2=max(0,(t-s.till+8)/8.)**2;y=far+(s.y-far)*k;y+=(far-y)*k2;lay(p,s.p,int(s.x-w/2),int(round(y)))
def tube():
    "the curved glass of the game's own television look: for every dot of 1920 x 1080 where it comes from and how bright"
    W,H=1920,1080;Y,X=np.mgrid[:H,:W];nx=((X+.5)/W*2-1)*.9506;ny=((Y+.5)/H*2-1)*.9506;r2=nx*nx+ny*ny;sx,sy=nx*(1+.055*r2),ny*(1+.055*r2);ax,ay=(sx*.5+.5)*320,(sy*.5+.5)*180
    q=np.hypot(np.maximum((abs(sx)-1)*16/9+.07,0),np.maximum(abs(sy)-1+.07,0));ins=np.clip(.5-(q-.07)*H*.5,0,1);row=2*abs(ay-np.floor(ay)-.5)
    return np.clip(ay,0,179).astype(int),np.clip(ax,0,319).astype(int),((1-.36*row*row)*(1-.10*r2*r2)*ins*256).astype("u2")
def main(out,draft):
    import plan;S,L=[(n,f(),o) for n,f,o in plan.S],plan.LEN;big=(1280,720) if draft else (1920,1080);T=None
    F=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%big,"-r","60","-i","-","-i","sound.wav","-c:v","libx264","-preset","veryfast" if draft else "medium","-tune","animation","-crf","24" if draft else "15","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    a=0
    for n,f,o in S:
        for i in range(n):
            t=a+i;p=np.array(f(i))
            for s in plan.SIGNS:s.draw(p,t)
            k=min(1,(t+1)/18.,(L-t)/26.)
            for (b,e) in plan.DARK:
                if b-5<=t<e+5:k=min(k,abs(t-(b+e)/2)/5.)
            if k<1:p=(p*max(0,k)).astype("u1")
            z=big[0]//320
            if o.get("tv") and i>=o["tv"]:
                if T is None:T=tube()
                y,x,l=T;g=(p[y,x]*l[...,None]>>8).astype("u1") if True else 0
                if draft:g=g.reshape(1080,1920,3)[(np.arange(720)*1.5).astype(int)][:,(np.arange(1280)*1.5).astype(int)]
            else:g=p.repeat(z,0).repeat(z,1)
            F.stdin.write(g.tobytes())
        a+=n
    F.stdin.close();F.wait();print("pictures",a,"=",a/60,"s")
if __name__=="__main__":main(sys.argv[1],"draft" in sys.argv)
