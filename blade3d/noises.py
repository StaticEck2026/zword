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
x=t(4.);e=sum(np.sin(2*np.pi*27.5*k*x+1.7*k+.25*np.sin(2*np.pi*2.*x))*(1/k**.75) for k in range(1,16))*(1+.18*np.sin(2*np.pi*13.75*x));e=np.tanh(e*.5)+.25*band(noise(4.),200,1800)*.6+.10*np.sin(2*np.pi*410*x);k=int(R*.5);e[:k]=e[:k]*np.sqrt(np.linspace(0,1,k))+e[-k:]*np.sqrt(np.linspace(1,0,k));save("machine",band(e[:-k],40,2600),.6,.0001)
x=t(6.);a=band(noise(6.),40,420)+.35*np.sin(2*np.pi*59.9*x)+.2*np.sin(2*np.pi*120*x);k=int(R*.8);a[:k]=a[:k]*np.sqrt(np.linspace(0,1,k))+a[-k:]*np.sqrt(np.linspace(1,0,k));save("hall",a[:-k],.35,.0001)
save("click",ring(.06,(880,1760),.012),.5,.01)
print(sum(os.path.getsize("app/snd/"+f) for f in os.listdir("app/snd"))//1024,"kB")
save("pad",hall(ring(.22,(96,151),.045)*1.2+band(noise(.22),110,1500)*env(.22,.002,.030)*2.2,.35,.6),.95)      # into the leg pads
save("catch",hall(band(noise(.14),500,4200)*env(.14,.0007,.012)*3+ring(.14,(210,430),.02)*.8,.35,.6),.95)       # snaps into the glove
save("drop",hall(ring(.09,(840,1490),.016)+band(noise(.09),400,3200)*env(.09,.001,.012),.45,.6),.7)             # the puck lands at a face-off
# ---- the crowd: some hundred voices, each a hum through the shape of a mouth
def voice(s,f0,vowel,seed):
    r=np.random.default_rng(seed);x=t(s);n=len(x);f=f0(x/s)*(1+.012*np.sin(2*np.pi*(4.5+r.random()*2)*x+r.random()*6));p=np.cumsum(f)/R%1;g=(p<.42)*np.sin(np.pi*np.minimum(p/.42,1))**2-.13;g=g+.10*r.standard_normal(n)
    q=np.fft.rfftfreq(n,1/R);F=np.fft.rfft(g);H=sum(a/(1+((q-c)/w)**2) for c,w,a in vowel);return np.fft.irfft(F*H,n)
AH=((760,130,1.),(1180,150,.7),(2600,260,.22));OO=((420,90,1.),(820,120,.6),(2300,240,.12));OH=((520,110,1.),(920,130,.7),(2450,250,.16));EH=((560,110,1.),(1750,190,.5),(2500,240,.25))
def many(s,k,make):
    out=np.zeros(int(R*s))
    for i in range(k):
        a,v=make(i);n=int(a*R);m=min(len(v),len(out)-n)
        if m>0:out[n:n+m]+=v[:m]*rng.uniform(.4,1.)
    return out
def shout(i,s,lo,hi,vow,bend):
    p=rng.uniform(lo,hi)*(1.75 if rng.random()<.35 else 1.);v=voice(s,lambda x:p*bend(x),vow[int(rng.integers(len(vow)))],1000+int(rng.integers(1<<30)));x=np.linspace(0,1,len(v));return v*np.minimum(x/.12,1)*np.minimum((1-x)/.45,1)
b=many(8.5,520,lambda i:(rng.uniform(0,8.2),shout(i,rng.uniform(.18,.5),95,190,(AH,OH,EH,OO),lambda x:1+.12*np.sin(5*x))))+.35*band(noise(8.5),250,1500);b=hall(b,.8,0.01)[:int(8.5*R)];k=int(R*.8);b[:k]=b[:k]*np.sqrt(np.linspace(0,1,k))+b[-k:]*np.sqrt(np.linspace(1,0,k));save("crowd",b[:-k],.55,.0001)
c=many(4.2,150,lambda i:(rng.uniform(0,.5)**1.5,shout(i,rng.uniform(1.6,3.6),150,290,(AH,EH,AH),lambda x:1+.25*np.minimum(x*6,1)-.3*x)));y=t(4.2);c/=abs(c).max();w=band(noise(4.2),900,5200)*np.minimum(y/.25,1)*np.exp(-y/1.9);w/=abs(w).max()
for i in range(7):   # somebody whistles on his fingers
    a=int(rng.uniform(.3,2.6)*R);v=t(.5);q=np.sin(2*np.pi*np.cumsum(rng.uniform(1900,2700)*(1+.25*np.sin(np.pi*v/.5)))/R)*np.sin(np.pi*v/.5)**.7;c[a:a+len(v)]+=q*.10
save("cheer",hall(c+.45*w,.7,1.),.92,.6)
save("ooh",hall(many(1.7,110,lambda i:(rng.uniform(0,.14),shout(i,rng.uniform(.9,1.4),130,250,(OO,OH),lambda x:1.12-.35*x))),.8,1.),.8,.3)
save("boo",hall(many(2.8,90,lambda i:(rng.uniform(0,.5),shout(i,rng.uniform(1.4,2.2),95,150,(OO,),lambda x:1.03-.10*x))),.8,1.),.7,.3)
def claps(at):
    out=np.zeros(int(R*(max(at)+.4)))
    for a in at:
        for _ in range(60):n=int((a+abs(rng.normal(0,.022)))*R);v=band(noise(.05),700+rng.uniform(0,500),3600)*env(.05,.0008,.008);out[n:n+len(v)]+=v*rng.uniform(.3,1)
    return out
save("clap",hall(claps([.0,.5,1.,1.25,1.5,2.,2.25,2.5,2.75,3.25]),.6,.8),.7)
# the organ of the hall: little calls of our own
def organ(name,notes,beat):
    out=np.zeros(int(R*(sum(d for _,d in notes)*beat+.4)));a=0
    for ks,d in notes:
        x=t(d*beat*.92);e=np.minimum(x/.012,1)*np.minimum((x[-1]-x)/.04,1)
        for k in ks:
            f=440*2**((k-69)/12)*(1+.0035*np.sin(2*np.pi*6.3*x));p=2*np.pi*np.cumsum(f)/R if np.ndim(f) else 2*np.pi*f*x;v=sum(g*np.sin(h*p) for h,g in((.5,.45),(1,1.),(1.5,.35),(2,.6),(3,.28),(4,.32),(6,.12),(8,.10)));out[int(a*R):int(a*R)+len(x)]+=v*e
        a+=d*beat
    save(name,hall(out,.5,1.1),.75,.2)
organ("organ0",[((55,),.5),((59,),.5),((62,),.5),((64,),.5),((67,71),.75),((64,),.25),((62,67,71),1.5)],.34)
organ("organ1",[((60,64),.5),((),.25),((60,64),.25),((62,65),.5),((64,67),.5),((65,69),.5),((64,67),.5),((67,71,74),1.),((),.5),((67,72,76),1.2)],.30)
organ("organ2",[((k,k+4) if k else (),.5) for k in(57,57,0,60,62,0,62,63,64,0,67)]+[((64,67,72),1.6)],.27)
x=t(2.2);h=sum(np.sign(np.sin(2*np.pi*f*x))*.5+np.sin(2*np.pi*f*x) for f in(196.,247.,311.));save("siren",hall(band(h,120,3200)*np.minimum(x/.04,1)*np.minimum((2.2-x)/.1,1),.6,1.3),.8,.3)
g=np.zeros(int(R*1.5));g[:int(.4*R)]+=band(noise(.4),300,7000)*env(.4,.0006,.05)*2.5
for i in range(150):a=rng.exponential(.28);f=rng.uniform(2300,8200);v=ring(.16,(f,f*1.37,f*1.81),rng.uniform(.012,.05))*rng.uniform(.05,.5)*np.exp(-a*1.2);n=int(a*R);m=min(len(v),len(g)-n);g[n:n+max(m,0)]+=v[:max(m,0)]
save("shatter",hall(g,.45,1.),.95,.1)
# the light behind the goal turns, and with it a motor siren howls
x=t(3.9);f=660+250*np.sin(2*np.pi*.85*x-1.35);f=f*(1-np.exp(-x/.16));f*=np.where(x>3.1,np.exp(-(x-3.1)/.9),1);p=2*np.pi*np.cumsum(f)/R;h=sum(np.sin(p*k)*a for k,a in((1,1.),(2,.55),(3,.42),(4,.2),(5,.16),(7,.08)))*(1+.10*np.sin(p/12));save("alarm",hall(band(np.tanh(h*.8),260,3800)*np.minimum(x/.08,1)*np.minimum((3.9-x)/.5,1),.65,1.3),.75,.3)
# a fight: fists on bone and on cloth, the air of a miss, a stick and gloves on the ice, a seam that gives
save("punch0",hall(ring(.26,(82,131,205),.05)*1.5+band(noise(.26),180,2600)*env(.26,.0008,.016)*3.2+band(noise(.26),1500,6500)*env(.26,.0006,.006)*1.6,.40,.7),.98)
save("punch1",hall(ring(.26,(69,112,171),.06)*1.6+band(noise(.26),140,1700)*env(.26,.0015,.024)*2.8+band(noise(.26),1200,5200)*env(.26,.0006,.007)*.9,.40,.7),.98)
save("thump",hall(ring(.24,(61,97),.055)*1.5+band(noise(.24),90,900)*env(.24,.003,.035)*2.2,.35,.6),.9)
x=t(.22);save("whoosh",band(noise(.22),500,3200)*np.sin(np.pi*x/.22)**2.2*(1+.6*x/.22),.5)
g=np.zeros(int(R*.75))
for a,k in((0,1.),(.085,.55),(.20,.42),(.245,.30),(.36,.16)):v=(ring(.2,(690,1240,2230,3350),.026)+band(noise(.2),500,4600)*env(.2,.0006,.009)*1.6)*k;n=int(a*R);g[n:n+len(v)]+=v
save("stick",hall(g,.5,.9),.9)
save("glove",hall(band(noise(.2),110,1300)*env(.2,.003,.028)*2.4+ring(.2,(88,140),.03)*.7,.35,.5),.6)
x=t(.62);z=band(noise(.62),900,7500);k=np.repeat(rng.uniform(.1,1.,64),int(R*.62)//64+1)[:len(x)];save("rip",hall(z*k*np.minimum(x/.03,1)*np.exp(-np.maximum(x-.34,0)/.09),.3,.5),.75)
save("blade",hall(ring(.11,(560,1130,1890,2740),.016)*1.1+band(noise(.11),420,4200)*env(.11,.0006,.009)*2.2,.4,.6),.85)      # off somebody's stick
save("skate",hall(ring(.16,(1480,2630,3910),.035)*.55+band(noise(.16),600,5600)*env(.16,.0005,.008)*2.2,.4,.6),.8)          # off the steel
# ---- 0.24: wood on wood, a stick that breaks, a pane that shivers, the iron of a goal on its pegs, a skate that slides away
rng=np.random.default_rng(24)
save("clack",hall(ring(.10,(690,1430,2260,3700),.016)+band(noise(.10),500,5200)*env(.10,.0006,.007)*1.6,.35,.5),.85)
x=t(.34);c=ring(.34,(520,1190,2050,3300),.030)*1.3+band(noise(.34),700,7500)*env(.34,.0004,.012)*3.2
for at,a in((.011,.8),(.026,.55),(.047,.3)):k=int(R*at);c[k:]+=a*(band(noise(.34),1200,7000)*env(.34,.0004,.006)*2.4)[:len(c)-k]
save("snap",hall(c,.5,.9),.98)
x=t(.85);w=sum(np.sin(2*np.pi*f*x+i)*np.exp(-x/d) for i,(f,d) in enumerate(((17.3*9,.30),(212,.22),(341,.16),(506,.12))));g=np.exp(-x/.26)*(.5+.5*np.sign(np.sin(2*np.pi*19*x+.4*np.sin(2*np.pi*3*x))))
save("rattle",hall(w*1.1+band(noise(.85),600,3600)*g*env(.85,.002,.22)*.9+ring(.85,(74,121),.08)*.9,.5,1.),.9)
x=t(.8);save("frame",hall(ring(.8,(182,407,731,1120,1690),.17)*1.1+band(noise(.8),150,2600)*env(.8,.001,.045)*1.6+.25*band(noise(.8),900,4200)*np.exp(-x/.3)*(np.sin(2*np.pi*23*x)>0),.5,1.),.95)
x=t(.5);save("slip",hall(band(noise(.5),1400,7600)*np.minimum(x/.012,1)*np.exp(-x/.13)*(1+.6*np.sin(2*np.pi*(160*x-90*x*x))),.3,.5),.7)
