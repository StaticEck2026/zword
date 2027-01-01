"""python noises2.py -> what the evening sounds like (0.26): the stands sing and stamp, a bigger horn, our own goal tune, skates on the ice"""
import re
_s=open("noises.py").read().split("\n");_keep=[];_go=True
for l in _s:                                    # only the tools of noises.py, none of its sounds
    if l.startswith("save(") or re.match(r"(x=t|b=many|c=many|g=|organ\(|for |    )",l) and not l.startswith("    ") :_go=False;continue
    if l.startswith("    ") and not _go:continue
    _go=True;_keep.append(l)
exec("\n".join(_keep));rng=np.random.default_rng(26)
EE=((300,80,1.),(2250,190,.55),(2950,240,.35));YOO=((340,80,1.),(900,130,.5),(2250,220,.12))
def put(out,at,v,g=1.):
    n=int(at*R);m=min(len(v),len(out)-n)
    if m>0:out[n:n+m]+=v[:m]*g
def boom(s=.5,f=62):x=t(s);return np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-x/.018)))/R)*np.exp(-x/.13)+.5*band(noise(s),60,700)*np.exp(-x/.03)
def stamp():                                    # a thousand feet on the concrete steps
    o=np.zeros(int(R*.6))
    for _ in range(40):put(o,abs(rng.normal(0,.016)),boom(.4,rng.uniform(48,78)),rng.uniform(.2,1.))
    return o/abs(o).max()
def clapping():
    o=np.zeros(int(R*.35))
    for _ in range(90):put(o,abs(rng.normal(0,.016)),band(noise(.05),700+rng.uniform(0,500),3800)*env(.05,.0008,.008),rng.uniform(.3,1.))
    return o/abs(o).max()
def hiss(s,lo=3200,hi=8200):x=t(s);return band(noise(s),lo,hi)*np.sin(np.pi*x/s)**1.2
# a word out of many mouths: [(when, how long, vowel, how high, sound before it)]
def crowd(s,k,word):
    o=np.zeros(int(R*s))
    for i in range(k):
        p=rng.uniform(105,165)*(1.8 if rng.random()<.35 else 1.);off=rng.normal(0,.022);g=rng.uniform(.4,1.)
        for at,l,v,high,_ in word:
            q=voice(l,lambda x:p*high*(1.05-.10*x),v,int(rng.integers(1<<30)));x=np.linspace(0,1,len(q));put(o,max(at+off,0),q*np.minimum(x/.08,1)*np.minimum((1-x)/.25,1),g)
    o/=abs(o).max()
    for at,l,v,high,c in word:
        if c:
            for _ in range(8):put(o,max(at-c[0]+rng.normal(0,.018),0),hiss(c[0]*1.3,c[1],c[2])*.9,.06*c[3])
    return o
S=(.11,3600,8800,2.2);F=(.09,1800,7000,1.);G=(.03,900,2600,2.);D=(.03,2000,4500,2.);B=(.02,200,900,2.)
beat=.50;L=beat*8+.4;o=np.zeros(int(R*(L+.3)))      # LET'S GO BLUE - clap clap, clapclapclap
w=crowd(L,64,[(.03,.22,EH,1.,None),(.28,.10,EH,1.,S),(beat,.34,OH,1.12,G),(beat*2,.62,YOO,1.,B)])
put(o,0,w);c=clapping()
for a in(3.,3.5,4.,4.25,4.5):put(o,a*beat+.25,c,.55)
o2=np.zeros(int(R*(2*(beat*5.5)+.6)));put(o2,0,o[:int(R*beat*5.5)]);put(o2,beat*5.5,o[:int(R*beat*5.5)],1.08);save("chant_go",hall(o2,.75,1.),.85,.4)
o=np.zeros(int(R*4.6));w=crowd(1.2,64,[(.05,.36,EE,1.10,D),(.55,.40,EH,.96,F)]);e=hiss(.16)                       # DE-FENCE, stamp stamp
for k in range(2):
    put(o,k*2.1,w);put(o,k*2.1+.98,e,.16);put(o,k*2.1+1.25,stamp(),.9);put(o,k*2.1+1.62,stamp(),.9)
save("chant_def",hall(o,.75,1.),.85,.4)
o=np.zeros(int(R*5.2));w=crowd(.5,70,[(.02,.30,EH,1.15,(.05,900,4000,2.))])                                              # drum and HEY
for k in range(4):
    for a,g in((0,1.),(.28,.6),(.56,1.)):put(o,k*1.2+a,boom(.5,68),g)
    put(o,k*1.2+.84,w,.95)
save("chant_hey",hall(o,.75,1.),.85,.4)
o=np.zeros(int(R*6.2));st=stamp();c=clapping()                                                                         # stamp stamp clap, stamp, clap
for k in range(3):
    for a,v,g in((0,st,1.),(.30,st,.9),(.60,c,.85),(1.05,st,1.),(1.35,c,.85),(1.65,c,.7)):put(o,k*1.95+a,v,g*(.8+.1*k))
