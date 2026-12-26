import subprocess,numpy as np
from scipy.signal import butter,sosfilt
R=48000;Q=R//50
# tune, first picture, how many pictures
PARTS=[("menu.o",1917,480),("s3.0.o",91,864),("s4.0.o",91,707),("menu.o",5397,470)]
out=[]
for k,(f,a,n) in enumerate(PARTS):
    subprocess.run(["./hear",f,"h.f32","50"]);x=np.fromfile("h.f32","<f4")[a*Q:(a+n)*Q].astype(float);r=np.sqrt((x[abs(x)>.01]**2).mean());x*=.17/r
    e=np.ones(len(x));q=int(.012*R);e[:q]=np.linspace(0,1,q);e[-q:]=np.linspace(1,0,q);out.append(x*e);print(f,round(len(x)/R,2),"level",round(float(r),3))
x=np.concatenate(out);x=sosfilt(butter(1,11000,fs=R,output="sos"),x)
# a little room around the bare chip sound, different left and right
L=[]
for d in((31,.16),(67,.10),(109,.06)),((37,.16),(73,.10),(101,.06)):
    y=x.copy()
    for ms,g in d:n=R*ms//1000;y[n:]+=g*x[:-n]
    L.append(y)
y=np.stack(L,1);y[-R//2:]*=np.linspace(1,0,R//2)[:,None];y*=.89/abs(y).max();print("peak",abs(y).max(),"rms",[round(float(np.sqrt((y[i:i+4*R]**2).mean())),2) for i in range(0,len(y),4*R)])
(y*32767).astype("<i2").tofile("y.raw");subprocess.run("ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -i y.raw sound.wav",shell=True)
