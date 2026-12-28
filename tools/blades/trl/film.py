"one piece of the film: from the bench, a camera that follows, captions, wipes, old television; and its sound"
import subprocess,os,sys,re,numpy as np
sys.path.insert(0,"trl");from sign import tape,lay
from scipy.ndimage import gaussian_filter1d
TV=[int(x,16) for x in re.search(r"^TV=\[(.*?)\]",open("art/men.py").read(),re.S|re.M)[1].replace("0x","").split(",")]
PAL=np.array([[v>>16,v>>8&255,v&255] for v in (TV+[0]*64)[:64]],"u1")
def ease(t):t=min(1,max(0,t));return 1-(1-t)**3
def order(c,out,wav=None,track=None,old=None,z=4):
    e=dict(os.environ,Z=str(z),**c.get("env",{}));r=c["run"]
    if r[0]=="b":e.update(BOT=r[1],SHIFT=r[2:])
    if r[0]=="k":e.update(K=r[1:])
    if wav:e["WAV"]=wav
    if track:e["TRACK"]=track
    if old:e["OLDPIC"]=old
    slow=c.get("slow");n=c["n"];m=-(-n//2) if slow else n
    if slow:e["HALF"]="1"
    fr=[c["at"]+i for i in range(m)]
    return subprocess.Popen(["rs/target/release/blades_bench","480x270",out,c.get("keys","0:S 700:"),",".join(map(str,fr)),*c.get("poke",[])],env=e,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE)
def tube():
    W,H=1920,1080;Y,X=np.mgrid[:H,:W];nx=((X+.5)/W*2-1)*.9506;ny=((Y+.5)/H*2-1)*.9506;r2=nx*nx+ny*ny;sx,sy=nx*(1+.055*r2),ny*(1+.055*r2);ax,ay=(sx*.5+.5)*480,(sy*.5+.5)*270
    q=np.hypot(np.maximum((abs(sx)-1)*16/9+.07,0),np.maximum(abs(sy)-1+.07,0));ins=np.clip(.5-(q-.07)*H*.5,0,1);row=2*abs(ay-np.floor(ay)-.5)
    return np.clip(ay*4,0,1079).astype(int),np.clip(ax*4,0,1919).astype(int),((1-.36*row*row)*(1-.10*r2*r2)*ins*256).astype("u2")
def place(T,key):
    "where the camera should look, for each picture"
    if isinstance(key,tuple):return np.repeat(np.array([key],float),len(T),0)
    k={"puck":3,"k0":5,"k1":7,"me":9}.get(key) or 11+2*int(key[1:]);return T[:,k:k+2].astype(float)-(0,14 if key!="puck" else 8)
def make(c,name,pre="medium",crf=15):
    n=c["n"];slow=c.get("slow");f="trl/c/"+name
    for x in(".f32",".txt",".old"):
        if os.path.exists(f+x):os.remove(f+x)
    cam=c.get("cam") or [(0,1,(240,135))]
    # the camera has to know the way beforehand
    if any(not isinstance(q[2],tuple) for q in cam):
        o=order(dict(c,slow=0,n=-(-n//2) if slow else n),"-",None,f+".txt",z=1);o.stdout.read();T=np.loadtxt(f+".txt",ndmin=2);os.remove(f+".txt")
    else:T=np.zeros((n,40))
    p=order(c,"-",f+".f32",f+".txt",f+".old" if c.get("wipe") else None)
    S=[(tape(*(s[0]+(None,)*0)),*s[1:]) for s in c.get("signs",[])]
    F=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","60","-i","-","-c:v","libx264","-preset",pre,"-tune","animation","-crf",str(crf),"-g","60","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",f+".mp4"],stdin=subprocess.PIPE)
    P=[]
    for q in cam:
        w=place(T,q[2])
        if len(w)>1:w=gaussian_filter1d(w,q[3] if len(q)>3 else 14,axis=0,mode="nearest")
        P.append(w)
    tv=None;old=None;u=None;import time;ahead=last=None;number=0;held=0
    while not os.path.exists(f+".txt"):
        if p.poll() is not None:break
        time.sleep(.05)
    lines=open(f+".txt")
    for i in range(n):
        # while a voice speaks the game holds its breath and there is no new picture: the last one stays
        want=c["at"]+(i//2 if slow else i)
        if ahead is None:
            b=p.stdout.read(6220800)
            if len(b)==6220800:
                if not slow or not i&1:
                    while True:
                        q=lines.readline()
                        if q.endswith("\n"):number=int(q.split()[0]);break
                        lines.seek(lines.tell()-len(q));time.sleep(.005)
                ahead=np.frombuffer(b,"u1").reshape(1080,1920,3)
            else:number=1<<30
        fresh=number<=want or last is None
        if fresh and ahead is not None:last=ahead;ahead=None
        else:held+=1
        a=last
        if c.get("wipe"):
            a=a.copy();b0,b1=c["wipe"];x=0 if i<b0 else 1920 if i>=b1 else int(1920*(lambda k:k*k*(3-2*k))((i-b0)/(b1-b0)))
            if x<1920:
                if old is None:old=open(f+".old","rb")
                while fresh or u is None:
                    q=old.read(61448)
                    if len(q)==61448:break
                    old.seek(old.tell()-len(q));import time;time.sleep(.01)
                if len(q)==61448:oldq=q
                q=oldq;ox,oy=np.frombuffer(q[:8],"<i4");u=PAL[np.frombuffer(q[8:],"u1").reshape(240,256)&63];g=np.zeros((270,480,3),"u1");x0,x1=max(0,ox),min(480,ox+256);y0,y1=max(0,oy),min(270,oy+240);g[y0:y1,x0:x1]=u[y0-oy:y1-oy,x0-ox:x1-ox]
                a[:,x:]=g.repeat(4,0).repeat(4,1)[:,x:]
                if x:
                    for d,v in((0,(255,255,255)),(4,(150,200,255)),(8,(60,90,190))):a[:,x+d:x+d+4]=v
        k=[j for j,q in enumerate(cam) if q[0]<=i][-1];z=cam[k][1]
        if z!=1:
            w,h=int(1920/z),int(1080/z);t=min(len(P[k])-1,i//2 if slow else i);x,y=P[k][t]*4;x=int(np.clip(x-w/2,0,1920-w));y=int(np.clip(y-h/2,0,1080-h));q=a[y:y+h,x:x+w]
            if z==int(z):a=q.repeat(int(z),0).repeat(int(z),1)
            else:a=q[(np.arange(1080)/z).astype(int)][:,(np.arange(1920)/z).astype(int)]
        for s,t0,t1,x,y in S:
            if t0<=i<t1:
                if a.base is not None or not a.flags.writeable:a=a.copy()
                h,w=s.shape[:2];part=ease((i-t0+1)/12);yy=y+((-45 if y<100 else 300)-y)*max(0,(i-t1+9)/9)**2;g=s[:,:max(1,int(w*part))].repeat(4,0).repeat(4,1);X,Y=int((x-w/2)*4),int(yy)*4;cut=max(0,-Y);g=g[cut:];Y+=cut;H,W=g.shape[:2];H=min(H,1080-Y)
                if H>0:
                    g=g[:H];r=a[Y:Y+H,X:X+W];m=g[...,3:].astype("u2");a[Y:Y+H,X:X+W]=((r*(255-m)+g[...,:3]*m)//255).astype("u1")
        if c.get("tv") is not None and i>=c["tv"]:
            if tv is None:tv=tube()
            a=(a[tv[0],tv[1]]*tv[2][...,None]>>8).astype("u1")
        d=1.
        if c.get("fade_in"):d=min(d,(i+1)/c["fade_in"])
        if c.get("fade_out"):d=min(d,(n-i)/c["fade_out"])
        if c.get("flash") and i<5:a=(a+(255-a)*(1-(i+1)/6)*.7).astype("u1")
        if d<1:a=(a*max(0,d)).astype("u1")
        F.stdin.write(a.tobytes())
    F.stdin.close();F.wait();p.kill();p.wait()
    # its sound, two times slower where the picture is
    x=np.fromfile(f+".f32","<f4");s0=(c["at"]-1)*800;m=-(-n//2) if slow else n;y=x[s0:s0+m*800];y=np.pad(y,(0,m*800-len(y)))
    if slow:y=np.interp(np.arange(n*800)/2,np.arange(len(y)),y).astype("f4")
    np.save(f+".npy",y);os.remove(f+".f32")
    for x in(".old",".txt"):
        if os.path.exists(f+x):os.remove(f+x)
    return held
