# run.py config display prefix seconds [shot times...] : runs the emulator, logs the serial port, takes pictures
import sys,os,pty,subprocess,time,select,tty
cfg,D,pre,secs=sys.argv[1:4]+[float(sys.argv[4])];shots=[float(x) for x in sys.argv[5:]]
WH=os.environ.get("WH","960x720")
m,s=pty.openpty();tty.setraw(s);tty.setraw(m);t=open(cfg).read()+f"serial_port = {os.ttyname(s)}\n";c=f"{pre}.fs-uae";open(c,"w").write(t)
X=subprocess.Popen(["Xvfb",D,"-screen","0",""+WH+"x24"],stderr=subprocess.DEVNULL);time.sleep(.7)
E=dict(os.environ,DISPLAY=D,SDL_AUDIODRIVER="dummy" if "REC" not in os.environ else "disk",SDL_DISKAUDIOFILE=os.path.abspath(pre+".raw"),ALSOFT_DRIVERS="wave" if "REC" in os.environ else "null",ALSOFT_CONF=os.path.abspath(pre+".alsoft"));open(pre+".alsoft","w").write("[wave]\nfile="+os.path.abspath(pre+".wav")+"\n");F=subprocess.Popen(["fs-uae",c],env=E,stdout=open(pre+".log","w"),stderr=subprocess.STDOUT)
hb=b"";hn=0;t0=time.time();out=open(pre+".ser","wb")
K=[]
for k in os.environ.get("KEYS","").split():
    a,n,d=k.split(":");K+=[(float(a),"keydown",n),(float(a)+float(d),"keyup",n)]
K.sort()
while time.time()-t0<secs:
    while K and time.time()-t0>=K[0][0]:_,c,n=K.pop(0);subprocess.run(["xdotool",c,n],env=E)
    if select.select([m],[],[],.1)[0]:
        b=os.read(m,4096);out.write(b);out.flush()
        hb=(hb+b)[-4000:]
        if b"HOLD" in hb:hb=b"";time.sleep(.3);hn+=1;subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab","-video_size",WH,"-i",D,"-frames:v","1",f"{pre}_f{hn}.png"],env=E);os.write(m,b"g")
        if b"CRASH" in hb and not globals().get("tc"):tc=time.time()+1.5;secs=min(secs,tc-t0)
        if b"DONE" in hb:break
        if b"lines" in b or b"running" in b or b"CLI" in b:print("%.1f"%(time.time()-t0),b[-60:])
    if shots and time.time()-t0>=shots[0]:x=shots.pop(0);subprocess.run(["ffmpeg","-y","-loglevel","error","-f","x11grab","-video_size",WH,"-i",D,"-frames:v","1",f"{pre}_{x:g}.png"],env=E)
F.terminate();time.sleep(.5);F.kill();X.terminate()
