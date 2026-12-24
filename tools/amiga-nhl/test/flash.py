import subprocess,numpy as np
p=subprocess.Popen("ffmpeg -loglevel error -i flk/v.mkv -vf scale=240:180 -f rawvideo -pix_fmt rgb24 -".split(),stdout=subprocess.PIPE)
h=[];i=0;ev=[]
while 1:
    b=p.stdout.read(240*180*3)
    if len(b)<240*180*3:break
    f=np.frombuffer(b,np.uint8).reshape(180,240,3).astype(int)
    if not h or np.abs(f-h[-1][1]).max()>24: h.append((i,f)); 
    h=h[-6:]
    # A-B-A : newest state equals an earlier one closer than the ones between
    if h[-1][0]==i and len(h)>2:
        for k in(2,3):
            if len(h)>k and i-h[-1-k][0]<30:
                back=(np.abs(f-h[-1-k][1]).max(2)>40).mean();mid=(np.abs(f-h[-2][1]).max(2)>40).mean()
                if mid>.01 and back<mid*.35:ev.append((i,k,round(mid,3),round(back,3)));break
    i+=1
print("frames",i,"events",len(ev))
for e in ev[:120]:print("%.2f"%(e[0]/60),e)
