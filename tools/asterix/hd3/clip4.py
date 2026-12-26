"a film of the pictures outside of the rounds: runs the bench and keeps the interesting stretches"
import os,subprocess,sys,numpy as np
OUT=sys.argv[1];K="key:129:16 key:259:16 key:389:16 key:519:16 key:649:16"
SEG=[("title",2,6200,"",[(700,790),(2400,2560),(3600,3700),(4860,5000),(5290,5960)]),("menu",2,760,K,[(640,760)]),("card0",2,260,"",[(44,260)]),("map0.0",2,220,"",[(10,220)]),("card3",2,220,"",[(60,220)]),("card5",2,220,"",[(60,220)]),("card6",2,220,"",[(60,220)]),("points",2,200,"",[(44,190)]),("over",2,200,"",[(44,190)]),("ending",2,5600,"",[(60,260),(480,560),(840,1080),(1280,1400),(1640,1840),(3440,3640),(5380,5500)])]
F=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","320x180","-r","24.85","-i","-","-vf","scale=1280:720:flags=neighbor","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for j,e,n,k,R in SEG:
    p="f_"+j
    if os.path.exists(p):os.remove(p)
    os.mkfifo(p);q=subprocess.Popen(["./sc",j,p,str(e),str(n)]+k.split(),stdout=subprocess.DEVNULL);f=open(p,"rb",1<<20)
    while True:
        b=f.read(57606)
        if len(b)<57606:break
        t=int.from_bytes(b[:4],"little")
        if any(x<=t<y for x,y in R):a=np.frombuffer(b[6:],"u1");F.stdin.write((np.stack([a&3,a>>2&3,a>>4&3],1)*85).astype("u1").tobytes())
    q.wait();f.close();os.remove(p)
F.stdin.close();F.wait()
