"the sound: the game's own tunes, and under them what the clips sound like"
import sys,subprocess,numpy as np;sys.path.insert(0,"trl");import plan
from scipy.signal import butter,sosfilt
Q=800;R=48000
hp=butter(2,40,"high",fs=R,output="sos")
n={k:sum(c["n"] for q,c in plan.S if q[0]==k) for k in "abcd"}
# tune, first picture of it
PART=[("a","2d",35),("b","35",35),("c","43",35),("d","47",35+880)]
L=plan.LEN*Q;M=np.zeros(L);a=0
for k,t,f in PART:
    x=np.fromfile("trl/t/%s.f32"%t,"<f4")[f*Q:(f+n[k])*Q].astype(float);x=sosfilt(hp,x);r=np.sqrt((x[abs(x)>.01]**2).mean());x*=.15/r;q=int(.006*R);x[:q]*=np.linspace(0,1,q);x[-q:]*=np.linspace(1,0,q)
    M[a*Q:a*Q+len(x)]+=x;a+=n[k];print(k,t,"level",round(r,3),"silent at the end",round((len(x)-np.flatnonzero(abs(x)>.01)[-1])/R,2))
E=np.zeros(L);a=0
MUTE={"a2","a3","a4","a5","d2","d6"}
LOUD={"b4":1.3,"b9":1.7,"b10":2.,"c2":1.5,"c4":1.4,"c5":1.5,"c6":1.7,"d1":1.3}
for name,c in plan.S:
    if name not in MUTE:
        y=np.load("trl/c/%s.npy"%name).astype(float);y=sosfilt(hp,y);y=np.tanh(y*3)/3;q=int(.008*R);y[:q]*=np.linspace(0,1,q);y[-q:]*=np.linspace(1,0,q);E[a*Q:a*Q+len(y)]+=y*1.15*LOUD.get(name,1.)
    a+=c["n"]
# the game calls its own name on the title and at the end
v=sosfilt(hp,np.fromfile("trl/v.f32","<f4")[93*Q:186*Q].astype(float));v*=.26/np.sqrt((v**2).mean());v=np.tanh(v*1.6)/1.6
at={q:sum(c["n"] for _,c in plan.S[:i]) for i,(q,_) in enumerate(plan.S)}
for p in(at["a2"]+4,at["d6"]+6):E[p*Q:p*Q+len(v)]+=v
# the music steps back a little where something loud happens
e=np.sqrt(np.convolve(E**2,np.ones(2400)/2400,"same"));duck=1-.45*np.clip((e-.05)/.12,0,1);x=M*duck+E
x=sosfilt(butter(1,12000,fs=R,output="sos"),x);O=[]
for d in((31,.14),(67,.09),(109,.05)),((37,.14),(73,.09),(101,.05)):
    y=x.copy()
    for ms,g in d:k=R*ms//1000;y[k:]+=g*x[:-k]
    O.append(y)
y=np.stack(O,1);k=int(.9*R);y[-k:]*=np.linspace(1,0,k)[:,None];y=np.tanh(y*1.5)/1.5;y*=.78/abs(y).max();print("peak",abs(y).max(),"rms",[round(float(np.sqrt((y[i:i+4*R]**2).mean())),2) for i in range(0,len(y),4*R)])
(y*32767).astype("<i2").tofile("trl/y.raw");subprocess.run("ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -i trl/y.raw trl/sound.wav",shell=True)
