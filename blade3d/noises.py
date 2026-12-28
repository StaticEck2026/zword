"""python noises.py -> app/snd/*.wav: every sound is worked out here, with the echo of an empty hall"""
import numpy as np,wave,os
R=32000;rng=np.random.default_rng(5);os.makedirs("app/snd",exist_ok=True)
def t(s):return np.arange(int(R*s))/R
def noise(s):return rng.standard_normal(int(R*s))
def band(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);f*=1/(1+(lo/np.maximum(q,1))**6)/(1+(q/hi)**6);return np.fft.irfft(f,len(x))
def env(s,a,d,p=1.):x=t(s);return np.minimum(x/a,1)*np.exp(-np.maximum(x-a,0)/d)**p
def ring(s,fs,d):x=t(s);return sum(np.sin(2*np.pi*f*x+i)*np.exp(-x/(d/(1+.35*i)))/(1+.6*i) for i,f in enumerate(fs))
_n=noise(1.6)*np.exp(-t(1.6)/.32);_n=band(_n,180,4200);_n[:int(.018*R)]=0;_n/=np.sqrt((_n**2).sum())
def hall(x,wet,tail=1.2):
    y=np.r_[x,np.zeros(int(R*tail))];n=len(y)+len(_n);w=np.fft.irfft(np.fft.rfft(y,n)*np.fft.rfft(_n,n),n)[:len(y)];return y+wet*w
def save(name,x,g=.9,fade=.05):
    x=x-x.mean();k=int(R*fade);x[-k:]*=np.linspace(1,0,k);x=x/abs(x).max()*g;w=wave.open("app/snd/%s.wav"%name,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype("<i2").tobytes());w.close()
for i in range(3):x=t(.20);save("push%d"%i,hall(band(noise(.20),900+200*i,5200)*np.sin(np.pi*np.minimum(x/.20,1))**1.5*(1+.5*np.sin(x*(520+60*i))),.25,.3),.5)
x=t(.55);save("spray",hall(band(noise(.55),700,7000)*np.minimum(x/.05,1)*np.exp(-np.maximum(x-.12,0)/.14),.35,.6),.8)
save("pass",hall(band(noise(.09),350,3200)*env(.09,.001,.014)*2+ring(.09,(620,1180,2100),.018),.35,.6))
save("slap",hall(band(noise(.16),250,6000)*env(.16,.0006,.018)*3+ring(.16,(410,930,1750,2900),.028)*1.2,.55,.9),.98)
save("shot",hall(band(noise(.12),300,4500)*env(.12,.0008,.016)*2.4+ring(.12,(520,1050,1980),.022),.4,.7))
save("pick",hall(ring(.07,(780,1500),.012)+band(noise(.07),500,3000)*env(.07,.001,.010),.25,.3),.6)
save("board",hall(ring(.35,(74,121,188,260),.09)*1.3+band(noise(.35),90,1500)*env(.35,.001,.035)*2,.6,1.1),.98)
save("glass",hall(ring(.5,(148,263,415,890),.10)+band(noise(.5),200,3800)*env(.5,.001,.03)*1.5+.35*ring(.5,(1720,2310),.05),.6,1.1),.95)
save("post",hall(ring(1.1,(1243,2517,3391,4870),.42)+band(noise(1.1),800,6000)*env(1.1,.0005,.008),.4,1.),.95)
save("net",hall(band(noise(.4),500,3600)*env(.4,.02,.09),.3,.5),.6)
save("ice",hall(ring(.1,(900,1650),.014)+band(noise(.1),400,3500)*env(.1,.001,.012),.35,.4),.6)
save("check",hall(ring(.4,(58,93,140),.10)*1.6+band(noise(.4),80,1800)*env(.4,.002,.05)*1.8,.5,1.),1.)
save("fall",hall(ring(.3,(66,104),.08)+band(noise(.3),120,2400)*env(.3,.004,.06),.4,.7),.8)
x=t(.75);f=2350+70*np.sign(np.sin(2*np.pi*34*x));w=np.sin(2*np.pi*np.cumsum(f)/R)+.35*band(noise(.75),1800,5200);save("whistle",hall(w*np.minimum(x/.02,1)*np.minimum((.75-x)/.04,1),.35,1.),.6)
x=t(2.5);h=sum(np.sin(2*np.pi*fr*k*x+k)*(1/k**.8) for fr in(233.1,277.2,349.2,466.2) for k in range(1,9));h=np.tanh(h*.35);save("horn",hall(h*np.minimum(x/.05,1)*np.minimum((2.5-x)/.12,1),.6,1.4),.85,.3)
x=t(6.);a=band(noise(6.),40,420)+.35*np.sin(2*np.pi*59.9*x)+.2*np.sin(2*np.pi*120*x);k=int(R*.8);a[:k]=a[:k]*np.sqrt(np.linspace(0,1,k))+a[-k:]*np.sqrt(np.linspace(1,0,k));save("hall",a[:-k],.35,.0001)
save("click",ring(.06,(880,1760),.012),.5,.01)
print(sum(os.path.getsize("app/snd/"+f) for f in os.listdir("app/snd"))//1024,"kB")
save("pad",hall(ring(.22,(96,151),.045)*1.2+band(noise(.22),110,1500)*env(.22,.002,.030)*2.2,.35,.6),.95)      # into the leg pads
save("catch",hall(band(noise(.14),500,4200)*env(.14,.0007,.012)*3+ring(.14,(210,430),.02)*.8,.35,.6),.95)       # snaps into the glove
save("drop",hall(ring(.09,(840,1490),.016)+band(noise(.09),400,3200)*env(.09,.001,.012),.45,.6),.7)             # the puck lands at a face-off