save("stomp",hall(o,.75,.9),.9,.4)
organ("charge",[((48,),.5),((55,),.5),((60,),.5),((62,65),.5),((60,64),.25),((62,65),.25),((64,67),.5),((65,69),.5),((67,71),.5),((),.25),((67,71,74),.25),((67,72,76),2.)],.25)
x=t(3.2);h=sum(np.sin(2*np.pi*f*k*x*(1+.0012*np.sin(2*np.pi*3.1*x+f))+k*f)*(1/k**.72)*g for f,g in((87.3,.8),(130.8,.9),(174.6,1.),(220.,.8),(261.6,.6)) for k in range(1,12));h=np.tanh(h*.30)+.10*band(noise(3.2),300,3000)
save("horn2",hall(h*np.minimum(x/.045,1)*np.minimum((3.2-x)/.16,1),.75,1.7),.95,.3)
# the tune after a goal: bass drum, claps, a short organ line that goes up, and everybody shouts
B_=.462;N=16;o=np.zeros(int(R*(N*B_+1.2)));line=[(0,57,.9),(1,57,.45),(1.5,60,.45),(2,62,.9),(3,60,.45),(3.5,64,.45),(4,65,.9),(5,64,.45),(5.5,62,.45),(6,64,1.6)]
def key(k,d):x=t(d);f=440*2**((k-69)/12);return sum(g*np.sin(2*np.pi*f*h*x*(1+.002*np.sin(2*np.pi*6*x))) for h,g in((.5,.5),(1,1.),(2,.6),(3,.35),(4,.35),(6,.15)))*np.minimum(x/.008,1)*np.minimum((x[-1]-x)/.05,1)
heyo=crowd(.6,70,[(.02,.34,EH,1.15,(.05,900,4000,2.))]);hoo=crowd(.9,70,[(.02,.70,OH,1.,None)])
for bar in(0,8):
    for a,k,d in line:
        for q in((0,1.),(7,.45),(12,.4)):put(o,(bar+a)*B_,key(k+q[0]+(0 if bar==0 else 0),d*B_*.95),.16*q[1])
    for i in range(8):put(o,(bar+i)*B_,boom(.4,58),.9)
    for i in range(1,8,2):put(o,(bar+i)*B_,c,.5)
    for a in(1.5,3.5,5.5):put(o,(bar+a)*B_,heyo,.55)
    put(o,(bar+6)*B_,hoo,.5)
save("goalsong",hall(o,.55,1.1),.9,.6)
x=t(3.4);f=60*2**(x*1.5);save("riser",hall((np.sin(2*np.pi*np.cumsum(f)/R)*.5+sum(np.sin(2*np.pi*np.cumsum(f*k)/R)/k for k in(2,3,4))*.25+.8*band(noise(3.4),300,5200)*(x/3.4)**2)*(x/3.4)**1.3*np.minimum((3.4-x)/.03,1)+0*x,.6,1.2),.8,.3)
x=t(.55);n=noise(.55);save("wipe",hall((band(n,300,2200)*np.sin(np.pi*np.minimum(x/.42,1))**2+band(n,1800,7000)*np.exp(-((x-.30)/.09)**2)*1.3),.35,.7),.6)
# round and round: a stand beside itself, and a blade on hard ice
r8=7.;b=many(r8,420,lambda i:(rng.uniform(-.0,r8-1.2),shout(i,rng.uniform(.8,2.2),150,290,(AH,EH,OH),lambda x:1+.2*np.sin(3*x))))+0.;b/=abs(b).max();b+=.55*band(noise(r8),500,4200)/3.2;k=int(R*.9);b[:k]=b[:k]*np.sqrt(np.linspace(0,1,k))+b[-k:]*np.sqrt(np.linspace(1,0,k));b=b[:-k]
b=np.fft.irfft(np.fft.rfft(b)*np.fft.rfft(np.r_[1.,np.zeros(len(b)-1)]+.7*np.r_[_n,np.zeros(len(b)-len(_n))]),len(b));save("roar",b,.7,.0001)
g=4.;x=t(g);z=band(noise(g),1300,6800)*(.55+.45*np.abs(band(noise(g),.5,9))/.02*.03)+.5*band(noise(g),260,900)
p=np.zeros(len(x))
for a in np.arange(0,g,.52):q=np.exp(-((x-a-.20)/.13)**2)+.6*np.exp(-((x-a-.46)/.10)**2);p+=q
z*=.40+.60*p/ p.max();k=int(R*.3);z[:k]=z[:k]*np.sqrt(np.linspace(0,1,k))+z[-k:]*np.sqrt(np.linspace(1,0,k));save("glide",z[:-k],.5,.0001)
save("ping",hall(ring(1.6,(1874,3120,4415,6230),.62)*1.2+band(noise(1.6),900,7000)*env(1.6,.0004,.006)*1.4+ring(1.6,(212,),.05)*.5,.55,1.5),.97)
